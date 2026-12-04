# Cartoon Studio Cloud — Production Blueprint v2

Last updated: 2026-12-04

## Objective
Produce one original Arabic long-form cartoon-analysis video per day, entirely in cloud services. No phone, Termux, laptop, or local rendering. Editorial target: usually 9–12 minutes, but never pad a video to reach a duration. Voice identity: serious, intelligent Arabic narration, thoughtful analysis, restrained humor, emotional storytelling, no face reveal.

Coverage: character analysis, psychology, relationships, memorable scenes, classic childhood nostalgia, Cartoon Network history, modern cartoons, storytelling, world-building, comparisons, and rankings.

## Cloud architecture
- n8n Community Edition on a cloud web service (Render is a candidate, not guaranteed always-on production hosting).
- Supabase Postgres for durable state, workflow ledger, topic history, and analytics.
- Google Drive as the human-readable archive and deliverable library.
- GitHub for source code, workflow JSON, schemas, and cloud rendering jobs.
- Google OAuth 2.0 for Drive; credentials stay in n8n credentials/environment variables, never Git.
- Cloud render workers process each segment and final assembly. No local processing.

Render Free is best-effort prototype hosting only: services sleep after inactivity, use ephemeral filesystems, and do not support one-off jobs. Do not run durable SQLite or store video files there.

GitHub Actions standard hosted runners are free/unlimited for public repositories, with ubuntu-latest documented at 4 CPU, 16 GB RAM, and 14 GB SSD. This is an ephemeral job runner, not persistent storage or an always-on server. Keep the repository public and stop jobs if eligibility changes; never incur private-runner charges.

## Multi-agent team
Agents are logical n8n roles, not separate servers or subscriptions. Reuse model endpoints and quota guards.

1. Executive Producer — daily topic/category and quota controller.
2. Trend Scout — trends, search demand, audience questions.
3. Research Agent — credible sources and factual dossier.
4. Deep Analysis Agent — character motivation, relationships, themes.
5. Fact Checker — verifies names, dates, episodes, and claims.
6. Scriptwriter — Arabic narration, hook, narrative arc, payoff, CTA.
7. Story Editor — pacing, emotional flow, removes repetition/padding.
8. Visual Director — scene and shot planning.
9. Pinterest Scout — discovery only where API access and terms permit.
10. Backup Visual Scout — Pexels, Pixabay, Commons, licensed sources.
11. Rights Auditor — records creator, source URL, license/permission, date; blocks unverified assets.
12. Voice Director — consistent Arabic voice and settings.
13. Segment Editor — minute-level assembly, transitions, effects, subtitles.
14. Thumbnail Director — four concepts and scoring.
15. QC Auditor — technical, editorial, rights, audio/video checks.
16. Publishing Manager — private/unlisted upload and metadata.
17. Growth Analyst — CTR, retention, watch time, and audience feedback.

Implement these as reusable prompts/sub-workflows with typed JSON contracts. Do not make 17 LLM calls by default; use deterministic code for routing, file operations, QC, and scoring.

## Daily pipeline
A. Discover topics from YouTube trends/search, public web sources, and audience discussions. Rotate categories. Deduplicate against Supabase. Score originality, relevance, evidence quality, emotional depth, visual availability, competition, and long-form potential.

B. Research and write. The researcher and fact-checker work independently of the scriptwriter. Produce an Arabic script with a strong hook, context, narrative progression, analysis, payoff, and CTA. Reject unsupported claims, repetition, and padding.

C. Split into approximately 60-second production segments (not rigidly exactly 60 seconds). Each segment includes:
- segment ID and sequence number
- narration text and target duration
- previous/next segment continuity summary
- opening/closing transition instructions
- purposeful visual beats (rough starting guide: 5–10 per minute, adjusted to story)
- asset list with rights metadata
- music/ambience/SFX cues from permitted sources
- subtitle timing
- render status, retry count, and output file IDs

D. Render segments independently, QC them, then assemble in order. Maintain the same voice, loudness, fonts, color treatment, and motion language. Every cut must support the narration; do not cut just to maximize shot count.

## Visual-source failover
1. Pinterest API/search only if authorized and technically supported.
2. Pexels API.
3. Pixabay API.
4. Wikimedia Commons / public-domain / Creative Commons sources after checking each exact license.
5. Original motion graphics, diagrams, timelines, typography, and non-infringing generated illustrations.

If a provider fails or reaches quota, switch to the next approved source. If no rights-cleared asset exists, use original visuals or pause that scene. Do not scrape around failed APIs or assume Pinterest images are reusable.

Pixabay requires caching search results for 24 hours and prohibits systematic mass downloads; respect its API conditions. Pexels has default request limits and may allow free increases subject to attribution requirements.

## Minute-level editing style
Mix purposeful cuts, zooms, pans, overlays, maps, character timelines, captions, diagrams, licensed backgrounds, and permitted short excerpts. Layer narration, permitted ambience/music, and restrained sound effects. Duck music under speech; normalize and check clipping, silence, and channel balance. Ensure Arabic RTL subtitle shaping and legible fonts.

Cartoon excerpts are copyrighted material and can trigger Content ID or monetization issues. Commentary/criticism may be legally relevant in some jurisdictions, but fair use is fact-specific and not guaranteed. Prioritize original analysis and licensed/public-domain visuals; retain a rights/source log. Avoid repetitive slideshows and minimally transformed compilations.

## Google Drive structure
Create root folder Cartoon Studio with:
- 00_Admin
- 01_Ideas
- 02_Research
- 03_Scripts
- 04_Assets_Approved
- 05_Audio
- 06_Segments
- 07_Final_Videos
- 08_Thumbnails
- 09_Analytics
- 10_Rights_and_Licenses
- 99_Temporary

Supabase is the source of truth for state and IDs; Drive stores files and deliverables. Keep final MP4, script, narration, subtitles, thumbnail variants, and rights manifest. Delete temporary renders after successful final upload.

A standard personal Google Account includes up to 15 GB shared across Drive, Gmail, and Photos. At 4 Mbps, a 10-minute video is roughly 300 MB before overhead; 15 GB could hold about 50 such videos only if the entire quota is available. Actual capacity depends on existing usage and bitrate.

## Thumbnail lifecycle
- Generate four distinct 16:9 concepts per video.
- Score mobile-size legibility, focal point, contrast, text count, accuracy, and similarity to recent uploads.
- Select one launch thumbnail; keep three alternatives.
- If eligible, use YouTube Studio Test & Compare: up to three variants, winner selected based on watch time. It is currently desktop-only, requires advanced features, and excludes some video/privacy categories. Do not assume the Data API can control native experiments.
- YouTube API thumbnail replacement is not an A/B test and costs about 50 quota units per call.
- Review at days 30, 60, and 90. Change only when enough impressions and performance data exist.
- At final review, restore the original only if data supports it; otherwise retain the proven winner.

## Publishing and analytics
Upload private/unlisted by default. Validate title, description, language, category, captions, thumbnail, playlist, and processing status. Public release follows the configured approval policy. Measure impressions CTR, average view duration, first-30-second retention, relative retention, watch time, returning viewers, and subscriber conversion. Views and monetization cannot be guaranteed.

## Failover and reliability
Every provider has health checks, quota tracking, bounded retries, exponential backoff, 429 cooldown, provider fallback, checkpoints, idempotency keys, dead-letter handling, and notifications.

- Pinterest unavailable -> Pexels -> Pixabay -> verified Commons/public-domain -> original graphics.
- Gemini quota exhausted -> another configured free-tier model -> pause and resume after reset. Never paid fallback.
- TTS quota exhausted -> pre-tested free alternative -> pause voice stage.
- Render worker fails -> bounded retry on another eligible public runner or smaller segment.
- Drive unavailable -> queue only if another approved free cloud store exists; otherwise pause archiving safely.
- YouTube auth/quota failure -> retain final video and metadata in Drive; retry after recovery.

## Hard $0 controls
No payment method, paid trial, subscription, paid API, overage, or automatic upgrade. Use only explicit free-tier models and quotas. No silent paid fallback. If a free quota is exhausted, pause and resume later. Daily delivery is a target, not a guarantee under a strict zero-cost constraint.

## Required user-side authorization
1. Render: connect the intended second account/workspace through the Render connector.
2. Google Drive: authorize Drive OAuth inside n8n. The ChatGPT Google Drive connector is unavailable in this environment, but the Drive REST API can be connected directly to n8n.
3. Google Cloud: enable Drive API and YouTube Data API, configure OAuth consent, authorize the channel.
4. Gemini: provide a free-tier API key without enabling billing.
5. Pinterest/Pexels/Pixabay: optional API credentials.
6. Keep GitHub repository public for free hosted render runners.

## Deployment order
1. Build workflow JSON and SQL schema.
2. Validate in cloud CI only.
3. Deploy n8n control plane on the connected Render account.
4. Create a separate Supabase project only after confirming $0 pricing.
5. Connect Drive OAuth and create folder structure.
6. Connect free AI and visual-source credentials.
7. Test one segment.
8. Render and QC a full pilot.
9. Upload privately/unlisted.
10. Tune quality, then enable daily schedule.
