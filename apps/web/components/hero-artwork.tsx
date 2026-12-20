"use client";

import { useEffect, useRef, useState, type CSSProperties } from "react";
import { useLandingMotion } from "./landing-motion";
import { wingTexture } from "./wing";

const textures = [wingTexture(false), wingTexture(true)];

export default function HeroArtwork() {
  const host = useRef<HTMLDivElement>(null);
  const motion = useLandingMotion();
  const [split, setSplit] = useState(50);

  const [failed, setFailed] = useState(false);

  useEffect(() => {
    if (
      !motion ||
      failed ||
      (navigator as Navigator & { connection?: { saveData: boolean } })
        .connection?.saveData
    )
      return;
    const el = host.current!;
    const maps = Array.from(
      el.querySelectorAll<HTMLImageElement>(".wing-pair img:first-child"),
    );
    let cancelled = false;
    let dispose: (() => void) | undefined;
    const fallback = () => {
      if (!cancelled) setFailed(true);
    };
    void Promise.all([
      import("./optical-scene"),
      ...maps.map((img) => img.decode()),
    ])
      .then(([{ createSpecimen }]) => {
        if (!cancelled) dispose = createSpecimen(el, maps, fallback);
      })
      .catch(fallback);
    return () => {
      cancelled = true;
      dispose?.();
    };
  }, [motion, failed]);

  return (
    <figure
      className="specimen"
      aria-label="Interactive butterfly illustration"
    >
      <div
        ref={host}
        className="model"
        data-split={split}
        style={{ "--split": split + "%" } as CSSProperties}
      >
        <div className="model-poster" aria-hidden="true">
          {textures.map((src, i) => (
            <div key={i} className="wing-pair">
              <img src={src} alt="" />
              <img src={src} alt="" />
            </div>
          ))}
          <svg viewBox="0 0 700 460">
            <path
              d="M282 102Q326 134 350 195Q374 134 418 102"
              stroke="currentColor"
              strokeWidth="2"
              fill="none"
            />
            <ellipse cx="350" cy="260" rx="9" ry="83" fill="currentColor" />
          </svg>
        </div>
        <div className="scan-line" aria-hidden="true">
          <span>
            <svg
              width="24"
              height="18"
              viewBox="0 0 24 18"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.6"
            >
              <path d="m8 5-4 4 4 4m8-8 4 4-4 4" />
            </svg>
          </span>
        </div>
        <input
          aria-label="Compare texture and mesh"
          aria-valuetext={split + "% texture, " + (100 - split) + "% mesh"}
          type="range"
          min="0"
          max="100"
          value={split}
          onChange={(e) => setSplit(e.currentTarget.valueAsNumber)}
        />
      </div>
      <figcaption>
        <span>Texture</span>
        <span>Drag to compare</span>
        <span>Mesh</span>
      </figcaption>
    </figure>
  );
}
