"use client";

import { createContext, useContext, useEffect, useRef, useState } from "react";

const MotionContext = createContext(false);
export function useLandingMotion() {
  return useContext(MotionContext);
}

export default function LandingMotion({
  children,
}: {
  children: React.ReactNode;
}) {
  const root = useRef<HTMLDivElement>(null);
  const [enabled, setEnabled] = useState(false);
  const [available, setAvailable] = useState(false);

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
      setAvailable(true);
    }
    sync();
    preference.addEventListener("change", sync);
    return () => preference.removeEventListener("change", sync);
  }, []);

  useEffect(() => {
    if (!enabled || !root.current) return;
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (!entry.isIntersecting) continue;
          entry.target.animate(
            [
              { opacity: 0, transform: "translateY(22px)" },
              { opacity: 1, transform: "translateY(0)" },
            ],
            { duration: 700, easing: "cubic-bezier(.2,.7,.2,1)" },
          );
          observer.unobserve(entry.target);
        }
      },
      { threshold: 0.12 },
    );
    root.current
      .querySelectorAll("[data-reveal]")
      .forEach((node) => observer.observe(node));
    return () => {
      observer.disconnect();
      root.current
        ?.getAnimations({ subtree: true })
        .forEach((animation) => animation.cancel());
    };
  }, [enabled]);

  return (
    <MotionContext.Provider value={enabled}>
      <div ref={root} className="landing" data-motion={enabled ? "on" : "off"}>
        {children}
        {available && (
          <button
            className="motion-toggle secondary"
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
            Motion {enabled ? "on" : "off"}
          </button>
        )}
      </div>
    </MotionContext.Provider>
  );
}
