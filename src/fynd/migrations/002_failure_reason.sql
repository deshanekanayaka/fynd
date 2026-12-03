-- Migration 002: a crashed run records why it crashed.
--
-- Every statement is conditional, so running this file a second time changes
-- nothing and the file needs no bookkeeping table of its own.

-- The text of the error that stopped the run. A run that crashes already keeps
-- its row and its step counts, and this is the third thing a person needs in
-- order to fix the cause without reading the log.
ALTER TABLE discovery_runs ADD COLUMN IF NOT EXISTS failure_reason text;

-- The reason and the status can never disagree, which is the rule
-- domain_queries_off_switch_agrees already follows in 001. ADD CONSTRAINT has
-- no IF NOT EXISTS, so the catalog is asked first.
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_constraint WHERE conname = 'discovery_runs_reason_means_failed'
  ) THEN
    ALTER TABLE discovery_runs ADD CONSTRAINT discovery_runs_reason_means_failed
      CHECK (failure_reason IS NULL OR status = 'failed');
  END IF;
END $$;
