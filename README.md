# Cartoon Studio Cloud

A cloud-first production system for original Arabic cartoon-analysis videos. The first release focuses on research, character analysis, Arabic scripting, minute-level production planning, quality control, and a reviewable delivery package. Public publishing remains approval-gated.

## Architecture
- **n8n on Render:** orchestration/control plane only. Do not render video or store durable media on this service.
- **Supabase Postgres:** durable workflow state. The current deployment uses the isolated `cartoon_studio` schema inside the existing SOMA project; it does not modify the `public` or `n8n` schemas.
- **Google Drive:** human-readable documents and deliverable archive.
- **GitHub:** source code, SQL migrations, workflow definitions, and CI/render job definitions.
- **Cloud render workers:** separate ephemeral jobs; never run FFmpeg/Chromium inside the small n8n service.

## Approved agent architecture
A central Studio Director coordinates eight sequential specialist agents:
1. Research
2. Creative Strategy
3. Scriptwriting
4. Character Analysis
5. Visual Direction
6. Voice Preparation
7. Quality Assurance
8. Production Packaging

Agents are logical roles/sub-workflows, not eight separate paid services. Deterministic routing, validation, checkpointing, and file operations should not consume LLM calls.

## Reliability and safety
- Every run has checkpoints, idempotency keys, explicit states, and bounded retries (maximum three attempts per task).
- Failed stages stop safely; completed stages are not repeated unnecessarily.
- The v1.0 database enforces a free-only cost policy. Paid providers and automatic paid fallback are excluded.
- Rights-unverified visual/audio assets cannot be marked publishable.
- YouTube uploads remain private/unlisted until a separate user approval.
- Never commit secrets, API keys, OAuth tokens, database passwords, or the n8n encryption key.

## Verified infrastructure state (2026-12-05)
- Render service `cartoon-studio-control` is deployed and reports a live deployment.
- The service currently emits JavaScript task-runner broker connection errors. Therefore, a live editor is not proof that Code-node execution or complete workflows are reliable. A matching external task-runner deployment and end-to-end test are still required before production use.
- The Supabase `cartoon_studio` schema has 22 tables, RLS enabled on all 22, and no schema usage/create grants for `anon`, `authenticated`, or `service_role`.
- A non-login group role `cartoon_studio_worker` owns the intended application permission model. A dedicated login credential and n8n PostgreSQL credential still need to be provisioned before workflows can access the schema.
- The legacy `supabase/migrations/001_cartoon_studio.sql` is not the applied schema and must not be run; it targets `public`. The isolated schema migration is tracked separately.
- No complete end-to-end production workflow or media-render job is certified yet.

## Repository map
- `Dockerfile.control-plane`: pinned n8n control-plane image.
- `supabase/migrations/`: database migrations.
- `docs/`: architecture, operating procedures, security, and deployment notes.
- `.env.example`: variable names only; never copy real secrets into Git.

## $0 operating rule
Use only explicitly free quotas. If a quota is exhausted, pause and resume later. Do not enable paid billing, paid trials, overage, or automatic upgrades. Free hosting is best-effort and does not guarantee uptime or daily delivery.
