"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
const links = [
  ["/analyze", "Inspect"],
  ["/workspace", "Cases"],
  ["/benchmarks", "Evaluation lab"],
  ["/guide", "Guide"],
];
export default function SiteNavigation() {
  const path = usePathname();
  return (
    <header className="site-header">
      <div className="header-inner">
        <Link className="brand" href="/" aria-label="OriginScope home">
          <span className="brand-mark" aria-hidden="true" />
          Origin<span>Scope</span>
        </Link>
        <nav aria-label="Main navigation">
          {links.map(([href, label]) => (
            <Link
              key={href}
              href={href}
              aria-current={path.startsWith(href) ? "page" : undefined}
            >
              {label}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
