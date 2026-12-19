"use client";
import { useEffect, useRef, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
import { api, apiUrl, auth } from "./api";
import DownloadFeedback from "./download-feedback";
import { OpenReport } from "./report-access";

type Report = components["schemas"]["ReportInfo"];
export default function ReportControls({
  analysisId,
  token,
  caseId,
}: {
  analysisId: string;
  token: string;
  caseId?: string;
}) {
  const [report, setReport] = useState<Report | null>(null);
  const [note, setNote] = useState("");
  const [message, setMessage] = useState("");
  const [digest, setDigest] = useState("");
  const [busy, setBusy] = useState(false);
  const [includeNotes, setIncludeNotes] = useState(false);
  const intent = useRef({ signature: "", key: "" });
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    if (!report || !["QUEUED", "RUNNING"].includes(report.status)) return;
    const id = report.report_id;
    const controller = new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    async function poll() {
      try {
        const { data, error } = await api.GET("/v1/reports/{report_id}", {
          params: { path: { report_id: id } },
          headers: auth(token),
          signal: controller.signal,
        });
        if (controller.signal.aborted) return;
        if (error) throw new Error(error.message);
        if (data) {
          setReport(data);
          if (["QUEUED", "RUNNING"].includes(data.status))
            timer = setTimeout(poll, 1400);
        }
      } catch {
        if (!controller.signal.aborted)
          setMessage(
            "Report status unavailable. Retry the connection to continue.",
          );
      }
    }
    void poll();
    return () => {
      controller.abort();
      clearTimeout(timer);
    };
  }, [report?.report_id, report?.status, token, retry]);
  async function generate() {
    setBusy(true);
    setMessage("");
    setDigest("");
    const body = {
      analysis_id: analysisId,
      reviewer_note: note,
      case_id: caseId,
      include_case_notes: !!caseId && includeNotes,
    };
    const signature = JSON.stringify(body);
    if (intent.current.signature !== signature)
      intent.current = { signature, key: crypto.randomUUID() };
    try {
      const { data, error } = await api.POST("/v1/reports", {
        body,
        headers: { ...auth(token), "Idempotency-Key": intent.current.key },
      });
      if (error) {
        setMessage(error.message);
        return;
      }
      if (data) {
        setReport(data);
        intent.current = { signature: "", key: "" };
      }
    } catch {
      setMessage("Report creation failed. Check the local API.");
    } finally {
      setBusy(false);
    }
  }
  async function download(kind: "pdf" | "bundle" | "json") {
    if (!report) return;
    setDigest("");
    try {
      const response = await fetch(
        `${apiUrl}/v1/reports/${report.report_id}/${kind}`,
        { headers: auth(token) },
      );
      if (!response.ok) throw new Error("Report download unavailable.");
      const blob = await response.blob();
      const hash = Array.from(
        new Uint8Array(
          await crypto.subtle.digest("SHA-256", await blob.arrayBuffer()),
        ),
        (n) => n.toString(16).padStart(2, "0"),
      ).join("");
      if (hash !== response.headers.get("X-Artifact-SHA256"))
        throw new Error("Report checksum mismatch.");
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download =
        kind === "pdf"
          ? "originscope-report.pdf"
          : kind === "json"
            ? "report.json"
            : "reviewer-bundle.zip";
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      setDigest(hash);
      setMessage("Report downloaded and verified.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Download failed.");
    }
  }
  const queued = report && ["QUEUED", "RUNNING"].includes(report.status);
  return (
    <section className="panel" aria-label="Readable forensic report">
      <h2>Your report</h2>
      <p>
        Read the visual investigation or download its PDF. Evidence,
        measurements and sources share the same saved revision. The reviewer
        bundle includes the complete technical record.
      </p>
      {caseId && (
        <label className="check">
          <input
            type="checkbox"
            checked={includeNotes}
            onChange={(event) => setIncludeNotes(event.target.checked)}
          />
          Include this case’s reviewer notes in the report
        </label>
      )}
      <label htmlFor={`note-${analysisId}`}>Reviewer note (optional)</label>
      <textarea
        id={`note-${analysisId}`}
        maxLength={2000}
        value={note}
        onChange={(event) => setNote(event.target.value)}
        rows={3}
        aria-describedby={`note-help-${analysisId}`}
      />
      <p id={`note-help-${analysisId}`} className="muted">
        Reviewer notes are unverified statements, separate from automated
        findings.
      </p>
      <div className="actions">
        <button onClick={generate} disabled={busy || !!queued}>
          {queued ? "Generating report…" : "Generate report"}
        </button>
      </div>
      {report && (
        <p aria-live="polite">
          {report.status === "READY"
            ? "Report ready."
            : report.status === "QUEUED"
              ? "Report queued."
              : report.status === "RUNNING"
                ? "Preparing your report..."
                : `Report ${report.status.toLowerCase()}.`}
        </p>
      )}
      {report?.status === "READY" && (
        <div className="report-downloads">
          <div className="report-ready-actions">
            <div><strong>Visual report ready</strong><span>Revision {report.version} · saved evidence and sources</span></div>
            <div className="actions">
              <OpenReport id={report.report_id} token={token} />
              <button className="secondary" onClick={() => download("pdf")}>Download PDF</button>
            </div>
          </div>
          <details>
            <summary>Technical exports</summary>
            <div className="actions">
              <button className="secondary" onClick={() => download("bundle")}>
                Download reviewer bundle
              </button>
              <button className="secondary" onClick={() => download("json")}>
                Download report JSON
              </button>
            </div>
          </details>
          <details>
            <summary>Report details</summary>
            <p>
              Revision {report.version}
              {report.reason_code && ` · ${report.reason_code}`}
            </p>
          </details>
        </div>
      )}
      {queued && message && (
        <button
          className="secondary"
          onClick={() => {
            setMessage("");
            setRetry((value) => value + 1);
          }}
        >
          Retry report connection
        </button>
      )}
      <DownloadFeedback message={message} sha256={digest} />
    </section>
  );
}
