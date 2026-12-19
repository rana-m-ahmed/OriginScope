import type { Metadata, Viewport } from "next";
import Link from "next/link";
import "@fontsource-variable/instrument-sans";
import "@fontsource/instrument-serif/latin-400.css";
import "@fontsource/instrument-serif/latin-400-italic.css";
import "./theme.css";
import "./styles.css";
import SiteNavigation from "../components/site-navigation";
import { WorkspaceSessionProvider } from "../components/workspace-session";
import { InspectionProvider } from "../components/inspection-session";
import Brand from "../components/brand";
import { ReportAccessProvider } from "../components/report-access";

export const metadata: Metadata = {
  title: "OriginScope | Image evidence workbench",
  description: "Inspect image evidence, preserve original bytes and understand method limitations.",
  robots: { index: false, follow: false },
  icons: {
    icon: [
      { url: "/brand/icon.svg", type: "image/svg+xml" },
      { url: "/brand/icon-32.png", sizes: "32x32", type: "image/png" },
    ],
    apple: "/brand/apple-touch-icon.png",
  },
};

export const viewport: Viewport = { themeColor: "#f7f8fc", colorScheme: "light" };

export default function Layout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <a className="skip-link" href="#main">
          Skip to content
        </a>
        <WorkspaceSessionProvider>
          <InspectionProvider>
            <ReportAccessProvider>
              <SiteNavigation />
              <main id="main" tabIndex={-1}>
                {process.env.ORIGINSCOPE_DISPOSABLE_FIXTURES === "1" && (
                  <p className="disposable-preview" role="status">Private QA preview. Use only test fixtures. Saved data may be lost when the service restarts.</p>
                )}
                {children}
              </main>
              <footer className="site-footer">
                <div className="footer-inner">
                  <div className="footer-brand">
                    <Link className="brand" href="/" aria-label="OriginScope home">
                      <Brand />
                    </Link>
                    <p>Evidence first. Every finding names its scope and its limits.</p>
                  </div>
                  <nav className="footer-links" aria-label="Footer">
                    <Link href="/guide">Methods and guidance</Link>
                    <Link href="/guide#result">Reading a result</Link>
                    <Link href="/guide#privacy">Privacy and retention</Link>
                  </nav>
                </div>
              </footer>
            </ReportAccessProvider>
          </InspectionProvider>
        </WorkspaceSessionProvider>
      </body>
    </html>
  );
}
