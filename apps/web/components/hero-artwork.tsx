"use client";

import { useEffect, useRef, useState } from "react";
import { useLandingMotion } from "./landing-motion";

export default function HeroArtwork() {
  const host = useRef<HTMLDivElement>(null);
  const poster = useRef<HTMLImageElement>(null);
  const motion = useLandingMotion();
  const [wide, setWide] = useState(false);
  const [loaded, setLoaded] = useState(false);
  const [ready, setReady] = useState(false);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    if (poster.current?.complete && poster.current.naturalWidth)
      setLoaded(true);
    const query = matchMedia("(min-width: 768px)");
    const sync = () => setWide(query.matches);
    sync();
    query.addEventListener("change", sync);
    return () => query.removeEventListener("change", sync);
  }, []);

  useEffect(() => {
    if (!motion || !wide || !loaded || !host.current) return;
    let cancelled = false;
    let dispose: (() => void) | undefined;
    const element = host.current;
    const timer = setTimeout(() => {
      void import("./optical-scene")
        .then(({ createOpticalScene }) => {
          if (cancelled) return;
          dispose = createOpticalScene(
            element,
            () => {
              if (!cancelled) setReady(true);
            },
            () => {
              if (!cancelled) {
                setReady(false);
                setFailed(true);
              }
            },
          );
        })
        .catch(() => {
          if (!cancelled) {
            setReady(false);
            setFailed(true);
          }
        });
    }, 300);
    return () => {
      cancelled = true;
      clearTimeout(timer);
      dispose?.();
      setReady(false);
      setFailed(false);
    };
  }, [motion, wide, loaded]);

  return (
    <div
      className="hero-artwork"
      data-scene-state={failed ? "unavailable" : ready ? "ready" : "poster"}
    >
      <img
        ref={poster}
        src="/art/optical-assembly.webp"
        alt=""
        width="1536"
        height="1024"
        fetchPriority="high"
        onLoad={() => setLoaded(true)}
        className={ready ? "art-poster art-poster-hidden" : "art-poster"}
      />
      <div
        ref={host}
        className={ready ? "optical-canvas is-ready" : "optical-canvas"}
        aria-hidden="true"
      />
      <div className="art-light" aria-hidden="true" />
    </div>
  );
}
