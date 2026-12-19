import type { components } from "../../../packages/contracts/schema";
import ReportChart from "./report-charts";

type View = components["schemas"]["ReportReadView"];
type Evidence = components["schemas"]["ReaderEvidence"];
type Check = components["schemas"]["ReaderCheck"];

const checkStatus: Record<Check["status"], string> = {
  QUEUED: "Not started",
  RUNNING: "In progress",
  COMPLETED: "Completed",
  UNSUPPORTED: "Unavailable",
  NOT_APPLICABLE: "Not applicable",
  ERROR: "Could not complete",
  CANCELLED: "Cancelled",
};

export default function ReportBrief({
  view,
  image,
  onZoom,
  onEvidence,
}: {
  view: View;
  image: string;
  onZoom: () => void;
  onEvidence: (item: Evidence) => void;
}) {
  const doc = view.document;
  const reading = doc.reading;
  const checks = doc.checks ?? [];
  const hasChecks =
    [
      "investigation-reader-v7",
      "investigation-reader-v8",
      "investigation-reader-v9",
      "investigation-reader-v10",
    ].includes(doc.policy) && checks.length > 0;
  const detector = doc.evidence.find(
    (item) => item.evidence_key === "detector",
  );
  const secondaryDetector = doc.evidence.find(
    (item) => item.evidence_key === "secondary-detector",
  );
  const findings = doc.evidence.filter(
    (item) => item !== detector && item !== secondaryDetector,
  );
  const boxes = findings.find((item) => item.preview_pair)?.preview_pair;
  const date = new Date(view.created_at * 1000).toLocaleDateString("en-GB", {
    timeZone: "UTC",
    day: "numeric",
    month: "short",
    year: "numeric",
  });
  const sampling = reading?.sampling;
  const context =
    reading && doc.exhibits.find((e) => e.kind === "regions" && sampling);
  const exhibits = doc.exhibits.filter(
    (e) => e.kind !== "detail" && e !== context,
  );
  return (
    <article className="report-brief">
      <header className="brief-mast reader-masthead" id="overview">
        <div>
          <strong>Image origin report</strong>
          <span>
            Revision {view.version} · {date} UTC
          </span>
        </div>
        <p>Automated assessment. It cannot prove how this image was made.</p>
      </header>
      <section className="brief-lead" aria-labelledby="brief-verdict">
        <div className="brief-result">
          <div className="brief-result-label">
            <span
              className={
                doc.tone === "red" ? "signal-declared" : "signal-unclear"
              }
            />
            {reading ? "01 / Result" : "Overall verdict"}
          </div>
          <h1 id="brief-verdict">{doc.title}</h1>
          <p>{doc.explanation}</p>
          {doc.trust !== "Signer trust not assessed" && (
            <p className="brief-trust">{doc.trust}</p>
          )}
          {reading && <p className="reading-scope">{reading.scope}</p>}
          {reading && (
            <div className="reading-direction-counts">
              <a href="#support"><strong>{reading.observations.filter(item => item.direction === "support").length}</strong> In favour</a>
              <a href="#challenge"><strong>{reading.observations.filter(item => item.direction === "challenge").length}</strong> Against</a>
            </div>
          )}
          <div className="brief-next">
            <strong>Next action</strong>
            <span>{doc.next_step}</span>
          </div>
        </div>
        <figure className="brief-plate reader-photo">
          <button
            type="button"
            onClick={onZoom}
            aria-label="Enlarge image preview"
          >
            <span className="brief-image-bound">
              <img src={image} alt="Image examined in this report" />
              {boxes?.map((b, i) => (
                <i
                  key={i}
                  className="brief-box"
                  aria-hidden="true"
                  style={{
                    left: b.x * 100 + "%",
                    top: b.y * 100 + "%",
                    width: b.width * 100 + "%",
                    height: b.height * 100 + "%",
                  }}
                >
                  <b>{i === 0 ? "A" : "B"}</b>
                </i>
              ))}
            </span>
          </button>
          <figcaption>
            <span>
              {boxes
                ? "A and B mark the first possible matching pair."
                : "Image examined"}
            </span>
            <button
              type="button"
              onClick={onZoom}
              aria-label="Open full preview"
            >
              Enlarge ↗
            </button>
          </figcaption>
        </figure>
      </section>
      {reading && (
        <>
          <nav className="brief-index" aria-label="Report sections">
            <a href="#overview">Result</a>
            <a href="#support">In favour</a>
            <a href="#challenge">Against</a>
            <a
              href="#measurements"
              onClick={() => {
                const appendix =
                  document.querySelector<HTMLDetailsElement>(
                    ".reading-appendix",
                  );
                if (appendix) appendix.open = true;
              }}
            >
              Measurements
            </a>
          </nav>
          <div
            className="reading-coverage"
            aria-label="Examination coverage"
            role="group"
          >
            {checks.map((check) => (
              <a
                key={check.check_key}
                href="#checks"
                data-complete={check.status === "COMPLETED"}
                onClick={() => {
                  const appendix =
                    document.querySelector<HTMLDetailsElement>(
                      ".reading-appendix",
                    );
                  if (appendix) appendix.open = true;
                }}
              >
                <span>{check.title}</span>
                <strong>{checkStatus[check.status]}</strong>
              </a>
            ))}
          </div>
          {context && sampling && (
            <figure className="reading-map">
              <figcaption>
                <strong>{context.title}</strong>
                <p>{context.caption}</p>
              </figcaption>
              <svg
                viewBox={`0 0 ${sampling.width} ${sampling.height}`}
                role="img"
                aria-label={`Five sampling windows on the stored ${sampling.width} by ${sampling.height} pixel frame`}
              >
                <rect width="100%" height="100%" fill="var(--report-surface)" />
                {sampling.boxes.map((box, i) => (
                  <rect
                    key={i}
                    x={box.x * sampling.width}
                    y={box.y * sampling.height}
                    width={box.width * sampling.width}
                    height={box.height * sampling.height}
                    fill="var(--report-mark)"
                    stroke="var(--report-accent)"
                    strokeWidth="2"
                    vectorEffect="non-scaling-stroke"
                  >
                    <title>{context.regions?.[i].label}</title>
                  </rect>
                ))}
              </svg>
              <ReportChart exhibit={context} revised />
            </figure>
          )}
          {(["support", "challenge"] as const).map((direction) => {
            const items = reading.observations.filter(
              (item) => item.direction === direction,
            );
            const supporting = direction === "support";
            return (
              <section
                className="reading-part"
                key={direction}
                id={direction}
                aria-labelledby={direction + "-title"}
              >
                <h2 id={direction + "-title"}>
                  <span>{supporting ? "02" : "03"}</span>
                  {supporting ? "Evidence in favour" : "Evidence against"}
                  <small>({items.length})</small>
                </h2>
                {!items.length && (
                  <p>
                    No completed check directly{" "}
                    {supporting ? "supports" : "challenges"} AI generation. The
                    origin may still be uncertain.
                  </p>
                )}
                {items.map((item, index) => (
                  <div className="reading-item" key={item.title}>
                    <div className="reading-plot">
                      {item.evidence_keys.map((key, i) => {
                        const row = doc.evidence.find(
                          (e) => e.evidence_key === key,
                        )!;
                        const score = item.responses?.[i];
                        return (
                          <figure key={key}>
                            <figcaption>{row.title}</figcaption>
                            {score === undefined ? (
                              <ol className="reading-chain">
                                {item.steps?.map((step) => (
                                  <li key={step.label}>
                                    <small>{step.label}</small>
                                    <strong>{step.value}</strong>
                                  </li>
                                ))}
                              </ol>
                            ) : (
                              <>
                                <div className="reading-value">
                                  <strong>Response {score.toFixed(4)}</strong>
                                </div>
                                <div
                                  className="reading-axis"
                                  aria-hidden="true"
                                >
                                  <i style={{ left: score * 100 + "%" }} />
                                </div>
                                <div className="reading-ticks">
                                  <span>0</span>
                                  <span>0.40</span>
                                  <span>0.60</span>
                                  <span>0.85</span>
                                  <span>1</span>
                                </div>
                                <small>
                                  Weak from 0.40, elevated from 0.60, strong
                                  from 0.85.
                                </small>
                              </>
                            )}
                            <button
                              type="button"
                              onClick={() => onEvidence(row)}
                            >
                              Inspect {row.reference_ids.join(", ")}
                            </button>
                          </figure>
                        );
                      })}
                    </div>
                    <div>
                      <h3>
                        {String(index + 1).padStart(2, "0")} / {item.title}
                      </h3>
                      <p>
                        {item.observation} {item.meaning}
                      </p>
                      <p className="reading-limit">{item.limitation}</p>
                    </div>
                  </div>
                ))}
              </section>
            );
          })}
        </>
      )}
      {!reading && (
        <nav className="brief-index" aria-label="Report sections">
          <a href="#evidence">Findings</a>
          <a href="#detector">AI detector</a>
          {hasChecks && <a href="#checks">Requested checks</a>}
          <a href="#measurements">Measurements</a>
          <a href="#sources">Sources</a>
        </nav>
      )}
      <Appendix visual={!!reading}>
        <div className="brief-body">
          <section id="evidence" className="brief-findings">
            <h2>{reading ? "Source records and context" : "What we found"}</h2>
            {findings.length ? (
              findings.map((row) => (
                <button
                  key={row.evidence_key}
                  type="button"
                  className="brief-finding reader-evidence-row"
                  onClick={() => onEvidence(row)}
                >
                  <span className="brief-finding-content">
                    <small>{row.title}</small>
                    <strong>{row.status}</strong>
                    <span>{row.interpretation}</span>
                    {row.status ===
                      "Possible trace of an earlier JPEG save" && (
                      <span>{row.observation}</span>
                    )}
                  </span>
                  <span className="brief-arrow" aria-hidden="true">
                    ↗
                  </span>
                </button>
              ))
            ) : (
              <p>This inspection returned no completed evidence checks.</p>
            )}
          </section>
          <aside
            className="brief-side"
            id="detector"
            aria-labelledby="brief-model"
          >
            <div className="brief-model">
              <h2 id="brief-model">
                {reading || doc.policy === "investigation-reader-v9"
                  ? "AI detectors"
                  : "AI detector"}
              </h2>
              <div className="brief-model-id">
                {reading ||
                doc.policy === "investigation-reader-v8" ||
                doc.policy === "investigation-reader-v9"
                  ? "Soko-786 (Primary)"
                  : "CF-224"}
              </div>
              {(reading ||
                doc.policy === "investigation-reader-v8" ||
                doc.policy === "investigation-reader-v9") && (
                <p>
                  App display name for the unchanged OwensLab commfor-224
                  classifier. No separately trained Soko-786 checkpoint is
                  installed.
                </p>
              )}
              <strong>{detector?.status ?? doc.detector_status}</strong>
              <p>
                {detector
                  ? detector.interpretation
                  : "There is no model score for this image."}
              </p>
              {detector && (
                <button type="button" onClick={() => onEvidence(detector)}>
                  Inspect primary result ↗
                </button>
              )}
              {(reading || doc.policy === "investigation-reader-v9") && (
                <div className="brief-model-secondary">
                  <div className="brief-model-id">
                    DINOv3-L LoRA (Secondary)
                  </div>
                  <p>
                    Team-trained 5-crop native-resolution ViT-L LoRA classifier
                    (step 4,687 EMA).
                  </p>
                  <strong>
                    {secondaryDetector?.status ??
                      doc.secondary_detector_status ??
                      "Unavailable for this inspection"}
                  </strong>
                  <p>
                    {secondaryDetector
                      ? secondaryDetector.interpretation
                      : "There is no secondary model score for this image."}
                  </p>
                  {secondaryDetector && (
                    <button
                      type="button"
                      onClick={() => onEvidence(secondaryDetector)}
                    >
                      Inspect secondary result ↗
                    </button>
                  )}
                </div>
              )}
            </div>
            <div className="brief-policy">
              <h3>How the verdict is decided</h3>
              <p>{doc.decision_policy}</p>
            </div>
          </aside>
        </div>
        {hasChecks && (
          <section
            id="checks"
            className="brief-section"
            aria-labelledby="brief-checks"
          >
            <h2 id="brief-checks">Requested checks</h2>
            <p>
              Each row shows what happened. An unavailable or unfinished check
              is not evidence for or against AI origin.
            </p>
            <ol className="brief-checks">
              {checks.map((check) => {
                const findingIds = check.finding_ids ?? [];
                const referenceIds = check.reference_ids ?? [];
                return (
                  <li key={check.check_key}>
                    <div className="brief-check-heading">
                      <h3>{check.title}</h3>
                      <strong>{checkStatus[check.status]}</strong>
                    </div>
                    <p>{check.result}</p>
                    {(findingIds.length > 0 ||
                      referenceIds.length > 0 ||
                      check.reason_code) && (
                      <details>
                        <summary>Evidence links and technical status</summary>
                        {!!findingIds.length && (
                          <p>Completed finding IDs: {findingIds.join(", ")}</p>
                        )}
                        {!!referenceIds.length && (
                          <p>Sources: {referenceIds.join(", ")}</p>
                        )}
                        {check.reason_code && (
                          <p>Technical status: {check.reason_code}</p>
                        )}
                      </details>
                    )}
                  </li>
                );
              })}
            </ol>
          </section>
        )}
        <section id="measurements" className="brief-section">
          <h2>Image measurements</h2>
          {exhibits.map((item) => (
            <figure key={item.exhibit_key} className="brief-chart">
              <figcaption>
                <h3>{item.title}</h3>
                <p>{item.caption}</p>
              </figcaption>
              <ReportChart exhibit={item} revised />
            </figure>
          ))}
          {!!doc.measurements.length && (
            <details>
              <summary>Measurement values and units</summary>
              <dl className="brief-values">
                {doc.measurements.map((m) => (
                  <div key={m.title}>
                    <dt>{m.title}</dt>
                    <dd>
                      {m.value} · {m.units}{" "}
                      <a href="#sources">{m.reference_ids.join(", ")}</a>
                    </dd>
                  </div>
                ))}
              </dl>
            </details>
          )}
          <details>
            <summary>How can camera and AI images behave alike?</summary>
            <p>
              These are hypothetical explanations. A smooth sky can have little
              texture in either kind of image. Fine detail can come from grass,
              fabric or compression. There is no validated normal range here
              that separates AI images from camera photographs.
            </p>
            {doc.measurements.map((m) => (
              <div className="brief-comparison" key={m.title}>
                <strong>{m.title}</strong>
                <p>Camera · {m.camera}</p>
                <p>Generated · {m.generated}</p>
              </div>
            ))}
          </details>
          <details>
            <summary>Limits of this inspection</summary>
            <ul>
              {doc.limitations.map((text) => (
                <li key={text}>{text}</li>
              ))}
            </ul>
          </details>
          {!!doc.notes.length && (
            <details className="reader-notes">
              <summary>Reviewer notes</summary>
              <p>These are unverified human observations.</p>
              {doc.notes.map((note, i) => (
                <p dir="auto" key={i}>
                  {note}
                </p>
              ))}
            </details>
          )}
        </section>
        <section id="sources" className="brief-section">
          <h2>Sources and file record</h2>
          <details>
            <summary>
              Sources used in this report ({doc.references.length})
            </summary>
            <ul>
              {doc.references.map((ref) => (
                <li key={ref.reference_id}>
                  {ref.reference_id} ·{" "}
                  {ref.url.startsWith("https://") ? (
                    <a href={ref.url} target="_blank" rel="noreferrer">
                      {ref.title}
                    </a>
                  ) : (
                    ref.title
                  )}
                  <p>
                    {ref.publisher} · {ref.year}. {ref.scope}
                  </p>
                </li>
              ))}
            </ul>
          </details>
          <details>
            <summary>Report identity and integrity</summary>
            <dl className="brief-values">
              <div>
                <dt>Report</dt>
                <dd>
                  {view.report_id} · Revision {view.version}
                </dd>
              </div>
              <div>
                <dt>Original file SHA-256</dt>
                <dd>{view.original_sha256}</dd>
              </div>
              <div>
                <dt>Saved report SHA-256</dt>
                <dd>{view.snapshot_sha256}</dd>
              </div>
            </dl>
          </details>
        </section>
      </Appendix>
    </article>
  );
}

function Appendix({
  visual,
  children,
}: {
  visual: boolean;
  children: React.ReactNode;
}) {
  return visual ? (
    <details className="reading-appendix">
      <summary>Technical appendix</summary>
      {children}
    </details>
  ) : (
    <>{children}</>
  );
}
