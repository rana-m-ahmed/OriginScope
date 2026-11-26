import Link from "next/link";

export default function Page() {
  return (
    <div className="guide-page">
      <div className="page-heading">
        <h1>Guide to image evidence</h1>
        <p className="intro">
          Choose the right check, read the result, and decide what to look for
          next.
        </p>
      </div>
      <div className="guide-layout">
        <nav className="guide-index" aria-label="Guide sections">
          <a href="#checks">Choose a check</a>
          <a href="#result">Read a result</a>
          <a href="#privacy">Privacy and access</a>
          <a href="#help">Troubleshoot</a>
        </nav>
        <div className="guide-content">
          <section className="guide-section" id="checks">
            <h2>Choose a check</h2>
            <dl className="guide-definitions">
              <div>
                <dt>Quick Check</dt>
                <dd>
                  Review file details, editable tags, signed history and pixel
                  structure. See the detector’s response when it can run.
                </dd>
              </div>
              <div>
                <dt>Deep inspection</dt>
                <dd>
                  Compare detector responses on resized and recompressed copies,
                  including JPEG and WebP. Use an image up to 8 megapixels. All
                  copies come from the same image.
                </dd>
              </div>
            </dl>
            <Link className="button" href="/analyze">
              Inspect an image
            </Link>
          </section>
          <section className="guide-section" id="result">
            <h2>Understand the result</h2>
            <dl className="guide-definitions result-key">
              <div>
                <dt>AI detected</dt>
                <dd>
                  A trusted, signed source record declares AI creation.
                  Read the source record for the scope of the claim.
                </dd>
              </div>
              <div>
                <dt>AI not detected</dt>
                <dd>
                  This label requires a qualified detector to return a supported
                  negative result. It is unavailable with the current detector
                  policy.
                </dd>
              </div>
              <div>
                <dt>Unclear</dt>
                <dd>
                  The checks don’t give us enough reliable evidence to decide.
                  Ask for an earlier copy and its source history.
                </dd>
              </div>
            </dl>
            <p className="scope">
              Detector responses are experimental. Pixel differences, a missing
              record or a low response can occur in both camera and AI images.
            </p>
          </section>
          <section className="guide-section" id="privacy">
            <h2>Privacy, access and retention</h2>
            <p>
              The OriginScope server processes your image. Your original stays intact. Reports can
              contain a display copy of the image and notes you choose to
              include.
            </p>
            <dl className="guide-definitions">
              <div>
                <dt>Temporary inspection</dt>
                <dd>
                  Access lasts up to 24 hours. Reloading or closing the tab
                  clears the key held in memory. Save important work to a case
                  first.
                </dd>
              </div>
              <div>
                <dt>Private case</dt>
                <dd>
                  Set retention from 1 to 30 days. Your local administrator
                  supplies the key. Lock the workspace when you finish on a
                  shared computer.
                </dd>
              </div>
              <div>
                <dt>Removing evidence</dt>
                <dd>
                  Removing a case ends its retention grants. An image can remain
                  accessible through a different live grant or its temporary
                  lifetime.
                </dd>
              </div>
            </dl>
          </section>
          <section className="guide-section" id="help">
            <h2>When a check is interrupted</h2>
            <p>
              Keep the tab open and use Retry after a failed upload. A partial
              result includes the checks that finished. If you contact your
              administrator, share the error’s trace identifier.
            </p>
            <Link className="text-link" href="/workspace">
              Open your workspace →
            </Link>
          </section>
        </div>
      </div>
    </div>
  );
}
