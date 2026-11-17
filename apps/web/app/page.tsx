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
            An image has more to tell. Explore its history, examine the details,
            and leave with a clearer understanding.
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
            There is more
            <br />
            beneath the <em>surface.</em>
          </h2>
          <p>
            Follow the image from its original bytes to the clues within.
            Understand each piece of evidence in context.
          </p>
        </div>
        <EvidencePerspectives />
      </section>
      <section
        className="process-section"
        aria-labelledby="process-title"
        data-reveal
      >
        <div className="editorial-heading">
          <h2 id="process-title">
            From a question
            <br />
            to a clearer <em>picture.</em>
          </h2>
          <Link className="text-link" href="/guide">
            Explore the methods <span aria-hidden="true">&#8599;</span>
          </Link>
        </div>
        <div className="process-grid">
          <article>
            <div className="process-symbol symbol-file" aria-hidden="true" />
            <h3>Bring the image.</h3>
            <p>
              Choose a Quick Check or a deeper inspection. Preserve the original
              and establish its fingerprint.
            </p>
          </article>
          <article>
            <div className="process-symbol symbol-focus" aria-hidden="true" />
            <h3>Follow the findings.</h3>
            <p>
              Read the history and processing clues, with an explanation of what
              each result supports.
            </p>
          </article>
          <article>
            <div className="process-symbol symbol-report" aria-hidden="true" />
            <h3>Take the evidence.</h3>
            <p>
              Download a readable report with visual context, references and
              clear next steps.
            </p>
          </article>
        </div>
      </section>
      <section
        className="report-section"
        aria-labelledby="report-title"
        data-reveal
      >
        <div className="report-section-copy">
          <h2 id="report-title">
            Made to be read.
            <br />
            <em>And understood.</em>
          </h2>
          <p>
            A verdict is the beginning of the explanation. Your report connects
            the findings to their meaning, with visual context, sources and
            alternative viewpoints.
          </p>
          <p className="muted">
            When the evidence leaves origin unresolved, the report makes that
            uncertainty clear.
          </p>
          <Link className="text-link" href="/guide">
            How to read your findings <span aria-hidden="true">&#8599;</span>
          </Link>
        </div>
        <div
          className="report-composition"
          aria-label="Illustrative report layout"
        >
          <div className="report-shadow-sheet" aria-hidden="true" />
          <article className="report-sheet">
            <div className="report-sheet-brand">
              OriginScope <span>Image investigation</span>
            </div>
            <p className="report-example-label">Illustrative report</p>
            <h3>
              The evidence,
              <br />
              <em>explained.</em>
            </h3>
            <div className="report-sheet-verdict">
              <strong>Origin unresolved</strong>
              <p>
                Example outcome. The available evidence leaves questions for
                further review.
              </p>
            </div>
            <dl>
              <div>
                <dt>What was found</dt>
                <dd>Findings linked to completed checks.</dd>
              </div>
              <div>
                <dt>What it means</dt>
                <dd>Interpretation, context and limits.</dd>
              </div>
              <div>
                <dt>Where to look next</dt>
                <dd>References and supporting viewpoints.</dd>
              </div>
            </dl>
            <div className="report-sheet-footer">
              A clear record of what the evidence supports.
            </div>
          </article>
        </div>
      </section>
      <section
        className="case-section"
        aria-labelledby="case-title"
        data-reveal
      >
        <div>
          <h2 id="case-title">
            Keep the whole
            <br />
            <em>investigation.</em>
          </h2>
          <p>
            Bring images, reviewer notes and report revisions together in a
            private case. Return when the next piece of evidence arrives.
          </p>
          <Link className="text-link" href="/workspace">
            Open your cases <span aria-hidden="true">&#8599;</span>
          </Link>
        </div>
        <div className="case-outline">
          <div>
            <h3>Images and originals</h3>
            <p>Evidence with explicit retention.</p>
          </div>
          <div>
            <h3>Your observations</h3>
            <p>Versioned notes with reviewer context.</p>
          </div>
          <div>
            <h3>A record to return to</h3>
            <p>Analysis, reports and case history.</p>
          </div>
        </div>
      </section>
      <section
        className="closing-section"
        aria-labelledby="closing-title"
        data-reveal
      >
        <p>Every image is worth a closer look.</p>
        <h2 id="closing-title">
          Start with
          <br />
          <em>one image.</em>
        </h2>
        <Link className="button" href="/analyze">
          Start an inspection <span aria-hidden="true">&#8599;</span>
        </Link>
      </section>
    </LandingMotion>
  );
}
