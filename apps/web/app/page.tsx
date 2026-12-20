import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import path from "node:path";
import Link from "next/link";
import LandingMotion from "../components/landing-motion";
import HeroArtwork from "../components/hero-artwork";
import ImageStudy from "../components/image-study";
import ExampleReading from "../components/example-reading";
import measuredPlate from "../components/example-reading.json";
import ModeGuide from "../components/evidence-perspectives";
import Icon from "../components/icons";
import "../components/landing.css";

const capabilities = [
  ["File integrity", "A fingerprint identifies the exact file examined."],
  [
    "Recorded provenance",
    "A signed record can describe who made a claim and what they declared.",
  ],
  ["Metadata", "Camera, software and generator tags may survive an edit."],
  [
    "Pixel analysis",
    "Local detail and compression can reveal processing patterns.",
  ],
] as const;

export default async function Page() {
  const studyPath = "/samples/blue.png";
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
                Check an image for signs of AI generation. Compare its signed
                history, metadata and pixel patterns in one report.
              </p>
              <div className="es-hero-actions">
                <Link className="button es-cta-primary" href="/analyze">
                  <Icon name="upload" size={20} /> Inspect an image
                </Link>
                <a className="button es-cta-secondary" href="#evidence-title">
                  Explore the checks <Icon name="arrow" size={18} />
                </a>
              </div>
            </div>

            <HeroArtwork />
          </div>
        </div>
      </section>

      <section id="gallery" className="chapter gallery">
        <div className="es-inner">
          <p className="bridge">What you see is only the surface.</p>
          <h2>
            Every image <em>leaves traces.</em>
          </h2>
          <div className="gallery-stage">
            <div id="specimen-anchor" className="mount">
              <img
                loading="lazy"
                src={studyPath}
                width="1050"
                height="690"
                alt="Blue butterfly illustration with iridescent wings"
              />
            </div>
            <dl>
              {capabilities.map(([title, text]) => (
                <div key={title}>
                  <dt>{title}</dt>
                  <dd>{text}</dd>
                </div>
              ))}
            </dl>
          </div>
        </div>
      </section>
      <section className="chapter" id="laboratory">
        <div className="es-inner">
          <p className="es-eyebrow">Inside an inspection</p>
          <h2 id="evidence-title">
            From wing to <em>pixel.</em>
          </h2>
          <ImageStudy studyPath={studyPath} fingerprint={fingerprint} />
        </div>
      </section>
      <section id="optics" className="chapter chamber">
        <div className="es-inner">
          <p className="bridge">No single signal tells the whole story.</p>
          <h2>
            Two perspectives. <em>Separate findings.</em>
          </h2>
          <p className="center">
            One 1050 × 690 PNG, sampled two ways. Neither detector was available
            in this sample run. These outlines show where each model would look.
          </p>
          <div className="optical-bench">
            {["CF-224", "FVT-639"].map((name, i) => (
              <figure key={name}>
                <div className="sampling">
                  <img
                    loading="lazy"
                    width="1050"
                    height="690"
                    src={studyPath}
                    alt={
                      i
                        ? "Five aligned native crops at the center and four quadrants"
                        : "Center crop after resizing the shorter edge"
                    }
                  />
                  {i ? (
                    [
                      [392, 216],
                      [128, 40],
                      [656, 40],
                      [128, 384],
                      [656, 384],
                    ].map(([x, y]) => (
                      <i
                        key={x + "-" + y}
                        style={{
                          left: x / 10.5 + "%",
                          top: y / 6.9 + "%",
                          width: 256 / 10.5 + "%",
                          height: 256 / 6.9 + "%",
                        }}
                      />
                    ))
                  ) : (
                    <i
                      style={{
                        left: (83 / 389) * 100 + "%",
                        top: "6.25%",
                        width: (224 / 389) * 100 + "%",
                        height: "87.5%",
                      }}
                    />
                  )}
                </div>
                <figcaption>
                  <strong>{name}</strong>
                  {i ? "Five native 256 px crops" : "One resized 224 px crop"}
                </figcaption>
              </figure>
            ))}
          </div>
          <details>
            <summary>How the detector views differ</summary>
            <p>
              CF-224 uses the encoded orientation, resizes the short edge to 256
              pixels and takes the center 224 × 224 pixels. FVT-639 applies EXIF
              orientation and samples up to five 256 × 256 windows aligned to
              eight pixels without resizing. The two responses stay separate.
              Neither is a probability of origin, and low responses cannot
              establish camera capture.
            </p>
            <Link href="/guide#channels">Explore evidence channels</Link>
          </details>
        </div>
      </section>
      <section className="chapter" id="workflow">
        <div className="es-inner">
          <p className="es-eyebrow">The workflow</p>
          <h2>
            Follow the <em>original.</em>
          </h2>
          <ol>
            {[
              [
                "Upload",
                "Choose a JPEG, PNG or still WebP up to 20 MiB and 30 megapixels.",
                "upload",
              ],
              [
                "Examine",
                "See which checks finished and where evidence is missing.",
                "checks",
              ],
              [
                "Review",
                "Open the report or download a verified copy before leaving the tab.",
                "review",
              ],
            ].map(([title, text, img]) => (
              <li key={title}>
                <div>
                  <img
                    loading="lazy"
                    src={"/samples/" + img + ".png"}
                    alt={title + " stage of the butterfly inspection"}
                  />
                </div>
                <h3>{title}</h3>
                <p>{text}</p>
              </li>
            ))}
          </ol>
          <ModeGuide />
        </div>
      </section>
      <section className="chapter" id="reading">
        <div className="es-inner">
          <div className="reading-grid">
            <div>
              <p className="es-eyebrow">Sample report</p>
              <h2>
                From findings to a <em>clear report.</em>
              </h2>
              <p>
                We know this butterfly was drawn in code. The file alone
                couldn’t establish that. See how the report separates the result
                from the limits of the inspection.
              </p>
              <Link href="/guide#result">How to read a result</Link>
            </div>
            <ExampleReading />
          </div>
          <div className="trust">
            <span>Original bytes preserved</span>
            <span>Findings linked to checks</span>
            <span>Access keys stay in memory</span>
            <Link href="/guide#privacy">Privacy and retention</Link>
          </div>
        </div>
      </section>
      <section className="chapter finale" id="rest">
        <div className="es-inner">
          <div className="mount" id="rest-anchor">
            <img
              loading="lazy"
              src={studyPath}
              width="1050"
              height="690"
              alt=""
            />
          </div>
          <h2>
            Look closer. <em>Decide with evidence.</em>
          </h2>
          <Link className="button" href="/analyze">
            Inspect an image <Icon name="arrow" />
          </Link>
        </div>
      </section>
    </LandingMotion>
  );
}
