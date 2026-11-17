import type { Metadata } from "next";
import Link from "next/link";
import "@fontsource-variable/instrument-sans";
import "@fontsource/instrument-serif/latin-400-italic.css";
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
              <div>
                <strong>OriginScope</strong>
                <p>Image evidence, explained clearly.</p>
              </div>
              <div className="footer-links">
                <Link href="/guide">Methods and guidance</Link>
                <Link href="/guide#privacy">Privacy and retention</Link>
              </div>
            </footer>
          </InspectionProvider>
        </WorkspaceSessionProvider>
      </body>
    </html>
  );
}
