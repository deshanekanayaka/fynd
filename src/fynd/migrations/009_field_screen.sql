-- Migration 009: the field screen, which is issue 66.
--
-- Every statement is conditional, so running this file a second time changes
-- nothing.
--
-- Three changes. A run searches a field, and until now nothing ever asked
-- whether the paper it found is about that field: eight of the eighteen ideas
-- graded on 26 December sat in a field their paper never mentions. A model now
-- reads the title and the abstract and answers before any money is spent, so
-- the abstract has to be kept, the field needs a sentence saying what it means,
-- and the answer has to be stored where a later run can find it.
--
-- The paper's own outcome column is not touched, and that is the decision of
-- 27 December rather than an omission. Off-topic is per field: a paper that is
-- not about energy may be about healthcare, and papers.outcome is one value per
-- paper, so storing it there would shut the paper for every other field too.

-- The abstract arXiv already sends, in the Atom summary tag, which fynd.arxiv
-- read and threw away until today. It is what the screen below reads, beside
-- the title.
--
-- Empty for every paper stored before this migration ran, and empty for a
-- source that sends none. The screen still asks about such a paper, with the
-- title alone, and says in its reason that there was no abstract to read.
ALTER TABLE papers ADD COLUMN IF NOT EXISTS abstract text;

-- What a field means, in one sentence, with the version of that sentence
-- beside it. The field's name is Fynd's word and not the authors', so "energy"
-- on its own is not a question a model can answer: it has to be told that the
-- word means the energy sector of the real world and not the energy of a
-- signal.
--
-- A version and not an edit in place, because every stored answer below was
-- given against one wording. Rewording the sentence makes those answers stale,
-- and a run that reused them would be reusing an answer to a different
-- question. The newest version is the one a run asks with.
CREATE TABLE IF NOT EXISTS field_meanings (
  problem_domain text NOT NULL REFERENCES problem_domains (name),
  -- counted from 1 by whoever writes the new wording, which is `fynd seed`
  version        integer NOT NULL,
  meaning        text NOT NULL,
  written_at     timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (problem_domain, version)
);

-- One answer to one question: is this paper about this field, as this version
-- of the field's sentence describes it.
--
-- Three keys, and all three are needed. The paper, because the question is
-- about a paper. The field, because a no for energy says nothing about
-- healthcare, and the same paper is screened again when another field finds
-- it. The version of the meaning, because rewording the sentence makes every
-- earlier answer an answer to a different question.
--
-- reason is NOT NULL because an answer nobody can read is not evidence. The
-- model is asked for the reason in the same call, and the pipeline stores both
-- or neither.
--
-- The model and the prompt version ride along for the same reason they ride on
-- a quote: a changed prompt and a changed model are the two things that make
-- two answers not comparable, and the exam of issue 66 scores a prompt against
-- the owner's own labels.
CREATE TABLE IF NOT EXISTS paper_field_relevance (
  paper_id        text NOT NULL REFERENCES papers (id),
  problem_domain  text NOT NULL REFERENCES problem_domains (name),
  meaning_version integer NOT NULL,
  is_about        boolean NOT NULL,
  reason          text NOT NULL,
  model           text NOT NULL,
  prompt_version  text NOT NULL,
  answered_at     timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (paper_id, problem_domain, meaning_version),
  -- The sentence the answer was given against is a row, so an answer can never
  -- point at a wording the database does not hold.
  FOREIGN KEY (problem_domain, meaning_version)
    REFERENCES field_meanings (problem_domain, version)
);
