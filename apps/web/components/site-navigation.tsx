"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import Brand from "./brand";
import Icon from "./icons";

const links = [
  { href: "/", label: "Overview" },
  { href: "/guide", label: "Guide" },
  { href: "/analyze", label: "Inspect" },
];

export default function SiteNavigation() {
  const path = usePathname();
  return (
    <header className="site-header">
      <div className="header-inner">
        <Link className="brand" href="/" aria-label="OriginScope home">
          <Brand />
        </Link>
        <nav className="main-nav" aria-label="Main navigation">
          {links.map(({ href, label }) => (
            <Link
              key={href}
              href={href}
              aria-current={path === href ? "page" : undefined}
            >
              {label}
              {href === "/analyze" && <Icon name="arrow" size={18} />}
            </Link>
          ))}
          {path === "/" && <span id="motion-slot" />}
        </nav>
      </div>
    </header>
  );
}
