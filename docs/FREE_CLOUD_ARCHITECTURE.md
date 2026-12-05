# Free Cloud Architecture and Cost Guardrails

Last reviewed: 2026-12-05

## Design decision

Use a hybrid cloud architecture. The n8n service is the control plane; rendering, durable state, and archive storage stay outside its small container.

### Control plane
- n8n Community Edition on Render.
- PostgreSQL state in Supabase.
- No FFmpeg, Chromium, large media downloads, or durable files in the n8n container.
- Render free services sleep after inactivity and have ephemeral filesystems. Treat this as best-effort prototype hosting, not guaranteed production uptime.

### Database boundary — current implementation

The live deployment uses the existing SOMA Supabase project with a separate `cartoon_studio` schema. This is a deliberate $0-compatible compromise and **not equivalent to a separate Supabase project**.

- Only `cartoon_studio` objects are created by the Cartoon Studio migration.
- Existing `public` financial tables and the `n8n` internal schema are outside the migration.
- `anon`, `authenticated`, and `service_role` have no schema usage/create access.
- All 22 application tables have RLS enabled and a worker-role policy.
- The non-login group role `cartoon_studio_worker` defines the application permission boundary.
- A dedicated login role and encrypted n8n credential must be provisioned before workflows can use it.
- Because the project is shared, database size, compute, backups, and availability remain shared with SOMA. A separate Supabase project is a stronger isolation/failure boundary and must be cost-checked and explicitly approved before creation.

Do not expose `cartoon_studio` through the Data API. Do not put service-role keys or database-owner credentials in workflows or public clients.

### Render plane
- Render hosts n8n only.
- The live service uses a pinned n8n image version in `Dockerfile.control-plane`.
- Current logs show JavaScript task-runner broker connection errors. n8n's internal task-runner mode is deprecated; production Code-node execution requires external task runners. The runner image must match the exact n8n image version.
- Do not switch the main service to external mode until a matching runner service, shared secret, reachable broker endpoint, and end-to-end test are in place.
- Avoid Code nodes in the initial workflow where deterministic n8n nodes can perform the task.

### Render plane for media
- Use ephemeral GitHub-hosted runners for FFmpeg only after a validated workflow is committed.
- Each render job must have explicit input URLs, timeout, output checksum, QC result, and artifact upload destination.
- Do not assume free runner capacity is unlimited; respect repository eligibility, concurrency, job limits, and usage policy.
- Keep render outputs out of the Git repository.

### Media and artifacts
- Google Drive is the current human-facing archive and deliverable store.
- Cloudflare R2 is optional and only after verifying current free allowance and credentials.
- Supabase Storage is not the main video store; do not send final long-form MP4s to it by default.
- Render filesystem is ephemeral.

## Cost matrix

| Component | Free route | Constraint | Policy |
|---|---|---|---|
| n8n | Community Edition | Hosting is separate; workflow execution uses resources | No paid n8n Cloud trial |
| Render | Free web service | Sleeps, ephemeral disk, limited CPU/RAM and monthly instance hours | Prototype/control plane only |
| Supabase | Existing free project/schema | Shared DB quota, compute, backups, and failure domain with SOMA | Monitor usage; never alter unrelated schemas |
| GitHub Actions | Public repository hosted runners | Subject to GitHub policy, job limits, concurrency, and eligibility | Use for bounded ephemeral jobs only |
| Google Drive | Personal Google Account quota | Shared quota across Drive, Gmail, and Photos | Keep temporary artifacts under control |
| Gemini/other AI | Eligible free-tier quota only | Model-specific quotas change | Pause on quota exhaustion; no paid fallback |
| YouTube Data API | Standard API quota | OAuth and quota constraints | Private/unlisted first; approval before public release |
| Cloudflare R2 | Free allowance if available | Storage and request thresholds can change | Optional; verify before use |

## Non-negotiable $0 rules

1. No paid APIs, paid trials, subscriptions, billing activation, overage, or automatic upgrades.
2. If a provider quota is exhausted, persist state and pause.
3. Never silently switch to a paid model or service.
4. Do not add a payment method just to unlock a free tier.
5. Require explicit user approval for any future paid spend.
6. Stop uploads before exceeding a free storage or egress allowance.
7. Public YouTube publishing always requires a separate approval.

## First end-to-end pilot gates

1. Verify Render control-plane health and resolve task-runner architecture.
2. Provision a dedicated login role as a member of `cartoon_studio_worker`; do not use the database owner.
3. Create the encrypted PostgreSQL credential in n8n.
4. Import and test the Director and specialist sub-workflows.
5. Authorize Google Drive OAuth and verify folder/file creation.
6. Configure one explicitly free AI/TTS provider and test a short sample.
7. Run one complete episode through research, script, segments, QA, and packaging.
8. Test one cloud render job and validate file integrity.
9. Upload privately/unlisted only if separately authorized.
10. Review logs, quota, rights, and recovery behavior before enabling schedules.

## Current blockers

- Render task-runner broker errors are present in logs.
- External task runner is not deployed.
- The worker group role exists but has no login member yet.
- n8n does not yet have a dedicated Cartoon Studio PostgreSQL credential.
- Drive OAuth, provider credentials, importable n8n workflows, and cloud render workflow are not yet certified.
