import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import path from "node:path";
import Link from "next/link";
import LandingMotion from "../components/landing-motion";
import ImageStudy from "../components/image-study";
import EvidencePerspectives from "../components/evidence-perspectives";
import ContinuePanel from "../components/continue-panel";
import Icon from "../components/icons";

export default async function Page() {
  const studyPath = "/art/wing-study-700.webp";
  const bytes = await readFile(path.join(process.cwd(), "public", studyPath));
  const fingerprint = createHash("sha256").update(bytes).digest("hex");
  return (
    <LandingMotion>
      <section className="studio-hero" aria-labelledby="hero-title">
        <div className="studio-inner">
          <div className="studio-copy">
            <p className="eyebrow">Image evidence workbench</p>
            <h1 id="hero-title">
              Image <em>forensics.</em>
            </h1>
            <p className="lede">
              See what an image’s file, signed history and pixels can tell you about how it was made, and what they cannot.
            </p>
            <div className="studio-actions">
              <Link className="button button-lg" href="/analyze">
                Inspect an image <Icon name="arrow" size={18} />
              </Link>
              <a className="button button-lg quiet" href="#evidence-title">
                Explore the checks
              </a>
            </div>
            <ul className="hero-facts">
              <li>
                <Icon name="fingerprint" size={18} /> Originals are never modified
              </li>
              <li>
                <Icon name="layers" size={18} /> Each evidence channel is reported separately
              </li>
              <li>
                <Icon name="info" size={18} /> Every finding states its limits
              </li>
            </ul>
          </div>
          <ImageStudy />
        </div>
      </section>

      <section className="evidence-section" aria-labelledby="evidence-title" data-reveal>
        <div className="section-heading">
          <p className="eyebrow">How it works</p>
          <h2 id="evidence-title">Inside an inspection</h2>
          <p>Three kinds of evidence, read separately. None of them is a verdict on its own.</p>
        </div>
        <EvidencePerspectives studyPath={studyPath} fingerprint={fingerprint} />
        <Link className="text-link methods-link" href="/guide">
          Read about the checks <Icon name="arrow" size={16} />
        </Link>
      </section>

      <section className="report-section" aria-labelledby="report-title" data-reveal>
        <div className="report-section-copy">
          <p className="eyebrow">Reports</p>
          <h2 id="report-title">Reading the report</h2>
          <p>
            Start with the assessment and its next step. Open any finding to see its evidence and sources, or take the
            verified PDF with you.
          </p>
          <Link className="button secondary" href="/guide#result">
            How to read a result <Icon name="arrow" size={18} />
          </Link>
        </div>
        <ol className="report-outline">
          <li>
            <span className="outline-index">01</span>
            <div>
              <strong>Result</strong>
              <span>What can we say about the image, and how firmly?</span>
            </div>
          </li>
          <li>
            <span className="outline-index">02</span>
            <div>
              <strong>Evidence in favour</strong>
              <span>Which observations support AI generation?</span>
            </div>
          </li>
          <li>
            <span className="outline-index">03</span>
            <div>
              <strong>Evidence against</strong>
              <span>What challenges that interpretation or limits the evidence?</span>
            </div>
          </li>
        </ol>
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
