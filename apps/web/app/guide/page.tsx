import Link from "next/link";
export default function Page() {
  return (
    <div className="reading-page">
      <div className="page-heading">
        <p className="eyebrow">A guide to your findings</p>
        <h1>Know what the evidence supports.</h1>
        <p className="intro">
          Use the findings together with the original source and the image’s
          history.
        </p>
      </div>
      <section className="panel">
        <h2>Choose the right inspection</h2>
        <p>
          A Quick Check examines file integrity, metadata, signed credentials,
          image structure and an experimental model response when the model is
          available.
        </p>
        <p>
          Deep inspection adds three controlled JPEG and resizing experiments.
          It accepts images up to 8 megapixels. Those copies help you understand
          processing sensitivity.
        </p>
        <Link className="button" href="/analyze">
          Inspect an image
        </Link>
      </section>
      <section className="panel">
        <h2>Understand the result</h2>
        <dl className="guide-definitions">
          <dt>AI generation or editing declared</dt>
          <dd>
            A signed record attached to the file declares AI use. Check whether
            the signer is trusted and what the declaration covers.
          </dd>
          <dt>Unverified declaration</dt>
          <dd>
            Editable information declares AI use. Corroborate it with the
            source.
          </dd>
          <dt>Camera capture declared</dt>
          <dd>
            A trusted signed record declares capture. Read its scope and
            subsequent history.
          </dd>
          <dt>Inconclusive</dt>
          <dd>
            The completed checks could not establish origin. Ask for an earlier
            original, source history or independent review.
          </dd>
        </dl>
      </section>
      <section className="panel">
        <h2>Read colors in their context</h2>
        <p>
          Red identifies a valid signed AI declaration. Amber calls for review.
          Green means its named technical check passed. Blue explains
          measurements. Gray marks unavailable evidence.
        </p>
        <p>
          Model responses are experimental. The displayed score is uncalibrated,
          and the report explains the limits of its use.
        </p>
      </section>
      <section className="panel" id="privacy">
        <h2>Privacy, access and retention</h2>
        <p>
          Images are processed by the local API and worker. Originals remain
          unchanged. Downloaded reports include a sanitized image preview and
          any notes you choose to include.
        </p>
        <p>
          Temporary checks have a 24-hour access lifetime and an access key held
          in application memory. Internal navigation keeps that access.
          Reloading or closing the tab clears it. Save important work to a case
          before reloading.
        </p>
        <p>
          Case retention is explicitly selected for 1–30 days. Workspace
          sessions support reload recovery, expire after inactivity and can be
          ended with Lock workspace. Your local administrator supplies the
          workspace key.
        </p>
        <p>
          Removing a case ends its retention grants. An image can remain while
          another live grant or its temporary lifetime applies. Erasing an image
          removes its logical access and reports as described in the
          confirmation.
        </p>
        <Link className="text-link" href="/workspace">
          Open your workspace →
        </Link>
      </section>
      <section className="panel">
        <h2>When something needs attention</h2>
        <p>
          Keep the page open if an upload is interrupted and use Retry. A queued
          analysis may be waiting for the local worker. A partial result retains
          completed findings and identifies the unavailable checks.
        </p>
        <p>
          Use the trace identifier shown with a request error when asking your
          local administrator for help. Saved cases can be reopened after
          unlocking an expired session.
        </p>
      </section>
    </div>
  );
}
