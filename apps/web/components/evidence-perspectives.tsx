"use client";

import { useId, useState } from "react";
const perspectives = [
  {
    title: "The original",
    heading: "Every investigation starts with the file.",
    text: "Keep the original intact. Its fingerprint gives you a reference for the exact bytes you received, while a separate preview makes it safe to explore.",
    detail: "Original bytes and a verifiable file fingerprint",
  },
  {
    title: "Its history",
    heading: "A declaration deserves a closer look.",
    text: "Examine signed image history, what it declares and whether its signer is trusted. Camera and software metadata add context to the story.",
    detail: "Signed declarations, signer trust and editable metadata",
  },
  {
    title: "The details",
    heading: "Look at what processing leaves behind.",
    text: "Explore pixel detail, compression and controlled processing experiments. Each finding explains what it supports, its limits and the questions that remain.",
    detail: "Processing context with clear limits and references",
  },
];
export default function EvidencePerspectives() {
  const [selected, setSelected] = useState(0);
  const id = useId();
  const view = perspectives[selected];
  return (
    <div className="perspectives">
      <div
        className={`perspective-art perspective-art-${selected}`}
        aria-hidden="true"
      >
        <img
          src="/art/optical-assembly.webp"
          alt=""
          width="1536"
          height="1024"
          loading="lazy"
        />
        <div className="detail-window" />
        <div className="perspective-caption">{view.detail}</div>
      </div>
      <div className="perspective-content">
        <div
          className="perspective-choices"
          aria-label="Explore image evidence"
        >
          {perspectives.map((item, index) => (
            <button
              key={item.title}
              className="perspective-choice"
              aria-pressed={selected === index}
              aria-controls={id}
              onClick={() => setSelected(index)}
            >
              {item.title}
            </button>
          ))}
        </div>
        <div
          id={id}
          className="perspective-copy"
          aria-live="polite"
          aria-atomic="true"
        >
          <h3>{view.heading}</h3>
          <p>{view.text}</p>
        </div>
      </div>
    </div>
  );
}
