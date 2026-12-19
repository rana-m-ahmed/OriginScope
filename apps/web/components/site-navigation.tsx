"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import Brand from "./brand";
import Icon, { type IconName } from "./icons";

const links: { href: string; label: string; short?: string; icon: IconName }[] = [
  { href: "/analyze", label: "Inspect", icon: "inspect" },
  { href: "/guide", label: "Guide", icon: "guide" },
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
          {links.map(({ href, label, short, icon }) => (
            <Link key={href} href={href} aria-current={path.startsWith(href) ? "page" : undefined}>
              <Icon name={icon} size={18} />
              {short ? (
                <>
                  <span className="nav-long">{label}</span>
                  <span className="nav-short" aria-hidden="true">
                    {short}
                  </span>
                </>
              ) : (
                <span>{label}</span>
              )}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
