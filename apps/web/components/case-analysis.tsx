"use client";
import { useEffect, useRef, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
import { api, auth } from "./api";
import { message, pending, unwrap } from "./workspace-utils";
import { useEvidencePreview } from "./use-evidence-preview";
import AnalysisView from "./analysis-view";
import ReportControls from "./report-controls";

export default function CaseAnalysis({
  analysisId,
  token,
  caseId,
}: {
  analysisId: string;
  token: string;
  caseId: string;
}) {
  const section = useRef<HTMLElement>(null);
  useEffect(() => {
    section.current?.focus({ preventScroll: true });
    section.current?.scrollIntoView({ block: "start" });
  }, [analysisId]);
  const [analysis, setAnalysis] = useState<
    components["schemas"]["Analysis"] | null
  >(null);
  const active = analysis?.analysis_id === analysisId ? analysis : null;
  const preview = useEvidencePreview(active?.evidence_id, token, undefined, active?.original_sha256);
  const [error, setError] = useState("");
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    async function poll() {
      try {
        const value = unwrap(
          await api.GET("/v1/analyses/{analysis_id}", {
            params: { path: { analysis_id: analysisId } },
            headers: auth(token),
            signal: controller.signal,
          }),
        );
        if (controller.signal.aborted) return;
        setAnalysis(value);
        setError("");
        if (pending(value.status)) timer = setTimeout(poll, 1500);
      } catch (e) {
        if (!controller.signal.aborted) setError(message(e));
      }
    }
    void poll();
    return () => {
      controller.abort();
      clearTimeout(timer);
    };
  }, [analysisId, token, retry]);
  async function cancel() {
    try {
      setAnalysis(
        unwrap(
          await api.POST("/v1/analyses/{analysis_id}/cancel", {
            params: { path: { analysis_id: analysisId } },
            headers: auth(token),
          }),
        ),
      );
    } catch (e) {
      setError(message(e));
    }
  }
  return (
    <section ref={section} tabIndex={-1} aria-label="Case analysis">
      <h3>Selected analysis</h3>
      {error && (
        <button
          className="secondary"
          onClick={() => setRetry((value) => value + 1)}
        >
          Retry connection
        </button>
      )}
      {error ? <p role="status">{error}</p> : !analysis ? <p role="status">Loading analysis…</p> : null}
      {active && analysis && (
        <>
          {preview?.error && <p role="status">{preview.error}</p>}
          <div className="case-analysis-layout">
            {preview?.url && (
              <figure className="case-analysis-plate">
                <img className="preview" src={preview.url} alt="Sanitized preview of the image in the selected analysis" />
                <figcaption>Examined image · immutable original preserved</figcaption>
              </figure>
            )}
            <div><AnalysisView analysis={analysis} preview={preview?.url} /></div>
          </div>
          {pending(analysis.status) ? (
            <button className="secondary" onClick={cancel}>
              Cancel analysis
            </button>
          ) : (
            <ReportControls
              analysisId={analysisId}
              token={token}
              caseId={caseId}
            />
          )}
          <details>
            <summary>Supporting findings</summary>
            {analysis.assessment.claims.map((claim) => (
              <p key={claim.finding_ids.join()}>{claim.text}</p>
            ))}
          </details>
        </>
      )}
    </section>
  );
}
