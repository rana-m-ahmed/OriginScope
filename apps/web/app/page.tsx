import Link from "next/link";
import LandingMotion from "../components/landing-motion";
import HeroArtwork from "../components/hero-artwork";
import EvidencePerspectives from "../components/evidence-perspectives";
export default function Page() {
  return (
    <LandingMotion>
      <section className="hero" aria-labelledby="hero-title">
        <div className="hero-copy">
          <h1 id="hero-title">
            Look closer.
            <span>
              Understand the <em>evidence.</em>
            </span>
          </h1>
          <p className="hero-description">
            Inspect an image's history, signed credentials and processing clues.
            Get a report with findings, context and references.
          </p>
          <div className="actions hero-actions">
            <Link className="button" href="/analyze">
              Inspect an image <span aria-hidden="true">&#8599;</span>
            </Link>
            <Link className="text-link" href="/workspace">
              Open your workspace
            </Link>
          </div>
          <p className="hero-footnote">
            Private local analysis. Your original stays intact.
          </p>
        </div>
        <HeroArtwork />
      </section>
      <section
        className="evidence-section"
        aria-labelledby="evidence-title"
        data-reveal
      >
        <div className="editorial-heading">
          <h2 id="evidence-title">
            What we <em>examine.</em>
          </h2>
          <p>
            Start with the file, read its recorded history, then explore the
            details. Each check answers a different question.
          </p>
        </div>
        <EvidencePerspectives />
        <Link className="text-link methods-link" href="/guide">
          Read about the checks <span aria-hidden="true">&#8599;</span>
        </Link>
      </section>
      <section
        className="report-section"
        aria-labelledby="report-title"
        data-reveal
      >
        <div className="report-section-copy">
          <h2 id="report-title">
            Your findings.
            <br />
            <em>In context.</em>
          </h2>
          <p>
            Read the verdict first, then see the findings behind it. Visual
            comparisons, explanations and references help you decide what to
            investigate next.
          </p>
          <p className="muted">
            Unresolved questions and unverified reviewer notes are clearly
            identified.
          </p>
          <a
            className="text-link"
            href="/samples/example-report.pdf"
            target="_blank"
            rel="noreferrer"
            aria-label="View sample report (PDF, opens in a new tab)"
          >
            View sample report <span aria-hidden="true">&#8599;</span>
          </a>
        </div>
        <figure className="sample-report">
          <a
            href="/samples/example-report.pdf"
            target="_blank"
            rel="noreferrer"
            aria-label="Open the sample report PDF in a new tab"
          >
            <img
              src="/samples/report-cover.webp"
              alt="First page of an example OriginScope report showing a scoped verdict, image preview and findings table"
              width="760"
              height="1075"
              loading="lazy"
            />
          </a>
          <figcaption>
            Illustrative sample with a test credential. Three pages.
          </figcaption>
        </figure>
      </section>
      <section
        className="case-section saved-section"
        aria-labelledby="case-title"
        data-reveal
      >
        <div>
          <h2 id="case-title">
            Saved <em>investigations.</em>
          </h2>
          <p>
            Keep images, reviewer notes and report versions in a private case.
            Pick up where you left off when new evidence arrives.
          </p>
          <Link className="text-link" href="/workspace">
            Open your cases <span aria-hidden="true">&#8599;</span>
          </Link>
        </div>
        <div className="saved-action">
          <p>Have an image to examine?</p>
          <Link className="button" href="/analyze">
            Start an inspection <span aria-hidden="true">&#8599;</span>
          </Link>
        </div>
      </section>
    </LandingMotion>
  );
}
