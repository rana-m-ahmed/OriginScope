import { useId } from "react";

/**
 * OriginScope identity: an image frame and an optical aperture registered on one another.
 * Their overlap — the filled lens — is the origin under examination. Geometry is shared with
 * public/brand/*.svg; keep them in sync.
 */
export function BrandMark({ size = 28, mono = false }: { size?: number; mono?: boolean }) {
  const clip = useId();
  return (
    <svg className="brand-symbol" width={size} height={size} viewBox="0 0 32 32" fill="none" aria-hidden="true">
      <defs>
        <clipPath id={clip}>
          <rect x="4" y="11" width="17" height="17" rx="3" />
        </clipPath>
      </defs>
      <circle cx="19" cy="13" r="9" className={mono ? undefined : "brand-lens"} fill="currentColor" clipPath={`url(#${clip})`} />
      <rect x="4" y="11" width="17" height="17" rx="3" stroke="currentColor" strokeWidth="2.2" />
      <circle cx="19" cy="13" r="9" stroke="currentColor" strokeWidth="2.2" />
    </svg>
  );
}

export default function Brand() {
  return (
    <span className="brand-lockup">
      <BrandMark />
      <span className="brand-wordmark">
        Origin<span>Scope</span>
      </span>
    </span>
  );
}
