-- Fynd's first migration: the nine tables the spec names, and nothing else.
--
-- Every statement is conditional, so running this file a second time changes
-- nothing. The ceiling of that choice: IF NOT EXISTS only ever creates, so it
-- can never change a table that already exists. Migration 002 therefore needs a
-- schema_migrations table that records which files already ran.
--
-- Ids are text so the number of stored rows stays private.
-- Money is numeric because binary floating point loses pennies.
-- Dates are timestamptz so a stored moment never depends on a laptop's clock.

-- The two domain lists. A table rather than a Postgres enum, because the list
-- must grow while the site runs, and a new value is then one insert with no
-- deploy. Two tables rather than one with a kind column: a foreign key can only
-- ask whether a name sits in the table it points at, so pointing each proposal
-- column at its own list is what stops a research name landing in the problem
-- slot. The pairing of a problem with a research domain lives on the proposal
-- row, so any combination is allowed without either list knowing the other.
CREATE TABLE IF NOT EXISTS problem_domains (
  -- the name is the key, so a proposal stores the readable word and not an id
  name          text PRIMARY KEY,
  -- hides a value from the filter buttons without deleting the rows that used it
  is_active     boolean NOT NULL DEFAULT true,
  first_seen_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS research_domains (
  name          text PRIMARY KEY,
  is_active     boolean NOT NULL DEFAULT true,
  first_seen_at timestamptz NOT NULL DEFAULT now()
);

-- One row per run. Written at the start, so a crashed run leaves a record of
-- itself even though it leaves no proposal.
CREATE TABLE IF NOT EXISTS discovery_runs (
  id             text PRIMARY KEY,
  problem_domain text NOT NULL REFERENCES problem_domains (name),
  started_at     timestamptz NOT NULL DEFAULT now(),
  -- empty while the run is still going
  finished_at    timestamptz,
  -- unlike a proposal's pile, this cannot be worked out from the dates: a run
  -- that stopped and a run that crashed both have a finish time
  status         text NOT NULL,
  -- how many papers, quotes and proposals each of the nine steps handled
  step_counts    jsonb NOT NULL DEFAULT '{}'::jsonb,
  CONSTRAINT discovery_runs_status_known
    CHECK (status IN ('running', 'finished', 'failed'))
);

CREATE TABLE IF NOT EXISTS papers (
  id               text PRIMARY KEY,
  -- the id the academic search service gave it, unique so one paper cannot
  -- enter the catalog twice across runs months apart
  source_id        text NOT NULL,
  title            text NOT NULL,
  authors          text[] NOT NULL,
  year             integer NOT NULL,
  url              text NOT NULL,
  full_text_source text NOT NULL,
  fetched_at       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT papers_source_id_unique UNIQUE (source_id)
);

-- The gap sentences pulled out of one paper, kept word for word.
CREATE TABLE IF NOT EXISTS quotes (
  id               text PRIMARY KEY,
  paper_id         text NOT NULL REFERENCES papers (id),
  sentence         text NOT NULL,
  plain_summary    text NOT NULL,
  -- the heading the sentence sits under, for example "Conclusion". Empty when
  -- the format carries no headings, such as a plain text dump of a PDF. The
  -- pointer that always works is the sentence itself, because check 2 only
  -- passes a quote it found word for word in the full text.
  paper_section    text,
  discovery_run_id text NOT NULL REFERENCES discovery_runs (id)
);

CREATE TABLE IF NOT EXISTS proposals (
  id                text PRIMARY KEY,
  title             text NOT NULL,
  problem           text NOT NULL,
  how_it_differs    text NOT NULL,
  getting_started   text NOT NULL,
  problem_domain    text NOT NULL REFERENCES problem_domains (name),
  research_domain   text NOT NULL REFERENCES research_domains (name),
  -- required: a row is inserted only once the judge has scored it, so a
  -- half-finished proposal cannot reach this table at all
  judge_score       numeric NOT NULL,
  -- empty unless the proposal was rejected
  reject_reason     text,
  -- empty until it goes live on the site
  published_at      timestamptz,
  -- empty until the first link re-check, which is not in version 1
  last_verified_at  timestamptz,
  discovery_run_id  text NOT NULL REFERENCES discovery_runs (id),
  -- the pile this proposal is in. The database works it out, so the review
  -- screen reads status = 'queued' without having to know the rule, and the
  -- label can never disagree with the dates it came from.
  status            text NOT NULL GENERATED ALWAYS AS (
    CASE WHEN reject_reason IS NOT NULL THEN 'rejected'
         WHEN published_at  IS NOT NULL THEN 'published'
         ELSE 'queued' END
  ) STORED,
  -- a proposal cannot be rejected and published at the same time
  CONSTRAINT proposals_one_pile
    CHECK (NOT (reject_reason IS NOT NULL AND published_at IS NOT NULL))
);

-- Which quotes a proposal cites. Both columns are the key together, because one
-- proposal cites many quotes and a merged gap comes from several papers.
CREATE TABLE IF NOT EXISTS proposal_quotes (
  proposal_id text NOT NULL REFERENCES proposals (id),
  quote_id    text NOT NULL REFERENCES quotes (id),
  PRIMARY KEY (proposal_id, quote_id)
);

CREATE TABLE IF NOT EXISTS existing_solutions (
  id          text PRIMARY KEY,
  proposal_id text NOT NULL REFERENCES proposals (id),
  name        text NOT NULL,
  url         text NOT NULL,
  -- where it was found, for example a repository or an app store
  kind        text NOT NULL
);

-- Your approvals, edits and rejections. One row per click, never updated, so
-- the table stays a record of what you decided and when.
CREATE TABLE IF NOT EXISTS decisions (
  id          text PRIMARY KEY,
  proposal_id text NOT NULL REFERENCES proposals (id),
  action      text NOT NULL,
  reason      text NOT NULL,
  decided_at  timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT decisions_action_known
    CHECK (action IN ('approve', 'edit', 'reject'))
);

-- Every paid call, so the ten pound monthly cap is checked against rows rather
-- than against a guess.
CREATE TABLE IF NOT EXISTS model_calls (
  id               text PRIMARY KEY,
  discovery_run_id text NOT NULL REFERENCES discovery_runs (id),
  step             text NOT NULL,
  model            text NOT NULL,
  tokens_in        integer NOT NULL,
  tokens_out       integer NOT NULL,
  cost_gbp         numeric NOT NULL,
  duration_ms      integer NOT NULL
);
