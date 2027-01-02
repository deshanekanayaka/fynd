"use client";

/**
 * How it works: the seven steps on the right, and one real idea assembled
 * on the left, a plate per layer, from the paper to the finished card.
 *
 * Each step points at the layer it produces, so clicking or hovering a step
 * lifts that plate and the other way round. The stack settles once when the
 * section arrives, and a reader who asked for less motion sees it already
 * settled. The idea shown is the recorded example run. (25 December)
 */

import { useEffect, useRef, useState } from "react";

// Every step names the plate it builds, so one click can light both. The
// `how` line is the engineering behind that step, and `planned` marks the
// ones that are designed but not built yet, because claiming otherwise is
// the thing this product exists to refuse.
const STEPS = [
  {
    name: "Search open-access papers",
    plate: 0,
    how: "A search loop that reads its own results and rewrites the query when every candidate fails the checks.",
    planned: true,
  },
  {
    name: "Read the whole paper",
    plate: 1,
    how: "Four routes to the full text, cheapest first, each answer cached on disk with its own rules.",
    planned: false,
  },
  {
    name: "Find the sentences that name a gap",
    plate: 2,
    how: "A small model with a fixed answer shape, refused if the shape is wrong. It may only copy sentences, never write them.",
    planned: false,
  },
  {
    name: "Prove each sentence is in the paper",
    plate: 3,
    how: "No model at all. The text is normalised for spelling, line breaks and hyphens, then the sentence is located in it.",
    planned: false,
  },
  {
    name: "Compare it with what already exists",
    plate: 4,
    how: "Retrieval over apps, repositories and newer papers, so the idea has to differ from something real.",
    planned: false,
  },
  {
    name: "Write the blueprint",
    plate: 5,
    how: "The strong model, held to the proposal shape the database stores, and priced per call.",
    planned: false,
  },
  {
    name: "Grade it out of ten",
    plate: 5,
    how: "A model as judge, with its agreement against twenty ideas graded by hand as the measurement.",
    planned: true,
  },
];

const CHECKS = [
  ["The paper is recent.", "Published in the last five years."],
  ["The sentence is real.", "Matched against the full text, word for word."],
  ["The link is the right one.", "It leads to that paper and not to another."],
  ["The paper is reachable.", "The link still opens today."],
];

export default function LayerStack() {
  const box = useRef<HTMLDivElement>(null);
  const [chosen, setChosen] = useState(0);
  const [arrived, setArrived] = useState(true);

  useEffect(() => {
    const still = window.matchMedia("(prefers-reduced-motion: reduce)");
    if (still.matches || box.current === null) {
      return;
    }
    setArrived(false);
    const watcher = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            setArrived(true);
            watcher.disconnect();
          }
        }
      },
      { threshold: 0.25 },
    );
    watcher.observe(box.current);
    return () => watcher.disconnect();
  }, []);

  const litPlate = STEPS[chosen].plate;

  /** The classes one plate carries: its place, whether it has landed, and
   *  whether the chosen step builds it. */
  function plateClass(position: number) {
    return `plate p${position + 1}${arrived ? " up" : ""}${
      position === litPlate ? " lit" : ""
    }`;
  }

  /**
   * How far back in the deck a plate sits.
   *
   * Zero is the one the chosen step builds, and it lies flat on top. The
   * rest fan behind it by their distance from it, which is what turns six
   * plates at one angle into a deck with a front.
   */
  function plateDepth(position: number) {
    return { ["--depth" as string]: String(Math.abs(position - litPlate)) };
  }

  // Clicking a plate picks the first step that builds it.
  function pickPlate(position: number) {
    const at = STEPS.findIndex((step) => step.plate === position);
    if (at >= 0) {
      setChosen(at);
    }
  }

  return (
    <div className="built" ref={box}>
      <div className="built-copy">
        <h2>How it works</h2>
        <ol className={`built-checks${arrived ? " drawn" : ""}`}>
          {CHECKS.map(([name, said], position) => (
            <li key={name} style={{ ["--wait" as string]: `${position * 180}ms` }}>
              <svg className="tick" viewBox="0 0 16 16" aria-hidden="true">
                <circle className="ring" cx="8" cy="8" r="7" fill="none" strokeWidth="1.4" />
                <path
                  className="mark"
                  d="M4.6 8.4l2.3 2.3 4.5-5"
                  fill="none"
                  strokeWidth="1.7"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
              <span>
                <b>{name}</b> {said}
              </span>
            </li>
          ))}
        </ol>
      </div>

      {/* One idea, assembled: the paper at the bottom, the published idea on
          top. The words are the recorded example run. */}
      <div className="stack">
        <button type="button" style={plateDepth(0)} className={plateClass(0)} onClick={() => pickPlate(0)}>
          <span className="cap">The paper</span>
          <span className="big">Field detection of leaf disease</span>
          <span className="small">2024 · open access · full text available</span>
        </button>
        <button type="button" style={plateDepth(1)} className={plateClass(1)} onClick={() => pickPlate(1)}>
          <span className="cap">The full text</span>
          <span className="big">9,400 words read</span>
          <span className="small">Introduction to conclusion, not the abstract.</span>
        </button>
        <button type="button" style={plateDepth(2)} className={plateClass(2)} onClick={() => pickPlate(2)}>
          <span className="cap">The sentence</span>
          <span className="big">
            “…and <mark>no public dataset covers the first forty-eight hours</mark>.”
          </span>
        </button>
        <button type="button" style={plateDepth(3)} className={plateClass(3)} onClick={() => pickPlate(3)}>
          <span className="cap">The checks</span>
          <span className="big">Four of four passed</span>
          <span className="small">Recent · in the text · right paper · link opens</span>
        </button>
        <button type="button" style={plateDepth(4)} className={plateClass(4)} onClick={() => pickPlate(4)}>
          <span className="cap">What exists today</span>
          <span className="big">One app, one dataset</span>
          <span className="small">Neither covers the first two days.</span>
        </button>
        <button type="button" style={plateDepth(5)} className={plateClass(5)} onClick={() => pickPlate(5)}>
          <span className="cap">The idea, marked 8 out of 10</span>
          <span className="big">Spotting crop blight in the first two days, on a phone</span>
          <span className="tagrow">
            <span>agriculture</span>
            <span>applied machine learning</span>
          </span>
        </button>
      </div>

      <ol className="built-key">
        {STEPS.map((step, position) => (
          <li key={step.name}>
            <button
              type="button"
              className={`key-row${position === chosen ? " on" : ""}`}
              aria-pressed={position === chosen}
              onMouseEnter={() => setChosen(position)}
              onFocus={() => setChosen(position)}
              onClick={() => setChosen(position)}
            >
              <span className="n">{String(position + 1).padStart(2, "0")}</span>
              <span className="what">{step.name}</span>
            </button>
          </li>
        ))}
      </ol>
    </div>
  );
}
