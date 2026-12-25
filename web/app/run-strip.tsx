/**
 * The seven steps of one discovery run, with what each one produced.
 *
 * It is a recording and not a live run. The numbers are the ones a real run
 * produced, and the band says so, because a fake live counter would be the
 * one thing this product must never ship. Nothing here moves: the layers
 * beside it carry the page's one animation. (25 December)
 */

import type { Step } from "@/app/run-steps";

export default function RunStrip({ steps }: { steps: Step[] }) {
  return (
    <div className="run">
      <div className="run-head">
        <span className="run-label">Run 118 · agriculture · recorded</span>
      </div>
      <ol className="run-steps">
        {steps.map((step, position) => (
          <li className="run-step done" key={step.what}>
            <span className="n">{String(position + 1).padStart(2, "0")}</span>
            <span className="what">
              {step.what}
              <span>{step.detail}</span>
            </span>
            <span className="result">{step.result}</span>
            <span className="cost">{step.paid ? "paid" : "free"}</span>
          </li>
        ))}
      </ol>
    </div>
  );
}
