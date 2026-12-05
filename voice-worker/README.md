# Cartoon Studio — SILMA Voice API (prototype)

This is a separate GPU worker, **not part of the Render n8n control-plane image**. It accepts the user's own voice recording as a private reference profile and uses SILMA TTS for Arabic narration. It is an integration scaffold; it has not yet been deployed or load-tested.

## Why SILMA
The upstream model card documents Arabic/English TTS, instant voice cloning from under 8 seconds of reference audio, and Apache-2.0 model weights. The upstream inference interface requires both `ref_file` and the matching `ref_text`. Model weights are approximately 2.6 GB. See:
- https://huggingface.co/silma-ai/silma-tts
- https://github.com/SILMA-AI/silma-tts
- Official demo: https://huggingface.co/spaces/silma-ai/silma-tts-v1-demo

## Runtime boundary
- Deploy this service on a GPU-capable worker; do not deploy the model inside the free Render n8n service.
- Mount persistent storage at `/data` (or set `VOICE_DATA_DIR`) and persist Hugging Face model cache (set `HF_HOME`).
- Install FFmpeg in the worker image.
- Set `VOICE_API_TOKEN` to a long random secret. Never commit it.
- Python package dependencies are in `requirements.txt`. Validate compatible CUDA/PyTorch versions on the chosen GPU host before pinning a production image.

## API
- `GET /health` — readiness and whether a voice profile exists.
- `POST /v1/voice-profile` — multipart field `audio`; header `X-Reference-Transcript` must contain the exact words spoken in the recording. Requires `Authorization: Bearer <VOICE_API_TOKEN>`.
- `POST /v1/tts` — JSON `{"text":"...","speed":1.0}`; returns WAV. Requires the same bearer token.

The profile endpoint normalizes the recording to mono 24 kHz WAV and stores it only on the mounted private volume. The TTS endpoint splits long text into short segments, synthesizes them with the same reference voice, and joins them with short pauses.

## Voice recording guidance
Record only your own voice, in a quiet room, with one speaker, no music, no echo, and consistent microphone distance. Aim for 20–40 seconds of clear speech (the model supports shorter references, but a longer clean sample gives us more material to inspect). Read the transcript naturally, without acting or whispering. Keep the exact transcript; do not paraphrase it.

Before making the profile the channel's permanent voice, listen to short tests in the intended serious, calm narration style. A cloned voice can still sound unnatural; acceptance is based on actual listening, not model claims.

## Current limitations
- Prototype only: no deployment, persistent-volume provisioning, API secret provisioning, n8n credential, or end-to-end test has been performed.
- No public upload endpoint should be exposed without HTTPS and the bearer token.
- A single worker process is serialized around model inference. Scale only after testing GPU memory and concurrency.
- Long-form narration timing, pronunciation, prosody, Arabic punctuation, and audio quality still need a real sample-based QA pass.
- The user's voice recording is personal data. Keep it private, do not commit it to Git, and do not reuse it outside this project.
