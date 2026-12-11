-- Migration 005: a quote records where it sat and who produced it.
--
-- Every statement is conditional, so running this file a second time changes
-- nothing.
--
-- All four columns go in now because none of them can be filled in later. The
-- prompt that produced a quote is gone the moment the prompt is edited, and
-- the position is only recoverable by fetching every paper again, which is
-- the thing the position exists to make unnecessary.
--
-- All four accept null, although the step always writes them. ADD COLUMN with
-- NOT NULL and no default refuses to run on a table that already holds rows,
-- and a developer database holds rows from the walking skeleton. The guard is
-- therefore at the insert, which writes all four or none.

-- Where the sentence starts in the paper, counted in characters.
--
-- The string it counts into is the paper's sections joined into one spelling
-- by fynd.quotes.join_sections, which is the same string the word for word check
-- searches. One definition, so the check and the offset can never disagree.
-- That string is rebuilt from the cached copy by calling the same function, so
-- a position means the same thing months later, which is what the re-check of
-- NFR3 needs in order to tell a moved paper from a reworded sentence.
--
-- Empty only for a quote stored before this migration existed.
ALTER TABLE quotes ADD COLUMN IF NOT EXISTS char_start integer;

-- The copy of the paper the sentence was read out of, as the fetch step named
-- it. Two runs months apart can read two different versions of one paper, and
-- without this a failed re-check cannot say which version it disagrees with.
ALTER TABLE quotes ADD COLUMN IF NOT EXISTS source_copy text;

-- The name of the prompt that asked for this sentence, for example 'gap-v1'.
--
-- This is what makes one prompt comparable with the next. Without it a table
-- of quotes from several prompts cannot be split into before and after, so
-- "the new prompt is better" stays an opinion.
ALTER TABLE quotes ADD COLUMN IF NOT EXISTS prompt_version text;

-- The model that produced the sentence, for example 'claude-haiku-4-5'. The
-- cost of that call is in model_calls, and this is on the quote itself,
-- because the question asked here is which model found which sentence.
ALTER TABLE quotes ADD COLUMN IF NOT EXISTS model text;
