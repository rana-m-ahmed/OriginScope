"use client";
import { useId, useState } from "react";
import measuredPlate from "./example-plate-measurements.json";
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
    title: "Its tags",
    heading: "Editable source declarations",
    text: "Camera details, software names and AI labels can help explain an image’s history. They are editable. Their absence cannot settle the image’s origin.",
  },
  {
    title: "The details",
    heading: "Processing clues",
    text: "These five windows show measured local brightness variation in the illustration. Different textures, edges and processing can produce different readings. Deep inspection can also compare detector responses after resizing and compression.",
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
        <div
          className="perspective-choices"
          role="group"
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

      <div className="perspective-art" aria-hidden={selected === 1 || selected === 2}>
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
          {selected === 2 && (
            <div className="tag-explanation">
              <img src={studyPath} alt="" loading="lazy" width="700" height="467" />
              <dl><div><dt>Camera</dt><dd>Editable field</dd></div><div><dt>Software</dt><dd>Editable field</dd></div><div><dt>AI source label</dt><dd>Editable field</dd></div></dl>
              <small>Illustration of field types</small>
            </div>
          )}
          {selected === 3 && (
            <figure className="measured-plate">
              <div className="measured-frame">
                <img src={studyPath} alt="Bundled illustration with five measured sampling windows" loading="lazy" width={measuredPlate.width} height={measuredPlate.height} />
                {measuredPlate.regions.map((region, index) => (
                  <span className="measurement-window" key={region.name} aria-hidden="true"
                    style={{left: region.box.x * 100 + "%", top: region.box.y * 100 + "%", width: region.box.w * 100 + "%", height: region.box.h * 100 + "%"}}>
                    <b>{index + 1}</b>
                  </span>
                ))}
              </div>
              <figcaption>Local brightness detail · RMS levels</figcaption>
              <ol className="measured-values" aria-label="Measured brightness variation in five regions">
                {measuredPlate.regions.map((region, index) => (
                  <li key={region.name}><span>{index + 1} · {region.name}</span>
                    <span className="measured-track" aria-hidden="true"><i style={{width: (100 * region.rms / (Math.max(...measuredPlate.regions.map(item => item.rms)) || 1)) + "%"}} /></span>
                    <strong>{region.rms.toFixed(2)}</strong>
                  </li>
                ))}
              </ol>
              <small>Measured on the bundled illustration. Bars compare regions within this image. Local detail alone cannot establish origin.</small>
            </figure>
          )}
        </div>
      </div>
      <div className="perspective-content">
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
