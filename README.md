# Cartoon Studio Cloud — Daily Video Automation

A cloud-only, $0-first production system for original Arabic cartoon-analysis videos.

## Core design
- One editorially strong long-form video per day as a target; usual duration 9–12 minutes when the subject supports it.
- No phone, Termux, laptop, or local rendering.
- Multi-agent roles orchestrated as reusable n8n sub-workflows, not 17 separate paid services.
- Segment production in approximately one-minute units, followed by continuity review and final assembly.
- Google Drive is the deliverables/archive layer; Supabase is the workflow database and source of truth.
- GitHub Actions on this public repository is the preferred ephemeral cloud render worker.
- Render is a candidate n8n control-plane host only; free hosting is not an uptime guarantee.

## Main documents
- [Full cloud production blueprint](docs/CARTOON_STUDIO_CLOUD_BLUEPRINT.md)
- [Free-tier architecture and cost guardrails](docs/FREE_CLOUD_ARCHITECTURE.md)
- [Initial Supabase schema](supabase/migrations/001_cartoon_studio.sql)
- [Environment variable template](.env.example)

## Production stages
1. Discover and score topics; deduplicate using Supabase.
2. Research, source-check, and write the Arabic script.
3. Split into minute-level segments with continuity metadata.
4. Find visuals through Pinterest where permitted, then Pexels, Pixabay, Commons/public-domain, or original graphics.
5. Generate consistent Arabic narration, subtitles, and sound design.
6. Render segments in cloud jobs; QC and assemble the final video.
7. Generate four thumbnail concepts; select and test/change according to channel eligibility and measured performance.
8. Upload privately/unlisted to YouTube; publish only under the configured approval policy.
9. Review CTR, retention, watch time, and subscriber conversion.

## $0 rules
- No paid APIs, paid trials, subscriptions, billing-enabled overage, or automatic upgrades.
- If a free quota is exhausted, pause and resume after reset; never silently switch to paid.
- Never assume Pinterest images are reusable; preserve asset source and rights metadata.
- Never delete existing projects or user data to make room without explicit approval.
- Keep this repository public while using GitHub-hosted public runners under their free eligibility.

## Current state
The architecture blueprint and initial database schema are committed. Live deployment still requires the intended Render account connection, a dedicated Supabase project confirmed at $0, Google Drive OAuth, and user-authorized free API credentials. No paid resources have been created.
