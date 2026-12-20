"use client";

import { createContext, useContext, useEffect, useState } from "react";

import { createPortal } from "react-dom";

const MotionContext = createContext(false);
export function useLandingMotion() {
  return useContext(MotionContext);
}

export default function LandingMotion({
  children,
}: {
  children: React.ReactNode;
}) {
  const [enabled, setEnabled] = useState(false);
  const [slot, setSlot] = useState<HTMLElement | null>(null);

  useEffect(() => {
    const preference = matchMedia("(prefers-reduced-motion: reduce)");
    function sync() {
      let optedOut = false;
      try {
        optedOut = localStorage.getItem("originscope.motion") === "off";
      } catch {
        /* A blocked preference store uses the system setting. */
      }
      setEnabled(!preference.matches && !optedOut);
      setSlot(document.getElementById("motion-slot"));
    }
    sync();
    preference.addEventListener("change", sync);
    return () => preference.removeEventListener("change", sync);
  }, []);

  return (
    <MotionContext.Provider value={enabled}>
      <div className="landing" data-motion={enabled ? "on" : "off"}>
        {children}
        {slot &&
          createPortal(
            <button
              className="model-motion"
              title={enabled ? "Pause motion" : "Enable motion"}
              aria-label={enabled ? "Motion on" : "Motion off"}
              aria-pressed={enabled}
              onClick={() => {
                const next = !enabled;
                setEnabled(next);
                try {
                  if (next) localStorage.removeItem("originscope.motion");
                  else localStorage.setItem("originscope.motion", "off");
                } catch {
                  /* Motion can still be controlled for this visit. */
                }
              }}
            >
              <svg
                aria-hidden="true"
                width="18"
                height="18"
                viewBox="0 0 18 18"
                fill="currentColor"
              >
                <path
                  d={enabled ? "M4 3h3v12H4zM11 3h3v12h-3z" : "M4 2l11 7-11 7z"}
                />
              </svg>
              <span>Motion {enabled ? "on" : "off"}</span>
            </button>,
            slot,
          )}
      </div>
    </MotionContext.Provider>
  );
}
