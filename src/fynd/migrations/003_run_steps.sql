-- Migration 003: a run writes down its own story, step by step.
--
-- Every statement is conditional, so running this file a second time changes
-- nothing and the file needs no bookkeeping table of its own.

-- One row per step as it ends. discovery_runs says how a run ended and
-- step_counts says how much each step did, and neither says what happened in
-- what order. Issue 27 replays a recorded run from these rows, so a step built
-- without the write leaves nothing to replay.
CREATE TABLE IF NOT EXISTS run_steps (
  id               text PRIMARY KEY,
  discovery_run_id text NOT NULL REFERENCES discovery_runs (id),
  -- the name of the step, for example "search" or "judge"
  step             text NOT NULL,
  -- the search phrase the step ran, empty for a step that runs no phrase
  query            text,
  -- what happened in one word, for example "searched", "unreadable", "scored"
  outcome          text NOT NULL,
  started_at       timestamptz NOT NULL,
  ended_at         timestamptz NOT NULL,
  -- the numbers the replay shows, for example how many papers came back
  detail           jsonb NOT NULL DEFAULT '{}'::jsonb,
  -- a step cannot end before it started, which is the one thing a replay
  -- reading these rows in time order must be able to trust
  CONSTRAINT run_steps_ends_after_it_starts CHECK (ended_at >= started_at)
);
