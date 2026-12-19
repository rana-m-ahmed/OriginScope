import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import path from "node:path";
import Link from "next/link";
import LandingMotion from "../components/landing-motion";
import ImageStudy from "../components/image-study";
import ExampleReading from "../components/example-reading";
import measuredPlate from "../components/example-plate-measurements.json";
import EvidencePerspectives from "../components/evidence-perspectives";
import Icon from "../components/icons";
import "../components/landing.css";

const capabilities = [
  {
    num: "01 / Custody",
    title: "Immutable original",
    text: "Raw binary intake with SHA-256 receipts. Stored originals are never re-encoded or modified.",
  },
  {
    num: "02 / Credentials",
    title: "Offline C2PA reader",
    text: "Separates presence, signature binding, and signer trust. No remote manifest or OCSP fetches.",
  },
  {
    num: "03 / Metadata",
    title: "Allowlisted tags & traces",
    text: "ExifTool allowlist excludes GPS and PII while scanning for 19 generator signatures and recipes.",
  },
  {
    num: "04 / Detectors",
    title: "Paired AI signals",
    text: "CF-224 and FVT-639 run independently for cross-detector triage without summing scores.",
  },
];

export default async function Page() {
  const studyPath = "/art/wing-study-700.webp";
  const bytes = await readFile(path.join(process.cwd(), "public", studyPath));
  const fingerprint = createHash("sha256").update(bytes).digest("hex");
  if (fingerprint !== measuredPlate.sha256)
    throw new Error("Illustration measurements require regeneration.");

  return (
    <LandingMotion>
      {/* 01 — Signature Editorial Hero */}
      <section className="es-hero" aria-labelledby="hero-title">
        <div className="es-inner">
          <div className="es-hero-grid">
            <div className="es-hero-copy">
              <p className="es-eyebrow">Digital image forensics</p>
              <h1 id="hero-title">
                <span>How was this </span>
                <em>image made?</em>
              </h1>
              <p className="es-hero-lede">
                Inspect file integrity, signed history, editable traces and pixels. See clearly
                what supports AI generation, what challenges it, and what remains uncertain.
              </p>
              <div className="es-hero-actions">
                <Link className="button es-cta-primary" href="/analyze">
                  Inspect an image <Icon name="arrow" size={18} />
                </Link>
                <a className="button es-cta-secondary" href="#evidence-title">
                  Explore the checks
                </a>
              </div>
            </div>

            <ImageStudy />

            <ul className="es-hero-facts">
              <li>
                <Icon name="fingerprint" size={18} /> Originals are preserved byte-for-byte
              </li>
              <li>
                <Icon name="info" size={18} /> Reports separate evidence from uncertainty
              </li>
            </ul>
          </div>
        </div>
      </section>

      {/* 02 — Real Capabilities Strip */}
      <section className="es-capabilities" aria-label="Core forensic channels">
        <div className="es-inner">
          <ul className="es-cap-grid">
            {capabilities.map((item) => (
              <li key={item.num}>
                <span className="es-cap-num">{item.num}</span>
                <strong>{item.title}</strong>
                <p>{item.text}</p>
              </li>
            ))}
          </ul>
        </div>
      </section>

      {/* 03 — Inside an Inspection */}
      <section className="es-inspect-section" aria-labelledby="evidence-title" data-reveal>
        <div className="es-inner">
          <div className="es-section-head">
            <p className="es-eyebrow">How it works</p>
            <h2 id="evidence-title" className="es-display-h2">
              Inside an <em>inspection</em>
            </h2>
            <p>
              Examine the same illustration through each forensic lens used during an
              investigation. Every method answers a distinct question.
            </p>
          </div>
          <EvidencePerspectives studyPath={studyPath} fingerprint={fingerprint} />
          <div className="es-inspect-footer">
            <Link className="es-inline-link" href="/guide">
              Read about the checks <Icon name="arrow" size={16} />
            </Link>
          </div>
        </div>
      </section>

      {/* 04 — Signature Dark Chapter: Dual Independent Detectors */}
      <section className="es-dark" aria-labelledby="detectors-title" data-reveal>
        <div className="es-inner">
          <div className="es-detectors-grid">
            <div className="es-detectors-copy">
              <p className="es-eyebrow">Statistical channel</p>
              <h2 id="detectors-title" className="es-display-h2">
                Two independent lenses. <em>Never summed.</em>
              </h2>
              <p className="es-detectors-lede">
                When locally qualified, two distinct vision architectures run in isolated
                child processes against the same immutable original. Disagreement is surfaced
                plainly — never smoothed into a single score.
              </p>
              <Link className="es-inline-link" href="/guide#channels">
                Understand detector bands <Icon name="arrow" size={16} />
              </Link>
            </div>

            <figure className="es-detector-figure">
              <picture>
                <source media="(max-width: 720px)" srcSet="/art/dual-optics-760.webp" />
                <img
                  src="/art/dual-optics-1400.webp"
                  alt="Two unmarked optical calibration plates beside brushed copper micrometer rails on deep forest slate."
                  width="1344"
                  height="756"
                />
              </picture>
              <figcaption>
                <span>Conceptual optics study · AI-generated artwork</span>
                <span>Isolated CPU float32 inference</span>
              </figcaption>
            </figure>
          </div>

          <div className="es-detector-specs">
            <article className="es-detector-card" data-role="primary">
              <span className="es-detector-role">01 · Primary detector</span>
              <h3>CF-224</h3>
              <p>
                Product display name for the unchanged OwensLab <code>commfor-224</code>{" "}
                checkpoint, pinned by manifest revision and SHA-256 parity receipt.
              </p>
              <dl className="es-detector-meta">
                <dt>Input view</dt>
                <dd>256 px resize → 224 px center crop</dd>
                <dt>Orientation</dt>
                <dd>Encoded raster (upstream policy)</dd>
                <dt>Runtime</dt>
                <dd>Resident child · float32</dd>
              </dl>
            </article>

            <article className="es-detector-card" data-role="secondary">
              <span className="es-detector-role">02 · Secondary detector</span>
              <h3>FVT-639</h3>
              <p>
                Team-trained rank-16 attention LoRA over frozen{" "}
                <code>vit_large_patch16_dinov3</code> (step 4,687 EMA) for cross-detector triage.
              </p>
              <dl className="es-detector-meta">
                <dt>Input view</dt>
                <dd>5× aligned native 256 px crops</dd>
                <dt>Orientation</dt>
                <dd>EXIF transposed · 16 px grid aligned</dd>
                <dt>Runtime</dt>
                <dd>Resident child · float32</dd>
              </dl>
            </article>
          </div>

          <p className="es-detector-note">
            Neither response is a calibrated probability. Detectors miss many generated images
            after compression, noise or resizing — a low score never proves camera capture.
          </p>
        </div>
      </section>

      {/* 05 — Traceable Examination Sequence */}
      <section className="es-sequence" aria-labelledby="sequence-title" data-reveal>
        <div className="es-inner">
          <div className="es-sequence-head">
            <div>
              <p className="es-eyebrow">Workflow</p>
              <h2 id="sequence-title" className="es-display-h2">
                One image. A traceable examination.
              </h2>
            </div>
            <Link href="/analyze" className="es-inline-link">
              Start an inspection <Icon name="arrow" size={16} />
            </Link>
          </div>

          <ol className="es-steps">
            <li>
              <span className="es-step-index" aria-hidden="true">01</span>
              <strong>Choose an image</strong>
              <p>
                Stream JPEG, PNG or still WebP up to 20 MiB and 30 megapixels. Originals are
                validated and fingerprinted immediately.
              </p>
            </li>
            <li>
              <span className="es-step-index" aria-hidden="true">02</span>
              <strong>Review separated findings</strong>
              <p>
                Inspect completion status for every requested check alongside its exact scope,
                limitations and linked primary sources.
              </p>
            </li>
            <li>
              <span className="es-step-index" aria-hidden="true">03</span>
              <strong>Export verified proof</strong>
              <p>
                Open the interactive visual report or download checksum-verified PDF, JSON and
                reviewer ZIP artifacts before closing your tab.
              </p>
            </li>
          </ol>

          <div className="es-modes" aria-label="Inspection depth modes">
            <div className="es-mode">
              <span className="es-mode-label">Standard · Up to 30 MP</span>
              <h3>Quick Check</h3>
              <p>
                Integrity, container structure, allowlisted metadata, generator traces, offline
                C2PA, bounded raster statistics and paired detectors when qualified.
              </p>
            </div>
            <div className="es-mode">
              <span className="es-mode-label">Extended · Up to 8 MP</span>
              <h3>Deep inspection</h3>
              <p>
                Everything in Quick Check, plus JPEG coefficient/grid analysis, repeated-region
                correspondence and controlled processing-sensitivity probes.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* 06 — Reports Band (Sage) */}
      <section className="es-report-band" aria-labelledby="report-title" data-reveal>
        <div className="es-inner">
          <div className="es-report-grid">
            <div className="es-report-copy">
              <p className="es-eyebrow">Reports</p>
              <h2 id="report-title" className="es-display-h2">
                From findings to a clear report.
              </h2>
              <p>
                Every report freezes the analysis snapshot into one shared projection across the
                web reader and PDF — presenting the result, evidence in favour, evidence against
                and full technical appendix.
              </p>
              <Link className="button es-cta-primary" href="/guide#result">
                How to read a result <Icon name="arrow" size={18} />
              </Link>
            </div>
            <ExampleReading />
          </div>
        </div>
      </section>

      {/* 07 — Closing Call to Action */}
      <section className="es-closing es-dark" aria-labelledby="closing-title" data-reveal>
        <div className="es-inner">
          <div className="es-closing-grid">
            <div className="es-closing-copy">
              <p className="es-eyebrow">Start investigating</p>
              <h2 id="closing-title" className="es-display-h2">
                Examine the file. <em>Keep the uncertainty.</em>
              </h2>
              <p>
                Upload an image for a temporary, private inspection. Access keys stay strictly in
                browser memory and originals are never altered.
              </p>
            </div>
            <div className="es-closing-actions">
              <Link className="button es-cta-on-dark" href="/analyze">
                Inspect an image <Icon name="arrow" size={18} />
              </Link>
              <Link className="es-inline-link" href="/guide">
                Read the guide <Icon name="arrow" size={16} />
              </Link>
            </div>
          </div>
        </div>
      </section>
    </LandingMotion>
  );
}
