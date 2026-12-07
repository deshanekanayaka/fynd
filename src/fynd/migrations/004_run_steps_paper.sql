-- Migration 004: a step says which paper it was about.
--
-- Every statement is conditional, so running this file a second time changes
-- nothing.

-- Six of the nine steps act on one paper. Without the paper, a row that says
-- "unreadable" names no paper, so the replay of issue 27 cannot show which
-- paper failed, and the fetch rate cannot count the ones a route dropped.
-- Empty for a step that acts on no single paper, such as the search.
--
-- No foreign key, on purpose, and this is the one place in the schema that
-- holds an id without one. The record of a run rides on the bookkeeping
-- connection so that it survives the rollback of the work. The paper rows
-- live in the work transaction, which the bookkeeping connection cannot see
-- and which a failed run throws away. A foreign key here would refuse every
-- row, and would also tie the record of a run to work that is allowed to
-- disappear.
ALTER TABLE run_steps ADD COLUMN IF NOT EXISTS paper_id text;
