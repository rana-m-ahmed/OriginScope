import type { Metadata } from "next";
import "./styles.css";
export const metadata: Metadata = {
  title: "OriginScope | Image evidence workbench",
  description: "Inspect image evidence, preserve original bytes and understand method limitations.",
  robots: { index: false, follow: false },
};
export default function Layout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body><header><a href="/">OriginScope</a><nav aria-label="Main navigation"><a href="/">Quick check</a><a href="/workspace">Cases &amp; benchmarks</a></nav></header><main>{children}</main><footer>Evidence informs an investigation. It does not establish scene truth.</footer></body></html>;
}
