"use client";

/**
 * The two things Fynd does not do yet, drawn as the last two stops on the
 * run.
 *
 * The band above this one ends with seven steps that run. This band keeps
 * the same line going, on paper instead of black and dashed instead of
 * solid, so the unbuilt work reads as the next part of the same list
 * rather than as an advertisement. Amber already means designed and not
 * built everywhere else on this page.
 *
 * There is nothing to press here on purpose. Fynd has no accounts and no
 * mailing list, so a button would promise something the product refuses.
 *
 * The band is fully drawn in CSS and the drawing class only adds the
 * animation. A screenshot, a reader with JavaScript off, and a reader who
 * asked for less motion all get the finished picture. (1 January)
 */

import { useEffect, useRef, useState } from "react";

type Stop = { number: string; title: string; said: string };

const STOPS: Stop[] = [
  {
    number: "08",
    title: "Fynd as a tool server",
    said:
      "The three tools behind the paper search, exposed over the Model Context Protocol, so your own assistant can search, read and check papers the same way Fynd does.",
  },
  {
    number: "09",
    title: "Run a search on your own topic",
    said:
      "Bring your own model key, type a topic, and watch the run happen. Fynd holds no key after launch, so the run is paid for by you, at your provider, and the key is never stored.",
  },
];

export default function SoonSpine() {
  const band = useRef<HTMLElement>(null);
  const [drawing, setDrawing] = useState(false);

  /**
   * The line draws itself down the band once, the first time the band
   * reaches the screen. It never runs a second time, because a line that
   * redraws on every scroll past is noise rather than an arrival.
   */
  useEffect(() => {
    const still = window.matchMedia("(prefers-reduced-motion: reduce)");
    if (still.matches || band.current === null) {
      return;
    }
    const watcher = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            setDrawing(true);
            watcher.disconnect();
          }
        }
      },
      { threshold: 0.25 },
    );
    watcher.observe(band.current);
    return () => watcher.disconnect();
  }, []);

  return (
    <section className={drawing ? "soon-band drawing" : "soon-band"} id="soon" ref={band}>
      <div className="soon">
        <span className="thread" aria-hidden="true" />
        <p className="opening">
          The run stops at seven steps. Two more are designed, and neither one is
          written.
        </p>
        {/* The count is the content here, so the list keeps its role even
            with the markers off. */}
        <ol className="unbuilt" role="list">
          {STOPS.map((stop, position) => (
            <li
              className="unbuilt-item"
              key={stop.number}
              style={{ ["--wait" as string]: `${400 + position * 260}ms` }}
            >
              <span className="pin" aria-hidden="true" />
              <span className="idx">{stop.number}</span>
              <div className="words">
                <h3>{stop.title}</h3>
                <p>{stop.said}</p>
                <span className="unwritten">Not written</span>
              </div>
            </li>
          ))}
        </ol>
        <p className="tail">Seven steps run today. These two do not.</p>
      </div>
    </section>
  );
}
