-- Migration 006: a paper that gave a checked sentence says so before any
-- proposal cites it.
--
-- Every statement is conditional, so running this file a second time changes
-- nothing.
--
-- 'used' was carrying two different facts, and the four free checks of issue 8
-- are what made them come apart. One fact is that this paper gave at least one
-- sentence that passed all four checks. The other is that a proposal on the
-- site cites it. A run stops at four proposals or at the month's cap, so a
-- paper can hold the first fact for weeks before the second one is true.
--
-- Stamping 'used' at the check step would have settled the paper, and a
-- settled paper is skipped by every later run, so the sentences it had already
-- paid for would never be read again. 'quoted' is the first fact on its own.
-- It is not a settled outcome, so the next run picks the paper up, finds the
-- stored sentences, and writes the proposal without paying to read the paper
-- again.
--
-- 'quoted' can still change, and it changes in one direction. The route step
-- replaces it with 'used' the moment a proposal cites one of those sentences.
-- It carries no retry_after, because nothing is waiting on the world: the work
-- left is Fynd's own.
--
-- The eighth value needs the check constraint widened, and a check constraint
-- has no IF NOT EXISTS. So the catalog is asked for the constraint's own text
-- first, and the file does nothing on a database that already allows 'quoted'.
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_constraint
    WHERE conname = 'papers_outcome_known'
      AND pg_get_constraintdef(oid) LIKE '%quoted%'
  ) THEN
    ALTER TABLE papers DROP CONSTRAINT IF EXISTS papers_outcome_known;
    ALTER TABLE papers ADD CONSTRAINT papers_outcome_known CHECK (outcome IN (
      'pending', 'quoted', 'used', 'no_gap', 'unreadable', 'link_dead',
      'too_old', 'title_mismatch'
    ));
  END IF;
END $$;
