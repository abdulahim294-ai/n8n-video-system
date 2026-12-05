# Cartoon Studio Director Orchestrator v1.0

## Purpose
Importable n8n control-plane workflow. It accepts one Arabic cartoon-analysis project request, creates a durable run in the isolated `cartoon_studio` schema through the worker API, then executes the eight specialist stages in strict order. The worker persists task outputs/checkpoints and caps attempts at three. The final response is a review package; the run is paused at `human_review`.

## Import
Import `workflows/cartoon_studio_director_v1.json` into n8n 3.4.4. Keep it inactive until the worker has been deployed and all credentials/variables below are configured.

## Trigger
`POST /webhook/cartoon-studio/v1/run`

Header authentication is enabled. Create an n8n Header Auth credential named **Cartoon Studio Start Trigger**. The exact header name/value is your choice; callers must supply it.

Example JSON body:
```json
{
  "project_id": "EXISTING_CARTOON_STUDIO_PROJECT_UUID",
  "topic": "لماذا تبدو شخصية ... حزينة دائماً؟",
  "character_name": "اسم الشخصية",
  "source_work": "اسم المسلسل الكرتوني",
  "target_duration_minutes": 10,
  "idempotency_key": "a-unique-key-at-least-12-chars",
  "editorial_notes": "تحليل جاد وذكي مع فكاهة خفيفة."
}
```

The project must already exist in `cartoon_studio.projects`, be Arabic (`language_code='ar'`), `cost_policy='free_only'`, and `max_paid_budget=0`.

## Required n8n variables
- `CARTOON_STUDIO_WORKER_URL`: base URL of the separately hosted Python worker, without a trailing slash.

## Required n8n credentials
- `Cartoon Studio Start Trigger`: Header Auth credential protecting the public start webhook.
- `Cartoon Studio Worker API`: Header Auth credential sending `X-Worker-Token` to the worker. The credential's header name must be exactly `X-Worker-Token`; its value must match `CARTOON_STUDIO_WORKER_TOKEN` on the worker host.

## Stage order
1. Research
2. Creative Strategy
3. Scriptwriting
4. Character Analysis
5. Visual Direction
6. Voice Preparation — fixed VoiceTut speaker Hassan
7. Quality Assurance
8. Production Packaging

The workflow intentionally contains no Code nodes, FFmpeg, Chromium, YouTube publishing, or direct DB credential. This avoids reliance on the currently unreliable n8n JavaScript task runner and keeps the Render control plane lightweight.

## Voice limitation
Voice Preparation pins the speaker to Hassan and emits <=900-character chunks with the approved settings. The separate workflow `workflows/voice/voicetut_hassan_segment_tts.json` synthesizes one chunk to WAV. Long-form audio generation is not yet automatically called by this Director workflow because durable media storage (Google Drive or an approved object store) has not been provisioned. Do not store a full episode's WAV files in n8n execution memory or the ephemeral Render filesystem. This is an explicit integration gate, not a hidden assumption.

## Human approval
The workflow never publishes. The worker marks the run `paused` at `human_review`. A user must review facts, script, visuals, rights, audio and package before any external upload or public release.

## Verification status
- JSON structure and node connection graph can be checked offline.
- The workflow has not been imported or executed in the user's n8n instance.
- The worker service has not been deployed.
- Required DB login, free-only model gateway quota, worker token, worker host, durable audio storage and Drive OAuth are not configured.
- No Render or Supabase production setting was changed by this branch.
