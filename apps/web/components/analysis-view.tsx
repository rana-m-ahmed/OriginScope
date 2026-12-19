"use client";
import { useRef } from "react";
import type { components } from "../../../packages/contracts/schema";
import CorrespondenceView from "./correspondence-view";
import JpegGridView from "./jpeg-grid-view";
import VerdictCard from "./verdict-card";
import EvidenceChannels from "./evidence-channels";
import Icon from "./icons";

type Analysis = components["schemas"]["Analysis"];
const names: Record<string, string> = {
  integrity: "Original file fingerprint",
  container: "File type and dimensions",
  metadata: "Camera and software information",
  generator_traces: "AI generator traces",
  c2pa: "Signed image history",
  technical: "Pixel and processing context",
  jpeg_coefficients: "JPEG coefficient research",
  copy_move: "Geometric correspondence research",
  cf224: "Soko-786 model signal",
  dinov3: "DINOv3-L LoRA secondary signal",
  stability: "Processing sensitivity",
};
const statuses: Record<string, string> = {
  QUEUED: "Waiting",
  RUNNING: "In progress",
  COMPLETED: "Complete",
  PARTIAL: "Partially complete",
  FAILED: "Failed",
  CANCELLED: "Cancelled",
  NOT_APPLICABLE: "Not applicable",
  UNSUPPORTED: "Unavailable",
  ERROR: "Needs attention",
};
export default function AnalysisView({ analysis, preview }: { analysis: Analysis; preview?: string }) {
  const pending = ["QUEUED", "RUNNING"].includes(analysis.status);
  const completed = analysis.stages.filter(
    (stage) => !["QUEUED", "RUNNING"].includes(stage.status),
  ).length;
  const review = analysis.assessment.review;
  const details = useRef<HTMLDetailsElement>(null);
  const panels = useRef<(HTMLElement | null)[]>([]);
  function inspectFinding(id: string) {
    const index = review?.panels.findIndex(panel => panel.finding_ids.includes(id)) ?? -1;
    if (index < 0 || !details.current) return;
    details.current.open = true;
    panels.current[index]?.focus();
  }
  const measured = analysis.stages.filter(stage => stage.status === "COMPLETED").length;
  const unavailable = analysis.stages.filter(stage => stage.status === "UNSUPPORTED").length;
  const credentials = analysis.findings.find((finding) => finding.claim_type === "PROVENANCE_PRESENCE");
  const checks = credentials?.value.checks;
  const entries = checks && typeof checks === "object" ? Object.entries(checks) : [];
  const timedStages = analysis.stages.filter((stage) => stage.finished_at != null);
  const correspondence = analysis.findings.find((finding) => finding.claim_type === "REGION_CORRESPONDENCE");
  const jpeg = analysis.findings.find((finding) => finding.claim_type === "JPEG_COEFFICIENT_CONTEXT");
  const grid = jpeg?.value.shifted_grid_assessment;
  const gridStatus = grid && typeof grid === "object" && "status" in grid ? grid.status : null;
  const gridLabel = gridStatus === "SHIFT_CANDIDATE" ? "Possible shifted JPEG grid"
    : gridStatus === "INCONCLUSIVE" ? "Earlier JPEG grid unclear"
    : gridStatus === "UNSUPPORTED" ? "Earlier JPEG grid could not be measured" : null;
  return (
    <>
      <div className="analysis-head">
        <h2>{pending ? "Following the evidence" : "Your findings"}</h2>
        <p className={`status-chip status-${analysis.status.toLowerCase()}`} role="status">
          {statuses[analysis.status]}
        </p>
      </div>
      {pending && (
        <div className="stage-progress">
          <div className="stage-progress-head">
            <label htmlFor={`progress-${analysis.analysis_id}`}>Checks finished</label>
            <span className="tabular">
              {completed} of {analysis.stages.length}
            </span>
          </div>
          <progress id={`progress-${analysis.analysis_id}`} max={analysis.stages.length} value={completed} />
          <ol className="stage-checklist">
            {analysis.stages.map((stage) => {
              const done = !["QUEUED", "RUNNING"].includes(stage.status);
              return (
                <li key={stage.name} data-state={stage.status.toLowerCase()}>
                  <span className="stage-mark" aria-hidden="true">
                    {stage.status === "COMPLETED" ? <Icon name="check" size={14} /> : stage.status === "RUNNING" ? <span className="spinner" /> : done ? <Icon name="minus" size={14} /> : null}
                  </span>
                  <span>{names[stage.name] || stage.name}</span>
                  <small>{statuses[stage.status] || stage.status}</small>
                </li>
              );
            })}
          </ol>
          <p className="muted">Keep this page open while the local worker processes your image. Unfinished checks are not evidence either way.</p>
        </div>
      )}
      <VerdictCard assessment={analysis.assessment} />
      {!pending && (
        <div className="analysis-coverage" aria-label="Examination coverage">
          <div><strong>{measured} / {analysis.stages.length}</strong><span>Checks completed</span></div>
          <div><strong>{unavailable}</strong><span>Unavailable</span></div>
          <div><strong>{analysis.stages.length - measured - unavailable}</strong><span>Other outcomes</span></div>
        </div>
      )}
      {!pending && <EvidenceChannels analysis={analysis} onFinding={inspectFinding} />}
      {!pending && <h3 className="details-title">Details and records</h3>}
      <details>
        <summary>Check progress and availability</summary>
        <ul className="stages">
          {analysis.stages.map((stage) => (
            <li key={stage.name}>
              <span>{names[stage.name] || stage.name}</span>
              <strong>{statuses[stage.status] || stage.status}</strong>
              {stage.name === "jpeg_coefficients" && gridLabel && <small>{gridLabel}</small>}
              {stage.name === "copy_move" && correspondence?.value.native_patch_status === "UNSUPPORTED_NATIVE_PATCH_SIZE" && (
                <small>Small-patch check unavailable at this image size</small>
              )}
              {stage.reason_code && (
                <small>
                  {stage.reason_code.replaceAll("_", " ").toLowerCase()}
                </small>
              )}
            </li>
          ))}
        </ul>
      </details>
      {entries.length > 0 && (
        <details>
          <summary>Signed record validation</summary>
          <dl className="credential-checks">
            <div><dt>Signer trust</dt><dd>{String(credentials?.value.trust).replaceAll("_", " ").toLowerCase()}</dd></div>
            {entries.map(([label, state]) => (
              <div key={label}><dt>{label.replaceAll("_", " ")}</dt><dd>{String(state).replaceAll("_", " ").toLowerCase()}</dd></div>
            ))}
          </dl>
        </details>
      )}
      {jpeg?.value.historical_claims && typeof jpeg.value.historical_claims === "object" ? (
        <details><summary>JPEG encoding and grid measurements</summary>
          <p>The file uses JPEG encoding. The earlier compression history is unresolved.</p>
          {grid != null && typeof grid === "object" && "status" in grid && (
            <>
              {!("phase" in grid && Array.isArray(grid.phase)) && <p>{gridLabel}.</p>}
              <JpegGridView assessment={grid as Record<string, unknown>} />
            </>
          )}
          <p>The aligned-block test compares coefficient patterns. A shifted pattern is a possible trace of a different grid. Neither establishes double compression on its own.</p>
          <p>Absolute crop distance requires a registered original. Local editing and the number of saves remain undetermined.</p>
        </details>
      ) : null}
      {correspondence && <CorrespondenceView observation={correspondence.value} preview={preview} />}
      {!!analysis.assessment.evidence_groups?.length && (
        <details>
          <summary>Related measurements</summary>
          <p>Measurements in one group can share the same cause.</p>
          <ul>
            {analysis.assessment.evidence_groups.map((group) => (
              <li key={group.mechanism}>{group.mechanism} · {group.finding_ids.length} {group.finding_ids.length === 1 ? "finding" : "findings"}</li>
            ))}
          </ul>
        </details>
      )}
      {!pending && review && (
        <details ref={details}>
          <summary>Explore completed findings</summary>
          <div className="finding-grid">
            {review.panels.map((panel, index) => (
              <article className="finding-card" key={panel.label} tabIndex={-1}
                ref={element => { panels.current[index] = element; }}>
                <span className="muted">{panel.label}</span>
                <h3>{panel.title}</h3>
                <div className="finding-observation">
                  <strong>Observed</strong>
                  <p>{panel.observation}</p>
                </div>
                <p>{panel.meaning}</p>
                <details>
                  <summary>Alternative explanation and next step</summary>
                  <p>{panel.alternative_view}</p>
                  <p>{panel.example}</p>
                  <p>{panel.next_step}</p>
                  <p className="muted">Evidence scope &mdash; {panel.scope}</p>
                  <dl className="finding-source">
                    {analysis.findings.filter(finding => panel.finding_ids.includes(finding.finding_id)).map(finding => (
                      <div key={finding.finding_id}>
                        <dt>{finding.method_id} · {finding.method_version}</dt>
                        <dd><code>{finding.finding_id}</code></dd>
                      </div>
                    ))}
                  </dl>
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
      {!pending && timedStages.length > 0 && (
        <details>
          <summary>Investigation timeline</summary>
          <ol className="stages">
            {timedStages.map((stage) => {
              const finished = new Date(stage.finished_at! * 1000);
              return (
                <li key={stage.name}>
                  <span>{names[stage.name] ?? stage.name}</span>
                  <strong>{statuses[stage.status]}</strong>
                  <time dateTime={finished.toISOString()}>{finished.toLocaleTimeString()}</time>
                </li>
              );
            })}
          </ol>
        </details>
      )}
      {!pending && !!review?.coverage_gaps.length && (
        <details>
          <summary>Investigation limits</summary>
          <ul>
            {review.coverage_gaps.map((gap) => (
              <li key={gap.method}>
                <strong>{names[gap.method] ?? gap.method}</strong>
                <div>{gap.reason.replaceAll("_", " ")}</div>
              </li>
            ))}
          </ul>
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
