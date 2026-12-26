"use client";

/**
 * The engineering practices behind an idea, named with the words the field
 * uses, and honest about which are built.
 *
 * The highlight runs down the list only while the section is on screen, so
 * nothing animates in a tab nobody is looking at, and it does not run at
 * all for a reader who asked for less motion. (25 December)
 */

import { useEffect, useRef, useState } from "react";

const PRACTICES: [string, string, boolean][] = [
  [
    "Retrieval",
    "Open-access search, full text only, every answer cached on disk.",
    true,
  ],
  [
    "RAG",
    "The model may only copy sentences out of the paper that was retrieved.",
    true,
  ],
  [
    "Structured output",
    "A fixed answer shape per call, refused when the shape is wrong.",
    true,
  ],
  [
    "Deterministic guardrails",
    "Four checks in plain code, and each failure is stored with its reason.",
    true,
  ],
  [
    "Model routing",
    "A small model extracts, a strong model writes and grades.",
    true,
  ],
  [
    "Cost accounting",
    "Every call priced: $0.0766 per idea at December 2026 prices.",
    true,
  ],
  ["LLM as a judge", "Graded out of ten, and the score is the gate.", true],
  [
    "Offline evals",
    "Twenty ideas graded by hand, and the judge measured against them.",
    false,
  ],
  [
    "Semantic ranking",
    "Recall and nDCG measured against a graded set of papers.",
    false,
  ],
  [
    "Agentic query loop",
    "The search reads its own results and writes a better query.",
    false,
  ],
  [
    "Tracing and MCP",
    "Every step traced, and the three search tools served to other assistants.",
    false,
  ],
];

export default function Practices() {
  const box = useRef<HTMLDivElement>(null);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    const still = window.matchMedia("(prefers-reduced-motion: reduce)");
    if (still.matches || box.current === null) {
      return;
    }
    const watcher = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          setRunning(entry.isIntersecting);
        }
      },
      { threshold: 0.2 },
    );
    watcher.observe(box.current);
    return () => watcher.disconnect();
  }, []);

  return (
    <div className="practices" ref={box}>
      <div className="practices-head">
        <h3>The engineering behind it</h3>
        <p className="legend">
          <span className="is-built">built</span>
          <span className="is-plan">planned</span>
        </p>
      </div>
      <ol className={`spine${running ? " running" : ""}`}>
        {PRACTICES.map(([name, said, built], position) => (
          <li
            className={built ? "stop" : "stop plan"}
            key={name}
            style={{
              ["--wait" as string]: `${position * 700}ms`,
              ["--step" as string]: String(position),
            }}
          >
            <span className="joint" aria-hidden="true" />
            <span className="term">{name}</span>
            <span className="said">{said}</span>
          </li>
        ))}
      </ol>
    </div>
  );
}
