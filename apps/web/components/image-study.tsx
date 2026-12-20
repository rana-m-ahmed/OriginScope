"use client";
import { useState } from "react";
import data from "./example-reading.json";
import { Choices } from "./evidence-perspectives";

export default function ImageStudy({
  studyPath,
  fingerprint,
}: {
  studyPath: string;
  fingerprint: string;
}) {
  const [index, choose] = useState(0);
  const [zoom, setZoom] = useState(false);
  const titles = [
    "File integrity",
    "Signed image history",
    "Editable metadata",
    "Processing clues",
  ];
  return (
    <div className="specimen-plate evidence-plate fingerprint-study bench">
      <div>
        <div
          className="plate-image measured-plate"
          data-view={index}
          data-zoom={zoom}
        >
          <img
            width="1050"
            height="690"
            loading="lazy"
            src={studyPath}
            alt="Full blue butterfly sample, rendered from the illustrated model"
          />
          {index === 3 && (
            <div className="sample-map" aria-label="Five sampling windows on the full image">
            {data.regions.map((r, i) => (
              <span
                key={i}
                className="measurement-window"
                style={{
                  left: r.x / 10.5 + "%",
                  top: r.y / 6.9 + "%",
                  width: 96 / 10.5 + "%",
                  height: 96 / 6.9 + "%",
                }}
              >
                <b>{i + 1}</b>
              </span>
            ))}
            </div>
          )}
          {index === 1 && <span className="tag">C2PA · {data.history}</span>}
          {index === 2 && (
            <span className="tag">{data.fields} allowlisted fields</span>
          )}
        </div>
        <div className="sample-bar">
          <span>AI-generated illustration · rendered in code</span>
          <button aria-pressed={zoom} onClick={() => setZoom(!zoom)}>
            2× zoom
          </button>
        </div>
      </div>
      <div className="study-copy">
        <Choices
          labels={["Original", "History", "Metadata", "Pixels"]}
          name="Evidence Plate perspectives"
          index={index}
          change={(i) => {
            choose(i);
            setZoom(i === 3);
          }}
        />
        <div
          id="plate-lens-description"
          className="plate-reading"
          aria-live="polite"
        >
          <h3>{titles[index]}</h3>
          {index === 0 && (
            <>
              <p>
                This PNG is the original sample. Its SHA-256 fingerprint
                identifies the exact bytes inspected.
              </p>
              <code>{fingerprint}</code>
            </>
          )}
          {index === 1 && (
            <p>
              Is there a signed record? The offline check found no Content
              Credentials in this PNG. That leaves the creation history open.
            </p>
          )}
          {index === 2 && (
            <p>
              The inspection returned {data.fields} allowlisted fields and{" "}
              {data.traces} generator traces. Metadata can be edited or removed.
            </p>
          )}
          {index === 3 && (
            <>
              <p>
                Local detail in five 96 px windows, measured as residual RMS in
                luminance levels. Texture can change these values.
              </p>
              <ol className="measured-values">
                {data.regions.map((r, i) => (
                  <li key={i}>
                    {i + 1} · {r.name}
                    <strong>{r.rms.toFixed(2)}</strong>
                  </li>
                ))}
              </ol>
            </>
          )}
          {zoom && <small>2× view · switch off zoom for the full image</small>}
        </div>
        <a href="#reading">Read the sample report ↓</a>
      </div>
    </div>
  );
}
