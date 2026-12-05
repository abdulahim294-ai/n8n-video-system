# Claude review request — Cartoon Studio final workflow v1.0

You are acting as a principal automation architect and security reviewer. Review this branch as if it were going to production, but do not assume anything is deployed or working unless the code proves it.

Repository: https://github.com/abdulahim294-ai/n8n-video-system
Branch: feature/cartoon-studio-final-v1

## Product requirements
- Arabic-only v1.0, analysis of animated cartoons (not anime).
- Serious, intelligent narration with restrained light humor.
- One central n8n Studio Director and eight sequential logical agents: Research, Creative Strategy, Scriptwriting, Character Analysis, Visual Direction, Voice Preparation, Quality Assurance, Production Packaging.
- Fixed Egyptian Arabic TTS voice: VoiceTut speaker Hassan, no voice switching or cloning.
- Durable state in isolated Supabase schema cartoon_studio (22 tables), Google Drive for human-readable files and deliverables; n8n only orchestrates; separate worker handles API/model logic.
- Free-only operation. No paid fallback, billing, trials, overage or automatic upgrades.
- Maximum three attempts per task, idempotency, checkpoints, strict stage ordering, failure-safe recovery.
- Rights-unverified visual/audio assets cannot be publishable.
- Output is a reviewable production package and CapCut edit sheet. No automatic public YouTube publishing; human approval is mandatory.
- Do not alter public/n8n schemas or SOMA financial tables. Do not use database owner/postgres/service_role as app credentials.
- Do not add FFmpeg/Chromium or model inference to the 512 MB Render n8n service.

## Files to inspect
- worker/app.py
- worker/tests/test_contracts.py
- worker/requirements.txt
- worker/Dockerfile
- workflows/cartoon_studio_director_v1.json
- workflows/voice/voicetut_hassan_segment_tts.json
- docs/CARTOON_STUDIO_FINAL_V1.md

## Required review
1. Verify every SQL statement against the actual schema columns, constraints, indexes, RLS and role model documented in docs/DATABASE_SCHEMA_V1.md and the live migration facts. Pay special attention to allowed trigger_type/status values, RLS membership, foreign keys, idempotency uniqueness and audit event inserts.
2. Find bugs in transaction boundaries, retries, attempt numbering, duplicate run creation, timeouts, cancellation, partial failure recovery, race conditions and cached task replay.
3. Review auth, constant-time token comparison, secrets, input limits, SSRF, model response parsing, prompt injection from research sources, JSON schema enforcement, URL validation, PII/log exposure, error handling and rate limiting.
4. Check that the OpenAI-compatible model gateway truly fails closed unless free quota is explicitly confirmed and cannot silently fall back to paid models. Identify how to make this guarantee stronger.
5. Verify n8n JSON import compatibility with n8n 3.4.4: node types/versions, webhook authentication, Header Auth credential mapping, HTTP Request raw JSON body expressions, variable access, response node behavior, execution timeout and node connections.
6. Verify the VoiceTut Gradio queue API request/poll/download behavior, 950/900-character limits, speaker lock, fixed settings, transient URL lifecycle, and audio storage design.
7. Identify missing pieces to achieve a complete usable deliverable: Drive upload, durable media storage, SRT correctness, CapCut edit sheet, rights register, thumbnail/publishing metadata, human review and safe resume.
8. Add or propose reproducible tests for valid intake, invalid intake, duplicate idempotency key, conflicting idempotency key, out-of-order stage call, cached successful stage, transient retry, three-attempt exhaustion, QA block, and cancellation.
9. Do not weaken free-only, human approval, rights or data-isolation constraints.

## Output format
- First: severity-ranked findings with exact file/line references.
- Second: concrete fixes with code diffs.
- Third: test plan and actual test results (never claim tests ran if they did not).
- Fourth: remaining deployment prerequisites.
- Fifth: a final verdict: BLOCK / CONDITIONAL PASS / PASS.
- If you modify files, work on a new branch and open a PR. Do not merge or deploy.
