# Cartoon Studio Cloud — Approved Architecture v1.0

Last reviewed: 2026-12-05

## Product boundary

Cartoon Studio creates Arabic-language analysis videos about animated cartoons (not anime) with a serious, intelligent narration style, thoughtful character analysis, and restrained humor. It is a production assistant, not an autonomous public publisher.

The output of v1.0 is a reviewable production package: research dossier, evidence map, script, minute-level segments, visual storyboard, narration preparation, CapCut edit sheet, QA report, thumbnail concepts, and publishing metadata. YouTube publication remains a separate approval-gated action.

## Architecture

- **Studio Director:** the central n8n orchestrator. Owns the state machine, stage sequencing, bounded retries, checkpoints, budget guardrails, and final package assembly.
- **n8n on Render:** control plane only. It must not perform FFmpeg/Chromium rendering or store durable media.
- **Supabase Postgres:** durable state in the isolated `cartoon_studio` schema. The live deployment uses schema-level isolation inside the existing SOMA project; it does not modify `public` or `n8n`.
- **Google Drive:** human-readable documents, approved media references, audio, and final deliverable archive.
- **GitHub:** versioned code, workflow exports, SQL, tests, and ephemeral cloud render jobs.
- **Cloud render worker:** a separate, short-lived job that downloads approved inputs, runs FFmpeg, validates outputs, and uploads results to Drive or another explicitly approved store.

Google Sheets is an administrative registry/dashboard only. It is not the operational database and is not required in the runtime path.

## Agent topology

The Director coordinates eight sequential specialist agents. These are logical sub-workflows, not separate paid services.

1. **Research Agent** — gathers reliable sources, records claims, checks evidence, and flags uncertain facts.
2. **Creative Strategy Agent** — defines the editorial thesis, hook, audience promise, narrative arc, and differentiating angle.
3. **Scriptwriter Agent** — writes natural Arabic narration with clear structure, pacing, payoff, and CTA.
4. **Character Analysis Agent** — analyzes motivations, psychology, contradictions, development, relationships, and supporting evidence.
5. **Visual Director Agent** — plans visual beats, scene references, transitions, graphics, and rights-aware source alternatives.
6. **Voice Preparation Agent** — prepares narration chunks, pronunciation notes, pacing, subtitle text, and audio requirements.
7. **Quality Assurance Agent** — checks factual support, Arabic quality, continuity, duration, repetition, rights, and deliverable completeness.
8. **Production Agent** — creates the CapCut edit sheet, file manifest, thumbnail brief, and complete handoff package.

The Director may call a specialist again only for a targeted revision. Do not turn every deterministic operation into an LLM call.

## State machine and reliability

- Workflow run states: `queued`, `running`, `waiting_retry`, `paused`, `succeeded`, `failed`, `cancelled`.
- Task states: `pending`, `ready`, `running`, `waiting_retry`, `succeeded`, `failed`, `blocked`, `skipped`, `cancelled`.
- Maximum attempts per task: three total, including the first attempt.
- Save a checkpoint after every successful stage.
- Use idempotency keys for run creation, task creation, file delivery, and notifications.
- Resume from the last verified checkpoint; never rerun successful stages unless their input version changed.
- Use exponential backoff for transient errors and explicit cooldown on HTTP 429.
- If quota is exhausted, stop and preserve state. No paid fallback.
- Non-recoverable failures move to a visible failed/blocked state and preserve diagnostic context without secrets.

## Agent data contract

Every specialist receives a versioned JSON envelope containing:
- `contract_version`
- `project_id`
- `workflow_run_id`
- `task_id`
- `stage_key`
- `language_code` (must be `ar`)
- `input`
- `constraints`
- `previous_checkpoint`

Every specialist returns:
- `contract_version`
- `status` (`succeeded`, `needs_revision`, or `blocked`)
- `output`
- `evidence_refs`
- `warnings`
- `quality_checks`
- `next_checkpoint`

Reject malformed output before saving it. Store large text/files outside the workflow execution payload where practical; persist references and hashes instead.

## Production sequence

1. Intake: validate topic, format, language, target duration, and user constraints.
2. Research: source registry, atomic claims, evidence links, uncertainty labels.
3. Strategy: thesis, hook, audience promise, outline, emotional arc.
4. Script: versioned Arabic draft and duration estimate.
5. Character analysis: motivations, contradictions, arc, relationships, evidence.
6. Segmenting and visual planning: approximately one-minute units, continuity in/out, purposeful visual beats, audio cues, subtitles, and asset references.
7. Voice preparation: user voice recording or an explicitly approved free TTS option; test a short sample before full narration.
8. QA: factual, editorial, linguistic, rights, audio, timing, and package checks.
9. Production packaging: numbered folders/files, manifest, edit sheet, thumbnail brief, metadata, and review status.

Do not force a fixed duration. Never pad weak material to reach a target length.

## Rights and source policy

- Pinterest is discovery/reference only unless the exact asset's license or permission allows the intended use.
- Store the source URL, creator, license, retrieval date, attribution, and rights decision for every asset.
- `unverified` or `blocked` assets are not publishable.
- Prefer user-created visuals, original diagrams, public-domain works, and assets with clear licenses.
- Commentary/criticism does not guarantee fair use or immunity from Content ID. The Rights Auditor must flag risk; it cannot make a legal guarantee.

## Cost policy

v1.0 is strictly `free_only`. No paid APIs, trials, subscriptions, billing activation, overage, or automatic upgrades. The database rejects nonzero paid budget and paid usage entries. If a provider does not clearly offer a free quota without billing exposure, exclude it until separately approved.

## Storage policy

- Supabase stores state, metadata, checkpoints, and file references.
- Google Drive stores project documents and delivery files.
- Do not store final MP4s in the Render filesystem or assume the free Supabase Storage allowance is suitable for video.
- Temporary render files are ephemeral and removed after a verified upload.

## Render and task-runner limitation

The current Render service is on the free plan and is suitable only as a best-effort prototype control plane. Its logs show JavaScript task-runner broker connection errors. n8n documents internal runner mode as deprecated and recommends external mode for production; the external runner image must match the n8n version. Do not certify Code-node execution until a matching external runner is deployed and tested. Keep the initial workflows free of Code nodes where possible.

## Publishing and human approval

- Generate metadata and thumbnail concepts automatically.
- Uploads, if later implemented, default to private/unlisted.
- Public release requires an explicit separate approval.
- Do not claim that views, monetization, or a publishing schedule are guaranteed.

## Current implementation state

See [README](../README.md), [Database Schema v1](DATABASE_SCHEMA_V1.md), and the deployment runbook. The schema is installed and verified; Render is live but task-runner reliability, the dedicated worker login credential, n8n workflow import, cloud render job, Drive OAuth, and a full end-to-end pilot remain open gates.
