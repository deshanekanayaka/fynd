"use client";

/**
 * The question under an idea: does this look right, and if not, what is wrong.
 *
 * One rule governs this file: the report says what is wrong with the idea and
 * nothing about the reader. There is no name box and no email box, and nothing
 * is kept in the browser, so a reader who answers leaves no trace of
 * themselves. (26 December, issue 58)
 *
 * The reader reads plain sentences and Fynd stores its own words. Each line
 * below carries both: `says` is what a person sees, `code` is what the report
 * is tagged with, so counting reports needs no reading.
 *
 * The report goes straight from the browser to Sentry as a tagged message,
 * because the pages are files and no server of ours is awake to take a form.
 * A message and not a feedback item, because `captureFeedback` put nothing on
 * the wire at all: measured on 26 December, five reports returned a thank you
 * and reached nobody.
 */
import * as Sentry from "@sentry/nextjs";
import { useEffect, useRef, useState } from "react";

// Every fault a reader can report, in their words and ours. The first two are
// the ones that sent us looking: an idea about data formats was published in
// agriculture, and the research area beside it is read off the paper's arXiv
// code, which can be right about the paper and wrong for the idea. The last
// two are about the writing rather than the facts, because an idea a student
// cannot follow is as useless as one that is wrong, and nothing else on the
// site asks whether the writing landed.
//
// A dead link is not here. The link check of issue 8 runs on every paper
// before it is published, so a reader is not the instrument for that.
const FAULTS = [
  { code: "wrong-problem-domain", says: "The subject area is wrong" },
  { code: "wrong-research-domain", says: "The research area is wrong" },
  { code: "not-in-paper", says: "It does not match the paper" },
  { code: "quote-wrong", says: "The quoted sentence looks wrong" },
  { code: "problem-unclear", says: "The problem is not explained clearly" },
  { code: "solution-unclear", says: "The plan is vague or hard to follow" },
] as const;

// Long enough for a paragraph, short enough that nobody pastes a book into a
// report nobody asked to receive.
const MOST_NOTE_CHARACTERS = 1000;

type Step = "asking" | "faults" | "thanked" | "failed";

/** Throw a handful of paper squares, once, and let them fall.
 *
 * Args:
 *   canvas: Where they fall, which is a box inside the card.
 *   done: Called when the last frame is drawn, so the box can go away
 *     instead of leaving a hole under the thank you.
 */
function confetti(canvas: HTMLCanvasElement, done: () => void) {
  const draw = canvas.getContext("2d");
  if (draw === null) {
    return;
  }
  const width = (canvas.width = canvas.offsetWidth);
  const height = (canvas.height = canvas.offsetHeight);
  const colours = ["#1a7a43", "#1f45b8", "#7a3a9e", "#e2a33c", "#ffd964"];
  // Just above the top edge, so every piece is inside the box within a few
  // frames. Starting a full box-height above meant the cheer was over before
  // the first piece arrived. (26 December)
  const pieces = Array.from({ length: 36 }, (unused, index) => ({
    x: Math.random() * width,
    y: -8 - Math.random() * 24,
    size: 4 + Math.random() * 4,
    fall: 1.1 + Math.random() * 1.6,
    drift: -0.6 + Math.random() * 1.2,
    turn: Math.random() * Math.PI,
    colour: colours[index % colours.length],
  }));

  let frames = 0;
  function step() {
    frames += 1;
    draw!.clearRect(0, 0, width, height);
    for (const piece of pieces) {
      piece.y += piece.fall;
      piece.x += piece.drift;
      piece.turn += 0.08;
      draw!.save();
      draw!.translate(piece.x, piece.y);
      draw!.rotate(piece.turn);
      draw!.fillStyle = piece.colour;
      draw!.fillRect(-piece.size / 2, -piece.size / 2, piece.size, piece.size * 0.6);
      draw!.restore();
    }
    // About one and a half seconds at sixty frames, which is long enough for
    // every piece to cross the box and short enough to never annoy.
    if (frames < 90) {
      requestAnimationFrame(step);
    } else {
      draw!.clearRect(0, 0, width, height);
      done();
    }
  }
  step();
}

export default function ReportProblem({
  ideaId,
  title,
}: {
  ideaId: string;
  title: string;
}) {
  const [step, setStep] = useState<Step>("asking");
  const [ticked, setTicked] = useState<string[]>([]);
  const [note, setNote] = useState("");
  const [cheered, setCheered] = useState(false);
  // Separate from cheered, because the thank you stays and the box does not.
  const [cheering, setCheering] = useState(false);
  const canvas = useRef<HTMLCanvasElement>(null);
  // Whether reporting is configured, read after mounting rather than
  // during the render. Sentry is not initialised while the page is built,
  // so asking mid-render answered no on the server and yes in the
  // browser, React found two different trees and threw the whole box
  // away and rebuilt it. Reading it in an effect makes both first
  // renders agree. (2 January)
  const [canReport, setCanReport] = useState(false);

  useEffect(() => {
    setCanReport(Sentry.isInitialized());
  }, []);

  useEffect(() => {
    if (cheering && canvas.current !== null) {
      confetti(canvas.current, () => setCheering(false));
    }
  }, [cheering]);

  // A fork of this repository builds with no reporting configured, and a
  // button that silently does nothing is worse than no button.
  if (!canReport) {
    return null;
  }

  function send(verdict: "good" | "wrong", codes: string[], typed: string) {
    try {
      Sentry.withScope((scope) => {
        scope.setLevel("info");
        scope.setTag("report", verdict);
        scope.setTag("idea", ideaId);
        scope.setTag("faults", codes.join(" ") || "none");
        scope.setContext("idea", { id: ideaId, title, url: window.location.href });
        if (typed !== "") {
          scope.setContext("note", { said: typed });
        }
        // The message is the grouping key in Sentry, so it names the verdict
        // and the idea and nothing that changes per reader. Reports of one
        // fault on one idea then arrive as one count and not as a pile.
        Sentry.captureMessage(`Idea report: ${verdict} · ${title}`);
      });
      return true;
    } catch {
      return false;
    }
  }

  function answerGood() {
    const sent = send("good", [], "");
    const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    setCheered(sent);
    setCheering(sent && !still);
    setStep(sent ? "thanked" : "failed");
  }

  function answerWrong() {
    setStep("faults");
  }

  function sendFaults() {
    const sent = send("wrong", ticked, note.trim());
    setStep(sent ? "thanked" : "failed");
  }

  function toggle(code: string) {
    setTicked((chosen) =>
      chosen.includes(code)
        ? chosen.filter((held) => held !== code)
        : [...chosen, code],
    );
  }

  if (step === "thanked") {
    return (
      <div className="report" aria-live="polite">
        {cheering && (
          <canvas ref={canvas} className="report-cheer" aria-hidden="true" />
        )}
        <p className="report-thanks">
          {cheered
            ? "Thank you. That is one more idea we know is worth reading."
            : "Thank you. A person reads every report, and a wrong idea comes off the site."}
        </p>
      </div>
    );
  }

  if (step === "failed") {
    return (
      <div className="report" aria-live="polite">
        <p className="report-failed">
          That did not send. Your browser may be offline or blocking it.
        </p>
      </div>
    );
  }

  if (step === "faults") {
    return (
      <div className="report">
        <p className="report-ask">What is wrong with it?</p>
        <fieldset className="report-list">
          <legend className="visually-hidden">What is wrong with it?</legend>
          {FAULTS.map((fault) => (
            <label key={fault.code} className="report-line">
              <input
                type="checkbox"
                checked={ticked.includes(fault.code)}
                onChange={() => toggle(fault.code)}
              />
              <span>{fault.says}</span>
            </label>
          ))}
        </fieldset>

        <label className="report-note">
          <span className="quiet">Anything else (optional)</span>
          <textarea
            rows={3}
            maxLength={MOST_NOTE_CHARACTERS}
            value={note}
            onChange={(event) => setNote(event.target.value)}
          />
        </label>

        <button
          type="button"
          className="ghost"
          disabled={ticked.length === 0 && note.trim() === ""}
          onClick={sendFaults}
        >
          Send the report
        </button>

        <p className="quiet report-small">
          No name, no email, nothing about you. Only what you tick, anything
          you type, and which idea it is about.
        </p>
      </div>
    );
  }

  return (
    <div className="report">
      <p className="report-ask">Does this idea look right to you?</p>
      <div className="report-verdict">
        <button type="button" className="ghost" onClick={answerGood}>
          Yes, it looks right
        </button>
        <button type="button" className="ghost" onClick={answerWrong}>
          No, something is wrong
        </button>
      </div>
      <p className="quiet report-small">
        No name, no email, nothing about you. Only your answer and which idea
        it is about.
      </p>
    </div>
  );
}
