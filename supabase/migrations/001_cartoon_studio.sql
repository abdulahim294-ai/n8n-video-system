-- Cartoon Studio Cloud initial schema
-- Apply only to a dedicated new Supabase project after confirming $0 plan.
-- Keep service-role credentials exclusively in n8n's encrypted credential store.

create extension if not exists pgcrypto;

create or replace function public.set_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

create table if not exists public.topics (
  id uuid primary key default gen_random_uuid(),
  title text not null,
  category text not null,
  premise text,
  score numeric(5,2),
  status text not null default 'candidate'
    check (status in ('candidate','researched','selected','rejected','producing','published','archived')),
  duplicate_key text,
  trend_signals jsonb not null default '{}'::jsonb,
  rejection_reason text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index if not exists topics_duplicate_key_uq
  on public.topics(duplicate_key) where duplicate_key is not null;

create table if not exists public.episodes (
  id uuid primary key default gen_random_uuid(),
  topic_id uuid references public.topics(id) on delete restrict,
  title text,
  target_duration_seconds integer,
  actual_duration_seconds integer,
  language text not null default 'ar',
  status text not null default 'planning'
    check (status in ('planning','research','writing','segmenting','rendering','qc','ready','uploaded_private','published','failed','paused')),
  drive_folder_id text,
  final_drive_file_id text,
  youtube_video_id text,
  scheduled_publish_at timestamptz,
  published_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.research_sources (
  id uuid primary key default gen_random_uuid(),
  episode_id uuid not null references public.episodes(id) on delete cascade,
  source_url text not null,
  source_title text,
  publisher text,
  source_type text,
  retrieved_at timestamptz not null default now(),
  reliability_score numeric(4,2),
  notes text,
  verified boolean not null default false
);

create table if not exists public.scripts (
  id uuid primary key default gen_random_uuid(),
  episode_id uuid not null references public.episodes(id) on delete cascade,
  version integer not null default 1,
  script_text text not null,
  word_count integer,
  estimated_duration_seconds integer,
  editor_notes text,
  approved boolean not null default false,
  created_at timestamptz not null default now(),
  unique (episode_id, version)
);

create table if not exists public.scenes (
  id uuid primary key default gen_random_uuid(),
  episode_id uuid not null references public.episodes(id) on delete cascade,
  sequence_no integer not null,
  title text,
  narration_text text not null,
  target_duration_seconds integer not null default 60,
  continuity_instructions text,
  visual_plan jsonb not null default '[]'::jsonb,
  audio_plan jsonb not null default '{}'::jsonb,
  subtitle_drive_file_id text,
  render_drive_file_id text,
  status text not null default 'queued'
    check (status in ('queued','researching_assets','voice_ready','rendering','qc','approved','failed','paused')),
  retry_count integer not null default 0,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (episode_id, sequence_no)
);

create table if not exists public.assets (
  id uuid primary key default gen_random_uuid(),
  scene_id uuid references public.scenes(id) on delete set null,
  episode_id uuid not null references public.episodes(id) on delete cascade,
  provider text not null,
  source_url text not null,
  creator_name text,
  license_name text,
  license_url text,
  permission_status text not null default 'unverified'
    check (permission_status in ('unverified','verified','permission_required','blocked','public_domain','licensed')),
  drive_file_id text,
  media_type text,
  attribution_text text,
  retrieved_at timestamptz not null default now(),
  metadata jsonb not null default '{}'::jsonb
);

create table if not exists public.render_jobs (
  id uuid primary key default gen_random_uuid(),
  episode_id uuid not null references public.episodes(id) on delete cascade,
  scene_id uuid references public.scenes(id) on delete cascade,
  job_type text not null check (job_type in ('segment','assembly','thumbnail','qc')),
  provider text not null,
  external_job_id text,
  status text not null default 'queued'
    check (status in ('queued','running','succeeded','failed','cancelled')),
  idempotency_key text not null unique,
  attempt integer not null default 0,
  error_message text,
  output_drive_file_id text,
  started_at timestamptz,
  finished_at timestamptz,
  created_at timestamptz not null default now()
);

create table if not exists public.thumbnail_variants (
  id uuid primary key default gen_random_uuid(),
  episode_id uuid not null references public.episodes(id) on delete cascade,
  variant_no integer not null check (variant_no between 1 and 4),
  drive_file_id text,
  concept text,
  score numeric(5,2),
  status text not null default 'draft'
    check (status in ('draft','selected','active','testing','winner','retired')),
  activated_at timestamptz,
  retired_at timestamptz,
  performance_snapshot jsonb not null default '{}'::jsonb,
  unique (episode_id, variant_no)
);

create table if not exists public.publishing (
  id uuid primary key default gen_random_uuid(),
  episode_id uuid not null references public.episodes(id) on delete cascade,
  youtube_video_id text,
  privacy_status text not null default 'private'
    check (privacy_status in ('private','unlisted','public')),
  title text,
  description text,
  tags text[] not null default '{}',
  thumbnail_variant_id uuid references public.thumbnail_variants(id),
  upload_status text not null default 'pending',
  uploaded_at timestamptz,
  published_at timestamptz,
  last_error text
);

create table if not exists public.analytics_snapshots (
  id uuid primary key default gen_random_uuid(),
  episode_id uuid not null references public.episodes(id) on delete cascade,
  captured_at timestamptz not null default now(),
  impressions bigint,
  impressions_ctr numeric(7,4),
  views bigint,
  watch_time_minutes numeric(12,2),
  average_view_duration_seconds integer,
  average_percentage_viewed numeric(7,3),
  subscribers_gained integer,
  metrics jsonb not null default '{}'::jsonb
);

create table if not exists public.provider_quotas (
  provider text primary key,
  quota_state text not null default 'available'
    check (quota_state in ('available','cooldown','exhausted','disabled')),
  remaining_estimate bigint,
  reset_at timestamptz,
  last_error text,
  updated_at timestamptz not null default now()
);

create index if not exists episodes_status_idx on public.episodes(status);
create index if not exists scenes_episode_status_idx on public.scenes(episode_id, status);
create index if not exists assets_episode_permission_idx on public.assets(episode_id, permission_status);
create index if not exists analytics_episode_time_idx on public.analytics_snapshots(episode_id, captured_at desc);

do $$
declare
  t text;
begin
  foreach t in array array[
    'topics','episodes','research_sources','scripts','scenes','assets',
    'render_jobs','thumbnail_variants','publishing','analytics_snapshots','provider_quotas'
  ] loop
    execute format('alter table public.%I enable row level security', t);
  end loop;
end $$;

drop trigger if exists topics_updated_at on public.topics;
create trigger topics_updated_at before update on public.topics
for each row execute function public.set_updated_at();

drop trigger if exists episodes_updated_at on public.episodes;
create trigger episodes_updated_at before update on public.episodes
for each row execute function public.set_updated_at();

drop trigger if exists scenes_updated_at on public.scenes;
create trigger scenes_updated_at before update on public.scenes
for each row execute function public.set_updated_at();

drop trigger if exists provider_quotas_updated_at on public.provider_quotas;
create trigger provider_quotas_updated_at before update on public.provider_quotas
for each row execute function public.set_updated_at();

-- No anon/authenticated policies are created intentionally.
-- The n8n backend must use a protected server-side service-role credential.
