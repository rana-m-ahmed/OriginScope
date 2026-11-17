"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import Brand from "./brand";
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
          <Brand />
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
