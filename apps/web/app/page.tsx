import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import path from "node:path";
import Link from "next/link";
import LandingMotion from "../components/landing-motion";
import ImageStudy from "../components/image-study";
import ExampleReading from "../components/example-reading";
import measuredPlate from "../components/example-plate-measurements.json";
import EvidencePerspectives from "../components/evidence-perspectives";
import ContinuePanel from "../components/continue-panel";
import Icon from "../components/icons";

export default async function Page() {
  const studyPath = "/art/wing-study-700.webp";
  const bytes = await readFile(path.join(process.cwd(), "public", studyPath));
  const fingerprint = createHash("sha256").update(bytes).digest("hex");
  if (fingerprint !== measuredPlate.sha256) throw new Error("Illustration measurements require regeneration.");
  return (
    <LandingMotion>
      <section className="studio-hero" aria-labelledby="hero-title">
        <div className="studio-inner">
          <div className="studio-copy">
            <p className="eyebrow">Image evidence workbench</p>
            <h1 id="hero-title">
              <span>How was this</span> <em>image made?</em>
            </h1>
            <p className="lede">
              Inspect the file, signed history and pixels. Understand what supports AI generation, what challenges it, and what remains uncertain.
            </p>
            <div className="studio-actions">
              <Link className="button button-lg" href="/analyze">
                Inspect an image <Icon name="arrow" size={18} />
              </Link>
              <a className="button button-lg quiet" href="#evidence-title">
                Explore the checks
              </a>
            </div>

          </div>
          <ImageStudy />
            <ul className="hero-facts">
              <li>
                <Icon name="fingerprint" size={18} /> Originals are never modified
              </li>

              <li>
                <Icon name="info" size={18} /> Reports include the uncertainties
              </li>
            </ul>
        </div>
      </section>

      <section className="evidence-section" aria-labelledby="evidence-title" data-reveal>
        <div className="section-heading">
          <p className="eyebrow">How it works</p>
          <h2 id="evidence-title">Inside an inspection</h2>
          <p>Explore the same illustration through the checks used during an investigation. Each method answers a different question.</p>
        </div>
        <EvidencePerspectives studyPath={studyPath} fingerprint={fingerprint} />
        <Link className="text-link methods-link" href="/guide">
          Read about the checks <Icon name="arrow" size={16} />
        </Link>
      </section>

      <section className="examination-sequence" aria-labelledby="sequence-title" data-reveal>
        <div className="sequence-heading">
          <h2 id="sequence-title">One image. A traceable examination.</h2>
          <Link href="/analyze" className="text-link">Start an inspection <Icon name="arrow" size={16} /></Link>
        </div>
        <ol className="sequence-list">
          <li><Icon name="upload" size={23} /><strong>Choose an image</strong><p>JPEG, PNG or still WebP. Choose a quick or deep inspection.</p></li>
          <li><Icon name="inspect" size={23} /><strong>Explore the findings</strong><p>Follow actual check status. Inspect the observations and their limits.</p></li>
          <li><Icon name="cases" size={23} /><strong>Keep your work</strong><p>Create a visual report or save the image and its history to a private case.</p></li>
        </ol>
      </section>
      <section className="report-section" aria-labelledby="report-title" data-reveal>
        <div className="report-section-copy">
          <p className="eyebrow">Reports</p>
          <h2 id="report-title">From findings to a clear report.</h2>
          <p>
            Start with the assessment and its next step. Open any finding to see its evidence and sources, or take the
            verified PDF with you.
          </p>
          <Link className="button secondary" href="/guide#result">
            How to read a result <Icon name="arrow" size={18} />
          </Link>
        </div>
        <ExampleReading />
      </section>

      <section className="case-section saved-section" aria-labelledby="case-title" data-reveal>
        <div>
          <p className="eyebrow">Workspace</p>
          <h2 id="case-title">Saved investigations.</h2>
          <p>Keep related images, reviewer notes and report revisions together in a private case.</p>
        </div>
        <ContinuePanel />
      </section>
    </LandingMotion>
  );
}
