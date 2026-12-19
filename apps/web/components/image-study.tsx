"use client";

import { useState } from "react";
import Icon, { type IconName } from "./icons";

const lenses: { label: string; question: string; detail: string; icon: IconName }[] = [
  { label: "Original", question: "Which file was examined?", detail: "A file fingerprint identifies the uploaded bytes. The preview is a display copy.", icon: "fingerprint" },
  { label: "History", question: "Is there a signed record?", detail: "Content Credentials may describe creation or editing. The signature and signer trust are checked separately.", icon: "layers" },
  { label: "Tags", question: "What does the file declare?", detail: "Camera, software and generator tags can be useful clues. Anyone can edit or copy them.", icon: "info" },
  { label: "Pixels", question: "What patterns can be measured?", detail: "Image detail and encoding can be measured. Qualified detectors return experimental model responses.", icon: "pixels" },
];

export default function ImageStudy() {
  const [zoomed, setZoomed] = useState(false);
  const [selected, setSelected] = useState(0);
  const lens = lenses[selected];

  return (
    <figure className="specimen-plate evidence-plate" data-zoomed={zoomed}>
      <div className="plate-image">
        <picture id="wing-study">
          <source media="(max-width: 680px)" srcSet="/art/wing-study-700.webp" />
          <img
            src="/art/wing-study-1500.webp"
            alt="Copper scales, dark veins and a translucent patch on an illustrated Atlas moth wing."
            width="1500" height="1000" fetchPriority="high" decoding="async"
          />
        </picture>
      </div>
      <figcaption>
        <span className="specimen-caption">
          <strong>Atlas moth wing</strong>
          <span>AI-generated illustration</span>
        </span>
        <button className="plate-zoom" type="button" aria-pressed={zoomed}
          aria-controls="wing-study" onClick={() => setZoomed(!zoomed)}>
          <span className="loupe-icon" aria-hidden="true" /> 2× zoom
        </button>
      </figcaption>
      <div className="plate-lenses" role="group" aria-label="Evidence Plate perspectives">
        {lenses.map((item, index) => (
          <button type="button" key={item.label} aria-pressed={index === selected}
            aria-controls="plate-lens-description" onClick={() => {
              setSelected(index);
              setZoomed(index === 3);
            }}>
            <Icon name={item.icon} size={17} /> <span>{item.label}</span>
          </button>
        ))}
      </div>
      <div className="plate-reading" id="plate-lens-description" aria-live="polite" aria-atomic="true">
        <div className="plate-reading-copy" key={selected}>
          <strong>{lens.question}</strong>
          <p>{lens.detail}</p>
          <small>{selected === 3 && zoomed ? "Illustrative 2× view of the image detail" : "Illustrative guide to the checks"}</small>
        </div>
      </div>
    </figure>
  );
}
