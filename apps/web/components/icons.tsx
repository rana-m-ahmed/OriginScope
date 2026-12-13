/**
 * OriginScope line icons: 20px grid, 1.6px stroke, round joins. Decorative by default
 * (aria-hidden); pair every icon with visible text so meaning never depends on the glyph.
 */
const paths = {
  inspect: (
    <>
      <rect x="3" y="7" width="10" height="10" rx="2" />
      <circle cx="12" cy="8" r="5" />
    </>
  ),
  cases: (
    <>
      <path d="M3 6.5A1.5 1.5 0 0 1 4.5 5h3.6l1.6 1.8h5.8A1.5 1.5 0 0 1 17 8.3v6.2a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 3 14.5Z" />
      <path d="M3 9h14" />
    </>
  ),
  lab: (
    <>
      <path d="M3.5 16.5h13" />
      <path d="M5 13.5l3-4 3 2.5 4-6" />
      <circle cx="15" cy="6" r="1.2" />
    </>
  ),
  guide: (
    <>
      <path d="M4 4.5h4.5A1.5 1.5 0 0 1 10 6v10a1.5 1.5 0 0 0-1.5-1.5H4Z" />
      <path d="M16 4.5h-4.5A1.5 1.5 0 0 0 10 6v10a1.5 1.5 0 0 1 1.5-1.5H16Z" />
    </>
  ),
  upload: (
    <>
      <path d="M10 13V4" />
      <path d="M6.5 7.5 10 4l3.5 3.5" />
      <path d="M4 12.5v2A1.5 1.5 0 0 0 5.5 16h9a1.5 1.5 0 0 0 1.5-1.5v-2" />
    </>
  ),
  download: (
    <>
      <path d="M10 4v9" />
      <path d="M6.5 9.5 10 13l3.5-3.5" />
      <path d="M4 15.5h12" />
    </>
  ),
  check: <path d="m5 10.5 3.2 3L15 6.5" />,
  alert: (
    <>
      <path d="M10 3.5 17 16H3Z" />
      <path d="M10 8.5v3.2" />
      <circle cx="10" cy="13.9" r=".5" />
    </>
  ),
  info: (
    <>
      <circle cx="10" cy="10" r="7" />
      <path d="M10 9.2v4.3" />
      <circle cx="10" cy="6.8" r=".5" />
    </>
  ),
  minus: (
    <>
      <circle cx="10" cy="10" r="7" />
      <path d="M7 10h6" />
    </>
  ),
  clock: (
    <>
      <circle cx="10" cy="10" r="7" />
      <path d="M10 6.5V10l2.5 1.5" />
    </>
  ),
  signature: (
    <>
      <path d="M5 3.5h7l3 3v10H5Z" />
      <path d="M12 3.5v3h3" />
      <path d="m7.5 12.5 1.5 1.5 3-3" />
    </>
  ),
  tag: (
    <>
      <path d="M3.5 10.2V4.5a1 1 0 0 1 1-1h5.7l6.3 6.3-6.7 6.7Z" />
      <circle cx="7" cy="7" r="1" />
    </>
  ),
  trace: (
    <>
      <path d="M4 5h12M4 10h8M4 15h10" />
      <circle cx="15" cy="10" r="1.6" />
    </>
  ),
  detector: (
    <>
      <rect x="4" y="4" width="12" height="12" rx="2" />
      <path d="M7.5 12.5v-2M10 12.5V7.5M12.5 12.5v-3.5" />
    </>
  ),
  fingerprint: (
    <>
      <path d="M6 15.5c.8-1.7 1-3.3 1-5a3 3 0 0 1 6 0c0 1.3-.1 2.6-.5 3.8" />
      <path d="M4.2 12.5c.4-.9.5-1.6.5-2.5a5.3 5.3 0 0 1 10.6 0c0 2-.3 3.8-.9 5.5" />
      <path d="M10 10.5c0 2.2-.4 4-1.3 5.6" />
    </>
  ),
  pixels: (
    <>
      <rect x="3.5" y="3.5" width="13" height="13" rx="1.5" />
      <path d="M3.5 8h13M3.5 12h13M8 3.5v13M12 3.5v13" />
    </>
  ),
  note: (
    <>
      <path d="M4 4.5h12v8l-3.5 3.5H4Z" />
      <path d="M12.5 16v-3.5H16" />
      <path d="M7 8h6M7 10.8h3.5" />
    </>
  ),
  arrow: (
    <>
      <path d="M4 10h11.5" />
      <path d="m11.5 6 4 4-4 4" />
    </>
  ),
  back: (
    <>
      <path d="M16 10H4.5" />
      <path d="m8.5 6-4 4 4 4" />
    </>
  ),
  lock: (
    <>
      <rect x="4.5" y="9" width="11" height="8" rx="1.5" />
      <path d="M7 9V6.5a3 3 0 0 1 6 0V9" />
    </>
  ),
  image: (
    <>
      <rect x="3" y="4" width="14" height="12" rx="2" />
      <circle cx="7.5" cy="8.3" r="1.3" />
      <path d="m3.5 14.5 4-4 3 3 2-2 4 4" />
    </>
  ),
  layers: (
    <>
      <path d="m10 3.5 6.5 3.5L10 10.5 3.5 7Z" />
      <path d="m3.5 10.5 6.5 3.5 6.5-3.5" />
      <path d="m3.5 14 6.5 3.5 6.5-3.5" />
    </>
  ),
} as const;

export type IconName = keyof typeof paths;

export default function Icon({ name, size = 20, className }: { name: IconName; size?: number; className?: string }) {
  return (
    <svg
      className={className ? `icon ${className}` : "icon"}
      width={size}
      height={size}
      viewBox="0 0 20 20"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.6"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      {paths[name]}
    </svg>
  );
}
