"use client";
import { useId, useState } from "react";
import HeroArtwork from "./hero-artwork";
const perspectives = [
  {
    title: "The original",
    heading: "File integrity",
    text: "We keep your original intact. Its file fingerprint lets you verify that a downloaded copy matches the upload.",
  },
  {
    title: "Its history",
    heading: "Signed image history",
    text: "See what a signed record says, whether it matches the image and whether its signer is trusted. Camera and software tags are shown separately.",
  },
  {
    title: "The details",
    heading: "Processing clues",
    text: "Compare detail across the frame. When the detector is available, Deep inspection can show how resizing and compression change its response.",
  },
];
export default function EvidencePerspectives({
  studyPath, fingerprint,
}: {
  studyPath: string;
  fingerprint: string;
}) {
  const [selected, setSelected] = useState(0);
  const id = useId();
  const view = perspectives[selected];
  return (
    <div className="perspectives">
      <div className="perspective-art" aria-hidden={selected !== 0}>
        <div className="evidence-diagram" key={selected}>
          {selected === 0 && (
            <figure className="fingerprint-study">
              <img src={studyPath} alt="" loading="lazy" width="700" height="467" />
              <figcaption>
                <strong>Illustration file fingerprint</strong>
                <code aria-label="SHA-256 fingerprint">{fingerprint}</code>
              </figcaption>
            </figure>
          )}
          {selected === 1 && (
            <div className="history-illustration">
              <div className="credential-outline">
                <div className="credential-seal" />
                <span>Signed record</span>
              </div>
              <div className="history-checks">
                <span>Signature and file binding</span>
                <span>Signer trust</span>
              </div>
            </div>
          )}
          {selected === 2 && <HeroArtwork />}
        </div>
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
          <div className="perspective-transition" key={selected}>
            <h3>{view.heading}</h3>
            <p>{view.text}</p>
          </div>
        </div>
      </div>
    </div>
  );
}
