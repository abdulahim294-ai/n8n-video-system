# VoiceTut Hassan integration — Cartoon Studio

## Fixed voice profile
- Provider: VoiceTut Egyptian TTS (Hugging Face Space)
- Speaker: `Hassan` (fixed; no runtime voice switching)
- Language: Egyptian Arabic (`arz`)
- Generation: 32 diffusion steps, guidance 2.0, speed 0.96, denoise enabled
- Space: https://huggingface.co/spaces/hugging-apps/voicetut-egyptian-tashkeel

## Import
Import `workflows/voice/voicetut_hassan_segment_tts.json` into n8n. The webhook is configured for Header Auth: create/select an n8n Header Auth credential for trusted internal callers before activation, and send the matching header from the Director workflow. Activate only after validating the endpoint in the target n8n instance. It exposes:
- `POST /webhook/cartoon-studio/voice/hassan`
- JSON body: `{"narration_text":"...","project_id":"...","workflow_run_id":"...","segment_id":"..."}`
- Response: generated WAV binary, with `X-Cartoon-Studio-Voice: Hassan`.

## Orchestrator connection
In the Director workflow's Voice Preparation stage, call the webhook once per `episode_segments` narration segment, passing the segment text and IDs. Store the returned WAV in the project's private object storage and create an `audio_assets` row with:
- `provider_key = "voicetut"`
- `voice_profile = "Hassan"`
- `language_code = "ar-EG"`
- `codec = "wav"`
- `rights_status = "review_required"` until the model, dataset and Space terms are reviewed for the intended distribution.

Do not send an entire 10-minute script in one request. The Space currently caps each generation request at 1,000 characters; this adapter enforces a 950-character segment limit. The Director must split narration at sentence boundaries and invoke this subworkflow sequentially or with conservative concurrency. Join the segment WAV files in the existing production/render stage; this adapter intentionally returns one WAV per segment.

## Operational constraints
- Public Hugging Face ZeroGPU Space; availability and latency are not guaranteed.
- This workflow uses the Space's Gradio queue API (`/gradio_api/call/generate`) and polls its event stream with a bounded 25-check timeout.
- No HF token is embedded. No secrets are required for the public demo.
- Test the direct HTTP/Gradio flow in the target n8n instance before activating. A successful Hugging Face MCP invocation proves the model generated audio, but does not by itself prove the n8n HTTP path, webhook response, storage write, or full Director integration.
- No Render deployment, Supabase schema change, storage bucket creation, or main-branch merge is included.
