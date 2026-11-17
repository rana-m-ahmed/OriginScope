"use client";
import { useId, useState } from "react";
const perspectives = [
  {
    title: "The original",
    heading: "File integrity",
    text: "The original is preserved and given a SHA-256 fingerprint. You can verify that the file you download matches the bytes you uploaded.",
  },
  {
    title: "Its history",
    heading: "Signed image history",
    text: "We examine what an attached record declares, whether its signature and file binding are valid, and whether the signer is trusted. Editable camera and software metadata provide further context.",
  },
  {
    title: "The details",
    heading: "Processing clues",
    text: "Pixel detail, compression and controlled resizing experiments show how the image responds to processing. The findings explain the measurements, their limits and alternative interpretations.",
  },
];
export default function EvidencePerspectives() {
  const [selected, setSelected] = useState(0);
  const id = useId();
  const view = perspectives[selected];
  return (
    <div className="perspectives">
      <div className="perspective-art" aria-hidden="true">
        <div className="evidence-diagram" key={selected}>
          {selected === 0 && (
            <div className="file-illustration">
              <div className="file-outline">
                <div className="file-fold" />
                <span>Original image</span>
                <div className="file-lines" />
              </div>
              <div className="fingerprint-line">
                <span>SHA-256 fingerprint</span>
                <div className="fingerprint-bars">
                  {Array.from({ length: 24 }, (_, i) => (
                    <i key={i} style={{ height: 12 + ((i * 13) % 26) }} />
                  ))}
                </div>
              </div>
            </div>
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
          {selected === 2 && (
            <div className="processing-illustration">
              <div className="pixel-study">
                {Array.from({ length: 36 }, (_, i) => (
                  <i key={i} style={{ opacity: 0.18 + ((i * 7) % 11) / 15 }} />
                ))}
              </div>
              <div className="processing-steps">
                <span>Pixel detail</span>
                <span>Recompression</span>
                <span>Resizing</span>
              </div>
            </div>
          )}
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
