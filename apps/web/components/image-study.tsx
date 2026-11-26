"use client";

import { useState } from "react";

export default function ImageStudy() {
  const [zoomed, setZoomed] = useState(false);
  return (
    <figure className="specimen-plate" data-zoomed={zoomed}>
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
    </figure>
  );
}
