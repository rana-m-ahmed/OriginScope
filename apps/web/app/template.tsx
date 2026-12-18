/** Remounted per navigation; the CSS entrance is removed under prefers-reduced-motion. */
export default function Template({ children }: { children: React.ReactNode }) {
  return <div className="route-enter">{children}</div>;
}
