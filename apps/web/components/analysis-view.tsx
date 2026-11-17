"use client";
import type { components } from "../../../packages/contracts/schema";
import VerdictCard from "./verdict-card";

type Analysis = components["schemas"]["Analysis"];
const names: Record<string, string> = {
  integrity: "Original file fingerprint",
  container: "File type and dimensions",
  metadata: "Camera and software information",
  c2pa: "Signed image history",
  technical: "Pixel and processing context",
  cf224: "Experimental detector",
  stability: "Processing sensitivity",
};
const statuses: Record<string, string> = {
  QUEUED: "Waiting",
  RUNNING: "In progress",
  COMPLETED: "Complete",
  PARTIAL: "Partially complete",
  FAILED: "Failed",
  CANCELLED: "Cancelled",
  UNSUPPORTED: "Unavailable",
  ERROR: "Needs attention",
};
export default function AnalysisView({ analysis }: { analysis: Analysis }) {
  const pending = ["QUEUED", "RUNNING"].includes(analysis.status);
  const completed = analysis.stages.filter(
    (stage) => !["QUEUED", "RUNNING"].includes(stage.status),
  ).length;
  const review = analysis.assessment.review;
  return (
    <>
      <div className="row">
        <h2>{pending ? "Following the evidence" : "Your findings"}</h2>
        <p className="status-chip" role="status">
          {statuses[analysis.status]}
        </p>
      </div>
      {pending && (
        <>
          <label htmlFor={`progress-${analysis.analysis_id}`}>
            Checks finished
          </label>
          <progress
            id={`progress-${analysis.analysis_id}`}
            max={analysis.stages.length}
            value={completed}
          />
          <p>
            {completed} of {analysis.stages.length} checks finished. You can
            keep this page open while the worker processes your image.
          </p>
        </>
      )}
      <VerdictCard verdict={analysis.assessment.verdict} />
      <details open={pending}>
        <summary>Check progress and availability</summary>
        <ul className="stages">
          {analysis.stages.map((stage) => (
            <li key={stage.name}>
              <span>{names[stage.name] || stage.name}</span>
              <strong>{statuses[stage.status] || stage.status}</strong>
              {stage.reason_code && (
                <small>
                  {stage.reason_code.replaceAll("_", " ").toLowerCase()}
                </small>
              )}
            </li>
          ))}
        </ul>
      </details>
      {!pending && review && (
        <details>
          <summary>Explore completed findings</summary>
          <div className="finding-grid">
            {review.panels.map((panel) => (
              <article className="finding-card" key={panel.label}>
                <span className="muted">{panel.label}</span>
                <h3>{panel.title}</h3>
                <p>{panel.meaning}</p>
                <details>
                  <summary>Alternative explanation and next step</summary>
                  <p>{panel.alternative_view}</p>
                  <p>{panel.example}</p>
                  <p>{panel.next_step}</p>
                  <p className="muted">Evidence scope &mdash; {panel.scope}</p>
                </details>
                <p className="source-links">
                  {panel.reference_ids.map((id) => {
                    const source = review.references.find(
                      (value) => value.reference_id === id,
                    );
                    return source ? (
                      <a
                        key={id}
                        href={source.url}
                        target="_blank"
                        rel="noreferrer"
                      >
                        {id} &middot; {source.publisher}
                      </a>
                    ) : null;
                  })}
                </p>
              </article>
            ))}
          </div>
        </details>
      )}
      <details>
        <summary>Evidence statements and technical records</summary>
        {analysis.assessment.claims.map((claim) => (
          <p key={claim.finding_ids.join()}>{claim.text}</p>
        ))}
        <pre>{JSON.stringify(analysis.findings, null, 2)}</pre>
      </details>
    </>
  );
}
