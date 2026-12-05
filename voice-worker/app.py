from __future__ import annotations

import hmac
import os
import re
import subprocess
import tempfile
import threading
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

import numpy as np
import soundfile as sf
from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from starlette.background import BackgroundTask

DATA_DIR = Path(os.getenv("VOICE_DATA_DIR", "/data/voice"))
REFERENCE_AUDIO = DATA_DIR / "reference.wav"
REFERENCE_TEXT = DATA_DIR / "reference.txt"
API_TOKEN = os.getenv("VOICE_API_TOKEN", "")
MAX_REFERENCE_BYTES = 20 * 1024 * 1024
MAX_TEXT_CHARS = 6000
CHUNK_CHARS = 420
MODEL = None
MODEL_LOCK = threading.Lock()


def require_token(authorization: Annotated[str | None, Header()] = None) -> None:
    if not API_TOKEN:
        raise HTTPException(status_code=503, detail="Voice API is not configured")
    expected = f"Bearer {API_TOKEN}"
    if not authorization or not hmac.compare_digest(authorization, expected):
        raise HTTPException(status_code=401, detail="Unauthorized")


@asynccontextmanager
async def lifespan(_: FastAPI):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    # Load once per worker process. The model weights are downloaded to HF_HOME
    # on first start; mount a persistent cache volume in the GPU worker.
    from silma_tts.api import SilmaTTS
    global MODEL
    MODEL = SilmaTTS()
    yield


app = FastAPI(title="Cartoon Studio Voice API", version="0.1.0", lifespan=lifespan)


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_TEXT_CHARS)
    speed: float = Field(default=1.0, ge=0.85, le=1.15)


@app.get("/health")
def health():
    return {
        "status": "ok" if MODEL is not None else "starting",
        "model": "silma-ai/silma-tts",
        "voice_profile_ready": REFERENCE_AUDIO.is_file() and REFERENCE_TEXT.is_file(),
    }


@app.post("/v1/voice-profile", dependencies=[Depends(require_token)])
async def set_voice_profile(
    audio: Annotated[UploadFile, File(description="Your own voice recording")],
    transcript: Annotated[str, Header(alias="X-Reference-Transcript")],
):
    if not transcript.strip() or len(transcript) > 2000:
        raise HTTPException(status_code=400, detail="Provide the exact spoken transcript (max 2000 characters)")
    suffix = Path(audio.filename or "").suffix.lower()
    if suffix not in {".wav", ".mp3", ".m4a", ".ogg", ".flac", ".webm"}:
        raise HTTPException(status_code=415, detail="Unsupported audio format")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DATA_DIR) as tmp:
        source = Path(tmp) / f"upload{suffix}"
        converted = Path(tmp) / "reference.wav"
        size = 0
        with source.open("wb") as out:
            while chunk := await audio.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_REFERENCE_BYTES:
                    raise HTTPException(status_code=413, detail="Audio exceeds 20 MB")
                out.write(chunk)
        proc = subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(source),
             "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le", str(converted)],
            capture_output=True, text=True, timeout=120,
        )
        if proc.returncode != 0 or not converted.is_file():
            raise HTTPException(status_code=400, detail="Could not decode audio; upload a clear WAV or MP3 recording")

        # Replace the profile atomically. Never store reference audio in the Git repo.
        temp_audio = DATA_DIR / "reference.wav.tmp"
        temp_text = DATA_DIR / "reference.txt.tmp"
        temp_audio.write_bytes(converted.read_bytes())
        temp_text.write_text(transcript.strip(), encoding="utf-8")
        temp_audio.replace(REFERENCE_AUDIO)
        temp_text.replace(REFERENCE_TEXT)

    return {"status": "saved", "sample_rate_hz": 24000, "channels": 1, "bytes": REFERENCE_AUDIO.stat().st_size}


def split_text(text: str, limit: int = CHUNK_CHARS) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    sentences = re.split(r"(?<=[.!?؟۔])\s+", text)
    chunks: list[str] = []
    current = ""
    for sentence in sentences:
        while len(sentence) > limit:
            cut = sentence.rfind(" ", 0, limit + 1)
            cut = cut if cut > 0 else limit
            piece, sentence = sentence[:cut].strip(), sentence[cut:].strip()
            if current:
                chunks.append(current)
                current = ""
            if piece:
                chunks.append(piece)
        candidate = f"{current} {sentence}".strip()
        if len(candidate) > limit and current:
            chunks.append(current)
            current = sentence
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


@app.post("/v1/tts", dependencies=[Depends(require_token)])
def synthesize(request: TTSRequest):
    if MODEL is None:
        raise HTTPException(status_code=503, detail="TTS model is still loading")
    if not REFERENCE_AUDIO.is_file() or not REFERENCE_TEXT.is_file():
        raise HTTPException(status_code=409, detail="Upload your voice profile first")
    chunks = split_text(request.text)
    if not chunks:
        raise HTTPException(status_code=400, detail="Text is empty")

    output_path = None
    with MODEL_LOCK, tempfile.TemporaryDirectory() as tmp:
        waves = []
        sample_rate = None
        for index, chunk in enumerate(chunks):
            chunk_path = Path(tmp) / f"chunk-{index:03d}.wav"
            try:
                _, sr, _ = MODEL.infer(
                    ref_file=str(REFERENCE_AUDIO),
                    ref_text=REFERENCE_TEXT.read_text(encoding="utf-8"),
                    gen_text=chunk,
                    file_wave=str(chunk_path),
                    seed=None,
                    speed=request.speed,
                )
                audio, actual_sr = sf.read(chunk_path, dtype="float32")
            except Exception as exc:
                raise HTTPException(status_code=502, detail=f"SILMA inference failed on chunk {index + 1}: {type(exc).__name__}")
            if audio.ndim > 1:
                audio = audio.mean(axis=1)
            sample_rate = int(actual_sr or sr)
            waves.append(audio)
            # Short pause between narration chunks for natural sentence separation.
            if index < len(chunks) - 1:
                waves.append(np.zeros(int(sample_rate * 0.22), dtype=np.float32))

        output_fd, output_name = tempfile.mkstemp(suffix=".wav")
        os.close(output_fd)
        output_path = Path(output_name)
        sf.write(output_path, np.concatenate(waves), sample_rate, subtype="PCM_16")

    return FileResponse(
        output_path,
        media_type="audio/wav",
        filename="cartoon-studio-narration.wav",
        background=BackgroundTask(output_path.unlink, missing_ok=True),
    )
