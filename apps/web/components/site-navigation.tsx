"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import Brand from "./brand";
import Icon, { type IconName } from "./icons";
import { useWorkspaceSession } from "./workspace-session";

const links: { href: string; label: string; short?: string; icon: IconName }[] = [
  { href: "/analyze", label: "Inspect", icon: "inspect" },
  { href: "/workspace", label: "Cases", icon: "cases" },
  { href: "/benchmarks", label: "Benchmark Lab", short: "Lab", icon: "lab" },
  { href: "/guide", label: "Guide", icon: "guide" },
];

export default function SiteNavigation() {
  const path = usePathname();
  const { session } = useWorkspaceSession();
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
        {session && (
          <Link className="workspace-indicator" href="/workspace" title="Unlocked workspace">
            <span className="indicator-dot" aria-hidden="true" />
            <span className="sr-only">Unlocked workspace: </span>
            {session.owner.label}
          </Link>
        )}
      </div>
    </header>
  );
}
