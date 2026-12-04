# Free Cloud Architecture and Cost Guardrails

Last reviewed: 2026-12-04

## Design decision

Use a hybrid cloud architecture rather than trying to run n8n, Chromium, FFmpeg, and persistent storage inside one small free web service.

### Control plane
- n8n Community Edition: orchestration only; no FFmpeg or browser rendering inside the n8n container.
- Supabase Postgres: durable workflow database and project memory.
- n8n instance storage must not be treated as durable. Configure PostgreSQL externally and keep binary data in object storage or remote services.

### Render plane
- GitHub Actions hosted runners on this public repository: run FFmpeg as an ephemeral cloud job, then upload the result directly to YouTube or R2.
- Use workflow_dispatch/repository_dispatch to start jobs from n8n.
- Keep rendering jobs bounded; fail safely on timeout, missing inputs, or quota exhaustion.
- Do not use a self-hosted runner on the user's phone or computer.

### Media and artifacts
- Cloudflare R2 is the preferred optional media store when the account's free allowance is available: 10 GB-month standard storage, 1 million Class A requests/month, 10 million Class B requests/month, free egress under the published free allowance.
- R2 is not mandatory for the first test: the GitHub Actions render job can download scene assets from approved URLs and upload the final video directly to YouTube as private.
- Supabase Storage free allowance is limited and the documented maximum file upload size is 50 MB on the free plan; do not use it as the main store for a 10–15 minute rendered MP4.

## Cost matrix

| Component | Free route | Recurrence / limit | Policy |
|---|---|---|---|
| n8n | Community Edition self-hosted | Software is free; hosting is not inherently free | Use free cloud hosting only; no n8n Cloud trial |
| Render hosting | Free web service | Sleeps after 15 min idle; 750 free instance-hours/workspace/month; ephemeral filesystem | Prototype only; do not rely on it for durable storage or always-on schedules |
| Supabase | Free plan | 500 MB DB/project, 1 GB Storage, 5 GB egress; projects may pause after inactivity | Dedicated project; monitor quotas; no paid upgrade |
| Gemini API | Free-tier eligible models | Model-specific RPM/TPM/RPD quotas; may change | Use only models explicitly showing free quota; disable paid billing |
| GitHub Actions | Public repository hosted runners | Standard runner usage is free for public repositories; job/runtime and artifact limits still apply | Render jobs only; avoid private-repo minute allocations |
| Cloudflare R2 | Free allowance | 10 GB-month, 1M Class A and 10M Class B requests/month | Optional; stay within allowance |
| Cloudflare Workers | Free plan | 100,000 requests/day, 10 ms CPU per request | Use only for lightweight webhooks/scheduling, not video rendering |
| Google Cloud TTS | Monthly free character allowance for eligible voices | Must enable billing; usage over quota can be charged | Excluded from default design because billing activation/overage risk conflicts with zero-charge rule |
| Pinterest API | Access subject to app approval and platform quotas | Not guaranteed for every account | Optional research/asset discovery only; never assume image reuse rights |
| YouTube Data API | API quota allocation | Daily quota and OAuth approval requirements | Upload privately first; monitor quota |

## Render free-tier facts

Render's published free web services:
- Spin down after 15 minutes without inbound traffic.
- Take about one minute to spin up after a request.
- Have an ephemeral filesystem; local SQLite/database files and downloaded assets disappear on restart, redeploy, or spin-down.
- Cannot attach persistent disks.
- Have 750 free instance-hours per workspace per calendar month.
- Free Postgres expires 30 days after creation; do not use it for durable project state.

Therefore:
- Do not put n8n SQLite on a free Render service.
- Do not store video files or long-lived assets on Render's filesystem.
- Use an external Postgres database and external object storage.
- Render free is a test/temporary option, not the sole production dependency.

## Supabase safety

Use a new, dedicated Supabase project for this system; do not reuse the existing SomaliTTS project or modify unrelated projects.
Before creating the project, verify the target organization and quoted cost. Create only if the quoted cost is exactly $0.
Use RLS on all exposed application tables. Never expose the service-role key in a client or Git repository.
Keep secrets in hosting environment variables, not in workflow JSON or Git.

## Quota and billing guardrails

1. Do not add a payment method solely to unlock a free tier.
2. Do not enable paid billing on Gemini, Google Cloud, or any other provider.
3. Where a provider requires billing activation or may auto-charge overage, exclude it unless the account can enforce a hard $0 spend cap.
4. On HTTP 429, quota exhaustion, or free-tier suspension: back off, store the state, and notify; never switch to a paid model automatically.
5. No silent fallback to a paid model.
6. Stop media uploads before exceeding free storage/egress limits.
7. Require explicit approval before public YouTube publication.

## First-video scope

Build one complete end-to-end test:
- One original Arabic cartoon analysis script.
- Target duration: 10–12 minutes only if the script and pacing support it; never pad.
- Approved visual sources only.
- Free-tier TTS with a test sample before full narration.
- FFmpeg rendering on a GitHub-hosted public runner.
- Technical QC (duration, resolution, audio presence, subtitles, file integrity).
- Upload to YouTube as private/unlisted; no automatic public release until the user approves.

## Known blockers requiring user-side authorization

- Confirm the Render workspace before inspecting or changing services.
- Confirm the Supabase organization before creating a dedicated project.
- User must provide/authorize provider API credentials (Gemini, YouTube OAuth, Pinterest if approved).
- If a second Render account is required, authenticate that account through the Render connector; a different ChatGPT conversation/account is not required, but the connected Render identity must be re-authorized.
