# Cartoon Studio Director v1.1 — Import and Operations

## What this export contains

Import `workflows/cartoon_studio_director_v1.json` into n8n 3.4.4.

The workflow is deliberately inactive and contains 21 nodes:
- Authenticated run intake with required-field validation.
- Durable run creation through the separate Cartoon Studio worker.
- Eight strictly sequential specialist stages: Research, Creative Strategy, Scriptwriting, Character Analysis, Visual Direction, Voice Preparation (fixed Hassan profile), Quality Assurance, and Production Packaging.
- A hard QA gate: `block` returns HTTP 422 and never reaches packaging; `pass` and `revise` may reach the review-package stage. A revise result remains review-only.
- Authenticated run-status and cancellation endpoints.
- No Code nodes, shell commands, FFmpeg, Chromium, public publishing, or direct database credentials.

## Required n8n configuration

Create these credentials:
1. **Cartoon Studio Start Trigger** — Header Auth credential used by all three incoming webhooks.
2. **Cartoon Studio Worker API** — Header Auth credential with header name exactly `X-Worker-Token`; value must match the worker's `CARTOON_STUDIO_WORKER_TOKEN`.

Create the n8n variable:
- `CARTOON_STUDIO_WORKER_URL` — worker base URL, without a trailing slash.

The workflow remains inactive until the worker is deployed separately, the dedicated database login is provisioned, and the model provider's free quota and billing/overage protections are independently verified. Do not use the database owner, `postgres`, or `service_role`.

## Webhook API

All three endpoints require the **Cartoon Studio Start Trigger** Header Auth credential.

### Start a run

`POST /webhook/cartoon-studio/v1/run`

Example JSON body:

```json
{
  "project_id": "EXISTING_PROJECT_UUID",
  "topic": "تحليل شخصية كرتونية",
  "character_name": "اسم الشخصية",
  "source_work": "اسم المسلسل",
  "target_duration_minutes": 10,
  "idempotency_key": "unique-request-key-2026-001",
  "editorial_notes": "تحليل عربي جاد وذكي مع فكاهة خفيفة."
}
```

The project must already exist in `cartoon_studio.projects`, use Arabic, `cost_policy='free_only'`, and `max_paid_budget=0`. The worker enforces the detailed Pydantic limits and idempotency contract.

### Inspect a run

`POST /webhook/cartoon-studio/v1/status`

Body:

```json
{ "run_id": "WORKFLOW_RUN_UUID" }
```

### Cancel a run

`POST /webhook/cartoon-studio/v1/cancel`

Body:

```json
{ "run_id": "WORKFLOW_RUN_UUID" }
```

Cancellation is cooperative at the worker/database layer. It does not guarantee interruption of an in-flight model-provider HTTP request; verify the worker cancellation behavior before relying on it for hard cost control.

## Execution and timeout behavior

This export uses the current worker's synchronous stage API. Each stage HTTP request has a 10-minute node timeout, and n8n's workflow execution timeout is set to 0 (no workflow-level timeout). The worker owns the maximum-three-attempt policy; n8n does not add a second retry loop.

This is not yet a queue-backed asynchronous orchestration. Long runs can occupy an n8n execution and the incoming webhook until completion. For production scale, the worker must first expose a durable enqueue/claim/lease model and return a run ID immediately; only then should the Director be converted to queue-driven polling or callbacks. Do not mistake the status endpoint for proof that stage execution is asynchronous.

## Important capability boundaries — do not assume these are implemented

- Research currently uses the configured model gateway. It does **not** perform live web search or independently verify source URLs. Research output must be treated as candidate evidence until manually verified.
- Voice Preparation locks the content contract to VoiceTut Hassan and prepares bounded narration chunks. The Director does **not** invoke the separate Hassan TTS workflow, persist WAV files, or assemble a full episode soundtrack.
- No Google Drive upload, private object storage, subtitle-file export, thumbnail rendering, CapCut project generation, or YouTube publishing is performed by this export.
- The current worker implementation persists script/segments and character analysis, plus task checkpoints. Research evidence, visual/audio assets, complete QA reports/findings, and final deliverable-item records still require implementation and database integration before the system can claim complete durable production provenance.
- Rights-unverified media is not cleared for reuse. Pinterest and other discovery links are not licenses.
- The final output is for human review only. There is no automatic public release.

## Safe activation checklist

1. Import the JSON and confirm the three webhook paths are unique.
2. Create the two Header Auth credentials and the worker URL variable.
3. Deploy the worker separately with a dedicated least-privilege database login.
4. Confirm the worker token matches the n8n credential; never commit either secret.
5. Verify free quota, billing disabled, and no paid fallback at the model provider.
6. Test `/health`, then run a small test project.
7. Verify stage ordering, run status, cancellation behavior, QA block behavior, and the persisted records.
8. Keep this workflow inactive until all checks pass. Do not deploy it to the existing Render n8n control plane as part of this file change.

## Validation status

The JSON export was parsed and its node IDs, connection targets, webhook paths, HTTP expressions, worker credential references, inactive state, and no-Code-node constraint were checked through the GitHub connector after the final write. This does not prove import compatibility or successful execution in the user's live n8n instance.
