import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import path from "node:path";
import Link from "next/link";
import LandingMotion from "../components/landing-motion";
import ImageStudy from "../components/image-study";
import EvidencePerspectives from "../components/evidence-perspectives";

export default async function Page() {
  const studyPath = "/art/wing-study-700.webp";
  const bytes = await readFile(path.join(process.cwd(), "public", studyPath));
  const fingerprint = createHash("sha256").update(bytes).digest("hex");
  return (
    <LandingMotion>
      <section className="studio-hero" aria-labelledby="hero-title">
        <div className="studio-inner">
          <div className="studio-copy">
            <h1 id="hero-title">Image <span>forensics.</span></h1>
            <p>Examine an image’s source, its pixels, and the evidence of how it was made.</p>
            <div className="studio-actions">
              <Link className="button" href="/analyze">
                Inspect an image <span className="inspect-arrow" aria-hidden="true" />
              </Link>
              <a href="#evidence-title">Explore the checks</a>
            </div>
          </div>
          <ImageStudy />
        </div>
      </section>

      <section
        className="evidence-section"
        aria-labelledby="evidence-title"
        data-reveal
      >
        <div className="editorial-heading">
          <h2 id="evidence-title">Inside an inspection</h2>
          <p>
            Explore the three kinds of evidence in an image inspection.
          </p>
        </div>
        <EvidencePerspectives studyPath={studyPath} fingerprint={fingerprint} />
        <Link className="text-link methods-link" href="/guide">
          Read about the checks <span aria-hidden="true">→</span>
        </Link>
      </section>

      <section
        className="report-section"
        aria-labelledby="report-title"
        data-reveal
      >
        <div className="report-section-copy">
          <h2 id="report-title">Reading the report</h2>
          <p>
            Start with the assessment. Open any finding to see its evidence, or take the PDF with you.
          </p>
          <Link className="button secondary" href="/guide#result">
            How to read a result <span aria-hidden="true">→</span>
          </Link>
        </div>
        <dl className="report-outline">
          <div><dt>Assessment</dt><dd>What can we say about the image?</dd></div>
          <div><dt>Evidence</dt><dd>Which checks ran, and what did they find?</dd></div>
          <div><dt>Next step</dt><dd>What would help verify its origin?</dd></div>
        </dl>
      </section>

      <section
        className="case-section saved-section"
        aria-labelledby="case-title"
        data-reveal
      >
        <div>
          <h2 id="case-title">Saved investigations.</h2>
          <p>
            Keep related images, notes and report revisions together in a
            private case.
          </p>
        </div>
        <div className="saved-action">
          <Link className="button secondary" href="/workspace">
            Open your cases <span aria-hidden="true">→</span>
          </Link>
        </div>
      </section>
    </LandingMotion>
  );
}
