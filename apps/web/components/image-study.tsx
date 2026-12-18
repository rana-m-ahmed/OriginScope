"use client";

import { useRef, useState } from "react";
import { useLandingMotion } from "./landing-motion";

const layers = [
  { id: "detector", label: "Detector reading", note: "An uncalibrated model response" },
  { id: "signed", label: "Signed history", note: "Content Credentials, when attached" },
  { id: "tags", label: "Editable tags", note: "Camera, software and AI labels" },
  { id: "pixels", label: "Pixels", note: "The original bytes, never modified" },
];

/**
 * Signature hero: the illustration separated into the layers an inspection reads. CSS 3D only
 * (no WebGL); pointer tilt runs only when landing motion is on. The upper planes are abstract
 * shapes, never sample values, so the illustration cannot be mistaken for a result.
 */
export default function ImageStudy() {
  const [zoomed, setZoomed] = useState(false);
  const motion = useLandingMotion();
  const stack = useRef<HTMLDivElement>(null);
  const frame = useRef(0);

  function tilt(event: React.PointerEvent<HTMLDivElement>) {
    if (!motion || event.pointerType !== "mouse" || !stack.current) return;
    const box = event.currentTarget.getBoundingClientRect();
    const x = (event.clientX - box.left) / box.width - 0.5;
    const y = (event.clientY - box.top) / box.height - 0.5;
    cancelAnimationFrame(frame.current);
    frame.current = requestAnimationFrame(() => {
      stack.current?.style.setProperty("--tilt-x", `${(-y * 6).toFixed(2)}deg`);
      stack.current?.style.setProperty("--tilt-z", `${(x * 6).toFixed(2)}deg`);
    });
  }
  function settle() {
    cancelAnimationFrame(frame.current);
    stack.current?.style.removeProperty("--tilt-x");
    stack.current?.style.removeProperty("--tilt-z");
  }

  return (
    <figure className="specimen-plate" data-zoomed={zoomed}>
      <div className="stack-stage" onPointerMove={tilt} onPointerLeave={settle}>
        <div className="evidence-stack" ref={stack}>
          <div className="stack-plane plane-pixels">
            <picture id="wing-study">
              <source media="(max-width: 680px)" srcSet="/art/wing-study-700.webp" />
              <img
                src="/art/wing-study-1500.webp"
                alt="Copper scales, dark veins and a translucent patch on an illustrated Atlas moth wing."
                width="1500"
                height="1000"
                fetchPriority="high"
                decoding="async"
              />
            </picture>
          </div>
          <div className="stack-plane plane-tags" aria-hidden="true">
            <i />
            <i />
            <i />
          </div>
          <div className="stack-plane plane-signed" aria-hidden="true">
            <span className="seal" />
          </div>
          <div className="stack-plane plane-detector" aria-hidden="true">
            <span className="crop" />
          </div>
        </div>
      </div>
      <figcaption>
        <span className="specimen-caption">
          <strong>Atlas moth wing</strong>
          <span>AI-generated illustration</span>
        </span>
        <button
          className="plate-zoom"
          type="button"
          aria-pressed={zoomed}
          aria-controls="wing-study"
          onClick={() => setZoomed(!zoomed)}
        >
          <span className="loupe-icon" aria-hidden="true" /> 2× zoom
        </button>
      </figcaption>
      <ol className="stack-legend" aria-label="Layers an inspection reads">
        {layers.map((layer) => (
          <li key={layer.id} data-layer={layer.id}>
            <strong>{layer.label}</strong>
            <span>{layer.note}</span>
          </li>
        ))}
      </ol>
    </figure>
  );
}
