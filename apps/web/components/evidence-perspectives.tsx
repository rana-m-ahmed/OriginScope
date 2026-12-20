"use client";
import { useState } from "react";
export function Choices({
  labels,
  index,
  change,
  name,
}: {
  labels: string[];
  index: number;
  change: (i: number) => void;
  name: string;
}) {
  return (
    <div className="choices" role="group" aria-label={name}>
      {labels.map((label, i) => (
        <button
          key={label}
          type="button"
          aria-pressed={index === i}
          onClick={() => change(i)}
          onKeyDown={(e) => {
            const next: Record<string, number> = {
              ArrowRight: (i + 1) % labels.length,
              ArrowLeft: (i + labels.length - 1) % labels.length,
              Home: 0,
              End: labels.length - 1,
            };
            if (Object.hasOwn(next, e.key)) {
              e.preventDefault();
              change(next[e.key]);
              (
                e.currentTarget.parentElement!.children[
                  next[e.key]
                ] as HTMLButtonElement
              ).focus();
            }
          }}
        >
          {label}
        </button>
      ))}
    </div>
  );
}
export default function ModeGuide() {
  const [mode, setMode] = useState(0);
  return (
    <div className="mode-guide">
      <Choices
        labels={["Quick Check", "Deep inspection"]}
        name="Compare inspection modes"
        index={mode}
        change={setMode}
      />
      <p aria-live="polite">
        {mode
          ? "Adds JPEG coefficients, repeated-region checks and processing sensitivity where available. Up to 8 megapixels."
          : "Checks file integrity, signed history, metadata, generator traces and pixel structure. Includes qualified detectors when available."}
      </p>
    </div>
  );
}
