# Cartoon Intelligence — Cloud Video Automation

A cloud-only, zero-paid-cost-first production pipeline for original long-form Arabic cartoon analysis videos.

## Non-negotiable constraints
- No local processing, phone processing, Termux, or desktop dependency.
- No paid service, trial conversion, paid API, or billing-enabled overage without explicit approval.
- Persist workflow state and project data outside ephemeral compute.
- Render only in disposable cloud workers; store outputs in cloud object storage or upload directly to YouTube.
- Treat free quotas as hard ceilings. Stop safely before any paid overage.
- Do not scrape Pinterest or assume Pinterest images are reusable. Store source and rights metadata for every asset.

## Planned pipeline
1. Discover topics and trends.
2. Deduplicate against the channel's Supabase history.
3. Score topics for audience demand, originality, research depth, visual availability, and long-form potential.
4. Build a sourced research dossier.
5. Draft and fact-check an original Arabic script.
6. Break the script into timed scenes.
7. Find visual assets and record licensing/usage status.
8. Generate Arabic narration and subtitles.
9. Dispatch rendering to a disposable cloud runner.
10. Run technical and editorial quality checks.
11. Upload as private/unlisted first.
12. Publish only after the configured approval gate.

## Cloud-first deployment
- Orchestration: n8n Community Edition, self-hosted on a free cloud web-service tier where available.
- Persistent workflow database: dedicated Supabase Postgres project (not the existing SomaliTTS database).
- Project metadata: Supabase Postgres.
- Large media: Cloudflare R2 free allowance or direct upload from a GitHub Actions public runner to YouTube.
- Rendering: GitHub Actions hosted runner in this public repository; no local FFmpeg.
- AI: Gemini API free-tier models with quota guards and a non-paid fallback.
- Voice: test free recurring cloud TTS quota first; use Edge TTS only as a best-effort fallback, never as a guaranteed SLA.
- Publishing: YouTube Data API with explicit private/unlisted default and human approval gate.

## Important limitations
A zero-cost architecture cannot honestly promise always-on n8n, unlimited AI, unlimited TTS, or unlimited video rendering. Free services can sleep, change quotas, or impose eligibility limits. The system must pause and notify rather than silently upgrade or incur charges.

## Current status
Architecture and existing connected resources are being audited. No resources are deleted and no paid services are enabled by this repository.
