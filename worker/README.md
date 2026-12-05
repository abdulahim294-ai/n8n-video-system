# Cartoon Studio Agent Worker

FastAPI worker for the eight logical specialist roles coordinated by n8n. It is intentionally separate from the small n8n control plane: no FFmpeg, Chromium, or model inference runs inside n8n.

## Endpoints
- `GET /health`
- `POST /v1/runs` — validate project, enforce Arabic + free-only policy, create an idempotent run and eight task records.
- `POST /v1/runs/{run_id}/stages/{stage_key}` — run one specialist in strict order, save attempts/checkpoints, retry up to three times, and return cached output for a completed stage.
- `GET /v1/runs/{run_id}` — inspect persisted run and task state.
- `POST /v1/runs/{run_id}/cancel` — cancel a non-terminal run.

## Stages
`research → creative_strategy → scriptwriting → character_analysis → visual_direction → voice_preparation → quality_assurance → production_packaging`

## Required environment
See `.env.worker.example`. The database URL must use a dedicated login role that is a member of `cartoon_studio_worker`; never use the database owner, postgres, service_role, or a Supabase API key. The current schema intentionally has no application login credential, so provisioning that credential is a separate prerequisite.

The model gateway must be OpenAI-compatible and have a verified free quota. The service fails closed unless `MODEL_FREE_QUOTA_CONFIRMED=true`. This flag is an operator assertion, not a billing detector: the operator must confirm the provider account has no paid fallback, overage, or billing exposure. There is no automatic provider fallback.

## Security and reliability
- All non-health endpoints require `X-Worker-Token`.
- Strict request models reject unknown fields.
- Idempotency key hashes and request fingerprints are stored; conflicting reuse returns HTTP 409.
- Tasks are ordered, checkpointed, and capped at three attempts.
- Completed tasks return their stored output on retry; they are not called again.
- Errors are redacted/truncated to bounded summaries; secrets are never logged.
- No public publishing, no YouTube OAuth, no media download, no FFmpeg, and no automatic paid API fallback.
- The final run is paused at `human_review`; a human must review before any release.

## Voice
Voice Preparation locks the output to VoiceTut **Hassan**, Egyptian Arabic (`ar-EG`), with the approved generation settings. It creates bounded narration chunks (≤900 characters). The separate n8n workflow in `workflows/voice/voicetut_hassan_segment_tts.json` performs one segment's WAV synthesis. Audio persistence is deliberately not enabled until an approved durable storage destination (Drive or object storage) is configured. Do not keep long-form audio in n8n execution memory or on an ephemeral Render filesystem.

## Run locally
```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

This service has not been deployed. Do not set the production n8n worker URL until the DB login, provider quota, and a separate worker host have been configured and tested.
