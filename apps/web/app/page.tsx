import Link from "next/link";
export default function Page() {
  return (
    <>
      <section className="hero">
        <div>
          <p className="eyebrow">Your image investigation workspace</p>
          <h1>
            Look closer.
            <br />
            Understand the evidence.
          </h1>
          <p className="intro">
            Explore an image’s history, inspect its technical clues and take
            away a report you can actually read.
          </p>
          <div className="actions">
            <Link className="button" href="/analyze">
              Inspect an image <span aria-hidden="true">→</span>
            </Link>
            <Link className="text-link" href="/workspace">
              Open your workspace
            </Link>
          </div>
          <p className="muted">Private local analysis · JPEG, PNG and WebP</p>
        </div>
        <div
          className="report-example"
          aria-label="Example of how findings are explained"
        >
          <div className="row">
            <span>What the evidence says</span>
            <span className="status-chip">Example</span>
          </div>
          <h2>A clearer picture of what you know.</h2>
          <dl className="example-findings">
            <div>
              <dt>Image history</dt>
              <dd>Read declarations and check signer trust.</dd>
            </div>
            <div>
              <dt>Processing clues</dt>
              <dd>Explore compression and pixel detail.</dd>
            </div>
            <div>
              <dt>Your next step</dt>
              <dd>Understand which evidence to request.</dd>
            </div>
          </dl>
          <p>Each finding comes with its meaning, limits and sources.</p>
        </div>
      </section>
      <section className="section-block">
        <div className="section-heading">
          <p className="eyebrow">From file to understanding</p>
          <h2>A simple path through a complex question.</h2>
        </div>
        <div className="feature-grid">
          <article>
            <h3>Bring your image</h3>
            <p>
              Select a file and choose a Quick Check or a deeper processing
              inspection. The original gets a verifiable fingerprint.
            </p>
          </article>
          <article>
            <h3>Read the findings</h3>
            <p>
              See signed history, editable information and model responses with
              an explanation of what each supports.
            </p>
          </article>
          <article>
            <h3>Keep the investigation</h3>
            <p>
              Generate a readable report, or save evidence and reviewer notes in
              a private case.
            </p>
          </article>
        </div>
      </section>
      <section className="split-section section-block">
        <div>
          <p className="eyebrow">Built for careful decisions</p>
          <h2>Useful findings. Honest uncertainty.</h2>
        </div>
        <div>
          <p>
            Some images have a signed declaration. Others leave the origin
            unresolved. OriginScope explains those outcomes and the trust behind
            them.
          </p>
          <p>
            Experimental detector responses and compression measurements need
            context. “Inconclusive” is a result you can investigate further.
          </p>
          <Link className="text-link" href="/guide">
            Understand the methods →
          </Link>
        </div>
      </section>
      <section className="cta-panel">
        <div>
          <h2>Start with one image.</h2>
          <p>Follow the evidence, then decide what to do next.</p>
        </div>
        <Link className="button" href="/analyze">
          Start an inspection
        </Link>
      </section>
    </>
  );
}
