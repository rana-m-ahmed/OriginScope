import type { Metadata } from "next";
import Link from "next/link";
import "./styles.css";
import SiteNavigation from "../components/site-navigation";
import { WorkspaceSessionProvider } from "../components/workspace-session";
import { InspectionProvider } from "../components/inspection-session";
export const metadata: Metadata = {
  title: "OriginScope | Image evidence workbench",
  description:
    "Inspect image evidence, preserve original bytes and understand method limitations.",
  robots: { index: false, follow: false },
};
export default function Layout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <a className="skip-link" href="#main">
          Skip to content
        </a>
        <WorkspaceSessionProvider>
          <InspectionProvider>
            <SiteNavigation />
            <main id="main" tabIndex={-1}>
              {children}
            </main>
            <footer className="site-footer">
              <strong>OriginScope</strong>
              <span>Image evidence, explained clearly.</span>
              <Link href="/guide#privacy">Privacy and retention</Link>
            </footer>
          </InspectionProvider>
        </WorkspaceSessionProvider>
      </body>
    </html>
  );
}
