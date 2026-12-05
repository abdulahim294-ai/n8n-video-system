# Cartoon Studio database schema v1.0

**Live project:** SOMA (Supabase project ref `ottocylejsuhstamrnzc`)  
**Schema:** `cartoon_studio`  
**PostgreSQL:** 17.6  
**Migration record:** `cartoon_studio_isolated_schema_v1`  
**Applied:** 2026-12-05

## Isolation boundary

The existing SOMA project is shared, so this is **schema-level isolation**, not a separate Supabase-project security boundary. The migration creates objects only in `cartoon_studio`; it does not alter `public` or `n8n`.

- `anon`, `authenticated`, and `service_role` have no USAGE or CREATE privilege on `cartoon_studio`.
- Every application table has Row Level Security enabled.
- Each table has a policy scoped to the non-login group role `cartoon_studio_worker`.
- The group role is non-superuser, cannot log in, and is not a client/API role.
- Audit and provider-usage tables are append-only for the worker role.
- No Supabase Storage bucket is created; large media belongs in Drive or a separately approved object store.
- Do not expose `cartoon_studio` through the Supabase Data API.

A dedicated login role must be created and granted membership in `cartoon_studio_worker` before n8n workflows can connect. Do not use the database owner account as a workflow credential. Store the new login password only in Render's secret environment and the n8n encrypted credential store; never commit it.

## Tables

| Table | Responsibility |
|---|---|
| `projects` | Project configuration, Arabic-only v1.0, free-only cost policy |
| `workflow_runs` | Run lifecycle, stage pointer, checkpoints, idempotency |
| `agent_tasks` | Work items for the Director and specialist agents |
| `agent_task_dependencies` | Explicit task dependency graph |
| `agent_task_attempts` | Attempt ledger, capped at three attempts |
| `research_sources` | Source registry and verification metadata |
| `research_claims` | Atomic factual/interpretive claims and verification state |
| `research_claim_sources` | Evidence links between claims and sources |
| `episode_scripts` | Versioned Arabic scripts and approval state |
| `episode_segments` | Minute-level segments, continuity, visual/audio/subtitle plans |
| `character_analyses` | Motivation, psychology, arc, contradictions, evidence |
| `character_relationships` | Relationship dynamics and evidence references |
| `visual_assets` | Visual source, rights, provenance, and storage metadata |
| `audio_assets` | Voice/music/ambience/SFX metadata and rights |
| `qa_reports` | QA results by project/run/script/segment/asset/deliverable |
| `qa_findings` | Actionable QA findings and resolution state |
| `deliverables` | Versioned delivery packages and release approval |
| `deliverable_items` | Files inside each delivery package |
| `audit_events` | Append-only event history |
| `provider_usage` | Free quota usage and zero-cost enforcement |
| `idempotency_keys` | Request deduplication |
| `outbox_events` | Reliable notification/event delivery with bounded retries |

## Enforced invariants

1. Project `cost_policy` is `free_only`; paid budget must equal zero.
2. Provider usage is restricted to free billing mode and zero recorded cost.
3. Each task allows at most three attempts; attempt numbers are constrained to 1–3.
4. Child references include `project_id` in composite foreign keys where cross-project linkage could occur.
5. Project and workflow roots use restrictive deletion behavior; no cascade-delete of project history.
6. Visual/audio assets marked `unverified` cannot be marked publishable.
7. A deliverable cannot be `released` without approval and release timestamps.
8. Audit events and provider usage cannot be updated or deleted by the worker role.
9. Checkpoints and outbox events support safe recovery without repeating completed work.

## Operational rules

- Use `cartoon_studio_worker` membership for the future n8n application login; never grant the worker superuser, role-creation, or database-creation privileges.
- Keep n8n's own database schema configured as `n8n`; do not point n8n internals at `cartoon_studio`.
- Run migrations through Supabase migration tooling and verify with catalog queries and Supabase Issues/Advisors.
- Do not run the deprecated `supabase/migrations/001_cartoon_studio.sql`; it is quarantined because it targets `public`.
- A separate Supabase project would provide a stronger isolation/failure boundary, but must be cost-checked and explicitly approved before creation.

## Verification snapshot

The live catalog audit confirmed:
- 22 application tables.
- 22 RLS-enabled tables.
- 22 worker-scoped RLS policies.
- No `anon`, `authenticated`, or `service_role` schema usage/create grants.
- Zero legacy draft tables created in `public`.

The worker group is intentionally `NOLOGIN`. The schema exists and its permission model is installed, but n8n has not yet been given a dedicated login credential or an end-to-end workflow test.
