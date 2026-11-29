-- Fynd's first migration: the eleven tables the spec names, and nothing else.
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
-- deploy. Two tables rather than one list with a kind column, because a foreign
-- key can only ask whether a name sits in the table it points at, and two
-- tables are what refuse a research name in the problem slot.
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

-- The search words for one problem domain. Generated when the domain is added,
-- from the OpenAlex topic list, so finding them needs no domain expert. Every
-- query starts active and no person ever reads this list: a query that returns
-- papers but never produces a usable quote switches itself off, on the evidence
-- in the four counters below.
CREATE TABLE IF NOT EXISTS domain_queries (
  problem_domain text NOT NULL REFERENCES problem_domains (name),
  query          text NOT NULL,
  -- where the words came from, for example the OpenAlex topic list
  source         text NOT NULL,
  is_active      boolean NOT NULL DEFAULT true,
  first_seen_at  timestamptz NOT NULL DEFAULT now(),
  -- empty while the query is still active
  deactivated_at timestamptz,
  -- the evidence the off switch runs on, counted across every run
  runs_used      integer NOT NULL DEFAULT 0,
  papers_found   integer NOT NULL DEFAULT 0,
  quotes_kept    integer NOT NULL DEFAULT 0,
  proposals_made integer NOT NULL DEFAULT 0,
  -- the same words are stored once per domain, and two domains may share them
  PRIMARY KEY (problem_domain, query),
  -- the flag and the date always agree, so the evidence of when a query was
  -- switched off cannot be lost by an update that writes only the flag
  CONSTRAINT domain_queries_off_switch_agrees
    CHECK (is_active = (deactivated_at IS NULL))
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
  -- empty when no full text was ever read, for example a paywalled paper or one
  -- rejected on its year before any fetch
  full_text_source text,
  fetched_at       timestamptz NOT NULL DEFAULT now(),
  -- what happened to this paper, so a later run never repeats work already done.
  -- 'pending' means fetched but not judged yet. It is a value rather than an
  -- empty box because NULL NOT IN (...) is unknown in SQL, so a query for the
  -- papers still worth retrying would silently miss every unjudged row.
  outcome          text NOT NULL DEFAULT 'pending',
  -- set only for an outcome that can still change, which is unreadable and
  -- link_dead. Ninety days ahead, and pushed another ninety each time a retry
  -- fails. A retry is one free request, so there is no need to give up.
  retry_after      timestamptz,
  CONSTRAINT papers_source_id_unique UNIQUE (source_id),
  -- 'used' gave at least one kept quote. 'no_gap' was readable and gave none.
  -- 'too_old', 'title_mismatch' and 'no_gap' never change. 'unreadable' and
  -- 'link_dead' can, because a paper can become open access and a link can
  -- come back.
  CONSTRAINT papers_outcome_known CHECK (outcome IN (
    'pending', 'used', 'no_gap', 'unreadable', 'link_dead', 'too_old',
    'title_mismatch'
  ))
);

-- The gap sentences pulled out of one paper, kept word for word.
CREATE TABLE IF NOT EXISTS quotes (
  id               text PRIMARY KEY,
  paper_id         text NOT NULL REFERENCES papers (id),
  sentence         text NOT NULL,
  -- empty until the paid writing step. A summary restates this one sentence, so
  -- writing it at step 3 would pay for quotes the four free checks are about to
  -- drop. The publish path refuses a proposal whose cited quotes have none.
  plain_summary    text,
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
  -- the pairing lives on this row, so any combination of the two lists is
  -- allowed and neither list knows the other exists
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
    CHECK (NOT (reject_reason IS NOT NULL AND published_at IS NOT NULL)),
  -- the judge scores out of ten. 80 from a parsing slip is refused rather than
  -- sorted to the top of the review queue. The type stays numeric rather than
  -- integer, so a score of 7.5 is allowed, which is what lets the owner read
  -- only the proposals near the cut line.
  CONSTRAINT proposals_judge_score_range CHECK (judge_score BETWEEN 0 AND 10)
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
  -- empty for an approve, which needs no reason. An empty string would be
  -- impossible to tell apart from a reason somebody forgot to write.
  reason      text,
  decided_at  timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT decisions_action_known
    CHECK (action IN ('approve', 'edit', 'reject')),
  -- A rejection without a reason is the one thing this record must never hold.
  -- The IS NOT NULL half is not decoration: a check constraint passes when its
  -- result is unknown, and length(btrim(NULL)) is NULL, so an empty reason would
  -- otherwise slip straight through.
  CONSTRAINT decisions_reject_has_reason
    CHECK (
      action <> 'reject'
      OR (reason IS NOT NULL AND length(btrim(reason)) > 0)
    )
);

-- Every paid call, so the ten pound monthly cap is checked against rows rather
-- than against a guess.
CREATE TABLE IF NOT EXISTS model_calls (
  id               text PRIMARY KEY,
  discovery_run_id text NOT NULL REFERENCES discovery_runs (id),
  -- the cap is a monthly sum, and a run that crosses midnight on the 31st would
  -- put its calls in the wrong month if the time came from the run instead
  called_at        timestamptz NOT NULL DEFAULT now(),
  step             text NOT NULL,
  model            text NOT NULL,
  tokens_in        integer NOT NULL,
  tokens_out       integer NOT NULL,
  cost_gbp         numeric NOT NULL,
  duration_ms      integer NOT NULL
);
