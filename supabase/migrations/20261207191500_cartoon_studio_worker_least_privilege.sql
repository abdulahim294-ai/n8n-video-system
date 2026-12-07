-- Least-privilege access for the Cartoon Studio worker.
-- Scope is restricted to the isolated cartoon_studio schema only.
-- The worker role remains NOLOGIN; a separate login member is provisioned later.

ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA cartoon_studio
  REVOKE ALL ON TABLES FROM cartoon_studio_worker;

ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA cartoon_studio
  REVOKE ALL ON SEQUENCES FROM cartoon_studio_worker;

REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA cartoon_studio
  FROM cartoon_studio_worker;

REVOKE ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA cartoon_studio
  FROM cartoon_studio_worker;

GRANT USAGE ON SCHEMA cartoon_studio TO cartoon_studio_worker;

-- Read project configuration only.
GRANT SELECT ON TABLE cartoon_studio.projects TO cartoon_studio_worker;

-- Durable orchestration state and idempotency.
GRANT SELECT, INSERT, UPDATE ON TABLE
  cartoon_studio.workflow_runs,
  cartoon_studio.agent_tasks,
  cartoon_studio.agent_task_attempts,
  cartoon_studio.idempotency_keys
TO cartoon_studio_worker;

-- Script persistence and subsequent script lookup for character analysis.
GRANT SELECT, INSERT ON TABLE cartoon_studio.episode_scripts
  TO cartoon_studio_worker;

-- Append-only outputs written by the current worker implementation.
GRANT INSERT ON TABLE
  cartoon_studio.episode_segments,
  cartoon_studio.character_analyses
TO cartoon_studio_worker;
