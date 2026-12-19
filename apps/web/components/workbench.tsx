"use client";
import { useEffect, useRef, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
import { api, auth } from "./api";
import { message, unwrap, verifiedDownload } from "./workspace-utils";
import ReportControls from "./report-controls";
import { useEvidencePreview } from "./use-evidence-preview";
import AnalysisView from "./analysis-view";
import ConfirmAction from "./confirm-action";
import { useInspection } from "./inspection-session";
import Icon from "./icons";

const scope = {
  quick: {
    examines: [
      "File fingerprint, type and dimensions",
      "Signed history (Content Credentials) and signer trust",
      "Editable camera, software and AI tags",
      "AI generator traces in metadata",
      "Pixel detail and paired AI detectors when available",
    ],
  },
  deep: {
    examines: [
      "Everything in Quick Check",
      "JPEG coefficient and grid measurements",
      "Repeated-region correspondence",
      "Detector responses on resized and recompressed copies",
    ],
  },
};
const limits = [
  "Whether the depicted event happened",
  "That a low detector score means a camera photo",
  "Who made the image when no signed record exists",
];

type Receipt = components["schemas"]["UploadReceipt"];
function fileError(file: File) {
  if (file.size > 20 * 1024 * 1024)
    return "Choose an image no larger than 20 MiB.";
  if (!["image/jpeg", "image/png", "image/webp"].includes(file.type))
    return "Choose a JPEG, PNG or still WebP image.";
  return "";
}
export default function Workbench() {
  const {
    evidence,
    analysis,
    setEvidence,
    setAnalysis,
    file,
    setFile,
    deep,
    setDeep,
    busy,
    setBusy,
    intent,
    analysisKey,
  } = useInspection();
  const preview = useEvidencePreview(evidence?.evidence_id, evidence?.access_token, evidence?.preview_sha256);
  const [notice, setNotice] = useState("");
  const [retry, setRetry] = useState(0);
  const [dragging, setDragging] = useState(false);
  const [detectorStatus, setDetectorStatus] = useState("");
  const [reportStatus, setReportStatus] = useState<string>("");
  const [localPreview, setLocalPreview] = useState<{ url: string; width: number; height: number } | null>(null);
  useEffect(() => {
    setReportStatus("");
  }, [analysis?.analysis_id]);
  useEffect(() => {
    if (!file) {
      setLocalPreview(null);
      return;
    }
    const url = URL.createObjectURL(file);
    let live = true;
    const probe = new Image();
    probe.onload = () => live && setLocalPreview({ url, width: probe.naturalWidth, height: probe.naturalHeight });
    probe.onerror = () => live && setLocalPreview({ url, width: 0, height: 0 });
    probe.src = url;
    return () => {
      live = false;
      URL.revokeObjectURL(url);
    };
  }, [file]);
  useEffect(() => {
    if (evidence) return;
    const controller = new AbortController();
    async function loadDetectorStatus() {
      let label = "Detector availability could not be checked.";
      try {
        const { data } = await api.GET("/v1/models", { signal: controller.signal });
        const primary = data?.find((model) => model.model_id === "cf-224");
        const secondary = data?.find((model) => model.model_id === "fvt-639");
        const pOk = primary?.status === "QUALIFIED_LOCAL_ASSET";
        const sOk = secondary?.status === "QUALIFIED_LOCAL_ASSET";
        if (pOk && sOk)
          label = "Dual detectors ready: CF-224 & FVT-639. Responses are experimental.";
        else if (pOk)
          label = "CF-224 configured (FVT-639 unavailable). Response is experimental.";
        else if (sOk)
          label = "FVT-639 configured (CF-224 unavailable). Response is experimental.";
        else if (primary?.status === "BLOCKED_EXTERNAL_MODEL" || secondary?.status === "BLOCKED_EXTERNAL_MODEL")
          label = "Detectors unavailable. File and source checks can still run.";
      } catch {
        // The upload and file checks can proceed independently of the registry.
      }
      if (!controller.signal.aborted) setDetectorStatus(label);
    }
    void loadDetectorStatus();
    return () => controller.abort();
  }, [evidence]);
  const dimensionError = localPreview && localPreview.width > 0 && localPreview.height > 0
    ? localPreview.width > 16000 || localPreview.height > 16000 || localPreview.width * localPreview.height > 30_000_000
      ? "Choose an image within 30 megapixels and 16,000 pixels on each side."
      : deep && localPreview.width * localPreview.height > 8_000_000
        ? "Deep inspection supports up to 8 megapixels. Choose Quick Check for this image."
        : ""
    : "";
  const picker = useRef<HTMLInputElement>(null);
  useEffect(() => {
    if (!picker.current) return;
    if (!file) {
      picker.current.value = "";
      return;
    }
    const selection = new DataTransfer();
    selection.items.add(file);
    picker.current.files = selection.files;
  }, [file]);
  function selectFile(files: File[]) {
    if (busy) return;
    const error =
      files.length > 1
        ? "Choose one image at a time."
        : files[0]
          ? fileError(files[0])
          : "";
    setNotice(error);
    setFile(error ? null : (files[0] ?? null));
  }
  const pending = !!analysis && ["QUEUED", "RUNNING"].includes(analysis.status);
  useEffect(() => {
    if (!evidence) return;
    function warn(event: BeforeUnloadEvent) {
      event.preventDefault();
    }
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [evidence]);
  useEffect(() => {
    if (!analysis || !evidence || !pending) return;
    const id = analysis.analysis_id;
    const token = evidence.access_token;
    const controller = new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    async function poll() {
      try {
        const value = unwrap(
          await api.GET("/v1/analyses/{analysis_id}", {
            params: { path: { analysis_id: id } },
            headers: auth(token),
            signal: controller.signal,
          }),
        );
        if (controller.signal.aborted) return;
        setAnalysis(value);
        if (["QUEUED", "RUNNING"].includes(value.status))
          timer = setTimeout(poll, 1400);
      } catch (error) {
        if (!controller.signal.aborted) setNotice(message(error));
      }
    }
    void poll();
    return () => {
      controller.abort();
      clearTimeout(timer);
    };
  }, [
    analysis?.analysis_id,
    pending,
    evidence?.access_token,
    retry,
    setAnalysis,
  ]);
  async function start(receipt: Receipt, newRevision = false) {
    if (newRevision || !analysisKey.current)
      analysisKey.current = crypto.randomUUID();
    const value = unwrap(
      await api.POST("/v1/analyses", {
        headers: {
          ...auth(receipt.access_token),
          "Idempotency-Key": analysisKey.current,
        },
        body: {
          evidence_id: receipt.evidence_id,
          mode: deep ? "deep" : "quick",
        },
      }),
    );
    setAnalysis(value);
  }
  async function upload(event: React.FormEvent) {
    event.preventDefault();
    if (!file) return;
    const error = fileError(file) || dimensionError;
    if (error) {
      setNotice(error);
      return;
    }
    if (intent.current?.file !== file)
      intent.current = {
        file,
        token: Array.from(crypto.getRandomValues(new Uint8Array(32)), (n) =>
          n.toString(16).padStart(2, "0"),
        ).join(""),
        uploadKey: crypto.randomUUID(),
        analysisKey: crypto.randomUUID(),
      };
    const current = intent.current;
    setBusy(true);
    setNotice("");
    try {
      const value = unwrap(
        await api.POST("/v1/evidence", {
          headers: {
            ...auth(current.token),
            "Content-Type": file.type,
            "Idempotency-Key": current.uploadKey,
          },
          body: file as unknown as string,
          bodySerializer: (value) => value as unknown as Blob,
        }),
      );
      setEvidence(value);
      analysisKey.current = current.analysisKey;
      await start(value);
    } catch (error) {
      setNotice(message(error) + " You can retry here with the same image.");
    } finally {
      setBusy(false);
    }
  }
  function startAnother() {
    setEvidence(null);
    setAnalysis(null);
    setReportStatus("");
    window.dispatchEvent(new Event("inspection-reset"));
    setFile(null);
    intent.current = null;
    analysisKey.current = "";
    setNotice(
      "Ready for a new image. Previous temporary inspection data stays until it expires or is deleted.",
    );
  }
  async function remove() {
    if (!evidence) return;
    const result = await api.DELETE("/v1/evidence/{evidence_id}", {
      params: { path: { evidence_id: evidence.evidence_id } },
      headers: auth(evidence.access_token),
    });
    if (result.error) throw new Error(message(result.error));
    setEvidence(null);
    setAnalysis(null);
    setReportStatus("");
    window.dispatchEvent(new Event("inspection-reset"));

    setFile(null);
    intent.current = null;
    analysisKey.current = "";
    setNotice(
      "Temporary image access and analyses deleted. You can inspect another image.",
    );
  }
  const reportActive = ["QUEUED", "RUNNING", "READY"].includes(reportStatus);
  const reportReady = reportStatus === "READY";
  return (
    <>
      {evidence && (
        <div className="inspection-context-bar">
          <div>
            <strong>Temporary inspection</strong>
            <span>{file?.name || "Uploaded image"} · {deep ? "Deep inspection" : "Quick Check"}</span>
            {analysis && !pending && analysis.assessment.origin_summary && (
              <p className="inspection-mobile-result"><span>Assessment</span> <strong>{analysis.assessment.origin_summary.title}</strong></p>
            )}
          </div>
          <nav aria-label="Inspection actions">
            {analysis && !pending && (
              <>
                <a href="#inspection-result">Findings</a>
                <a href="#inspection-report" onClick={() => setReportStatus((prev) => prev || "VIEWING")}>Report</a>
              </>
            )}
            <button type="button" className="secondary" onClick={startAnother}>
              Inspect another image
            </button>
          </nav>
        </div>
      )}
      <ol className="journey" aria-label="Inspection steps">
        {[
          ["Choose image", !evidence, !!evidence],
          ["Run checks", !!evidence && (!analysis || pending), !!analysis && !pending],
          ["Understand findings", !!analysis && !pending && !reportActive && reportStatus !== "VIEWING", !!analysis && !pending && (reportActive || reportStatus === "VIEWING")],
          ["Export report", !!analysis && !pending && (reportActive || reportStatus === "VIEWING") && !reportReady, !!analysis && !pending && reportReady],
        ].map(([label, current, done], index) => (
          <li key={String(label)} aria-current={current ? "step" : undefined} data-done={done ? "true" : undefined}>
            <span className="journey-index" aria-hidden="true">
              {done ? <Icon name="check" size={14} /> : index + 1}
            </span>
            {label}
            {done ? <span className="sr-only"> (done)</span> : null}
          </li>
        ))}
      </ol>
      {!evidence && (
        <div className="workspace-entry">
          <form
            onSubmit={upload}
            className="panel upload-panel"
            aria-busy={busy}
          >
            <div className="panel-title-row">
              <h2>Choose your image</h2>
            </div>
            <div
              className={`upload-dropzone${dragging ? " is-dragging" : ""}`}
              onDragOver={(event) => {
                event.preventDefault();
                event.dataTransfer.dropEffect = busy ? "none" : "copy";
                if (!busy) setDragging(true);
              }}
              onDragLeave={(event) => {
                if (
                  !event.currentTarget.contains(
                    event.relatedTarget as Node | null,
                  )
                )
                  setDragging(false);
              }}
              onDrop={(event) => {
                event.preventDefault();
                setDragging(false);
                if (!busy) selectFile(Array.from(event.dataTransfer.files));
              }}
            >
              {localPreview && file ? (
                <div className="picker-selected" aria-live="polite">
                  <img src={localPreview.url} alt="" />
                  <span>
                    <strong className="selected-file">{file.name}</strong>
                    <small>
                      {localPreview.width ? `${localPreview.width} × ${localPreview.height} px · ` : ""}
                      {(file.size / 1024).toLocaleString(undefined, { maximumFractionDigits: 1 })} KiB ·{" "}
                      {file.type.replace("image/", "").toUpperCase()}
                    </small>
                    <small className="picker-change">Choose another image or drop a replacement</small>
                  </span>
                </div>
              ) : (
                <div className="picker-prompt" aria-hidden="true">
                  <span className="picker-icon">
                    <Icon name="upload" size={22} />
                  </span>
                  <span>
                    <strong>{file ? "Choose another image" : "Choose an image"}</strong>
                    <small>or drop your file here</small>
                  </span>
                </div>
              )}
              <label htmlFor="image" className="sr-only">
                Select an image
              </label>
              <input
                ref={picker}
                id="image"
                type="file"
                accept="image/jpeg,image/png,image/webp"
                disabled={busy}
                onChange={(event) => {
                  selectFile(Array.from(event.target.files ?? []));
                }}
                aria-describedby="image-help"
              />
            </div>
            <p id="image-help" className="muted">
              JPEG, PNG or still WebP. Up to 20 MiB and 30 megapixels.
            </p>
            {file && !localPreview && (
              <p className="selected-file">
                {file.name} &middot;{" "}
                {(file.size / 1024).toLocaleString(undefined, {
                  maximumFractionDigits: 1,
                })}{" "}
                KiB
              </p>
            )}
            <fieldset className="upload-options">
              <legend>Inspection depth</legend>
              <label className="choice">
                <input
                  type="radio"
                  name="depth"
                  checked={!deep}
                  onChange={() => setDeep(false)}
                  disabled={busy}
                />
                <span>
                  <strong>Quick Check</strong>
                  <small>
                    File details, signed history and a detector response when
                    available.
                  </small>
                </span>
              </label>
              <label className="choice">
                <input
                  type="radio"
                  name="depth"
                  checked={deep}
                  onChange={() => setDeep(true)}
                  disabled={busy}
                />
                <span>
                  <strong>Deep inspection</strong>
                  <small>
                    Explore JPEG coefficients and repeated regions. Compare detector responses when it is available. Up to 8 megapixels.
                  </small>
                </span>
              </label>
            </fieldset>
            {dimensionError && <p className="notice" role="alert">{dimensionError}</p>}
            <button className="button-lg" disabled={busy || !file || !!dimensionError}>
              {busy ? <span className="spinner" aria-hidden="true" /> : <Icon name="arrow" size={18} />}
              {busy ? "Uploading and validating..." : "Upload and inspect"}
            </button>
          </form>
          <aside className="entry-context" aria-labelledby="inspection-context">
            <p className="detector-availability" aria-live="polite">
              <Icon name="detector" size={18} />
              {detectorStatus || "Checking AI detector availability…"}
            </p>
            <h2 id="inspection-context">{deep ? "Deep inspection examines" : "Quick Check examines"}</h2>
            <ul className="scope-list">
              {scope[deep ? "deep" : "quick"].examines.map((item) => (
                <li key={item}>
                  <Icon name="check" size={16} />
                  {item}
                </li>
              ))}
            </ul>
            <details className="inspection-limits"><summary>What the checks cannot establish</summary>
            <ul className="scope-list scope-limits">
              {limits.map((item) => (
                <li key={item}>
                  <Icon name="minus" size={16} />
                  {item}
                </li>
              ))}
            </ul>
            </details>
            <h3>Before you upload</h3>
            <p>
              Choose the earliest available copy, because sharing can remove source records. Temporary access lasts 24
              hours; download the report or JSON before reloading.
            </p>
          </aside>
        </div>
      )}
      <p role="status" aria-live="polite" className="notice">
        {notice}
      </p>
      {evidence && (
        <div className="inspection-layout">
          <aside className="panel image-receipt">
            <h2>Your image</h2>
            {preview?.error && <p role="status">{preview.error}</p>}
            {preview?.url && (
              <img
                className="preview"
                src={preview.url}
                alt="Sanitized preview of uploaded evidence"
              />
            )}
            <p>
              {evidence.width} &times; {evidence.height} &middot;{" "}
              {evidence.media_type.replace("image/", "").toUpperCase()}
            </p>
            <p className="muted">
              Temporary access until{" "}
              {new Date(evidence.expires_at * 1000).toLocaleString()}
            </p>
            <details>
              <summary>File fingerprint and receipt</summary>
              <dl>
                <dt>Original SHA-256</dt>
                <dd className="hash">{evidence.sha256}</dd>
                <dt>File size</dt>
                <dd>{evidence.size.toLocaleString()} bytes</dd>
              </dl>
            </details>
            <div className="actions">
              <button type="button" className="secondary" onClick={startAnother}>
                Inspect another image
              </button>
              <ConfirmAction
                label="Delete evidence"
                title="Delete this temporary evidence?"
                onConfirm={remove}
              >
                <p>
                  This removes temporary access to this image and its analyses and
                  reports. Save or download what you need first.
                </p>
              </ConfirmAction>
            </div>
          </aside>
          <section className="panel analysis-surface" id="inspection-result" aria-label="Analysis">
            {analysis ? (
              <AnalysisView analysis={analysis} preview={analysis.evidence_id === evidence.evidence_id && analysis.original_sha256 === evidence.sha256 ? preview?.url : undefined} />
            ) : (
              <>
                <h2>Your image is ready for inspection</h2>
                <p>
                  The upload succeeded. Retry the analysis request to continue.
                </p>
                <button
                  onClick={() =>
                    start(evidence).catch((error) => setNotice(message(error)))
                  }
                >
                  Start analysis
                </button>
              </>
            )}
            {pending && (
              <button
                className="secondary"
                onClick={async () => {
                  try {
                    setAnalysis(
                      unwrap(
                        await api.POST("/v1/analyses/{analysis_id}/cancel", {
                          params: {
                            path: { analysis_id: analysis!.analysis_id },
                          },
                          headers: auth(evidence.access_token),
                        }),
                      ),
                    );
                  } catch (error) {
                    setNotice(message(error));
                  }
                }}
              >
                Cancel analysis
              </button>
            )}
            {analysis && !pending && (
              <div className="actions">
                <button
                  className="secondary"
                  onClick={async () => {
                    try {
                      await verifiedDownload(
                        `/v1/analyses/${analysis.analysis_id}/export`,
                        evidence.access_token,
                        "analysis.json",
                      );
                      setNotice("Analysis downloaded and verified.");
                    } catch (error) {
                      setNotice(message(error));
                    }
                  }}
                >
                  Download analysis JSON
                </button>
                <button
                  className="secondary"
                  onClick={() =>
                    start(evidence, true).catch((error) =>
                      setNotice(message(error)),
                    )
                  }
                >
                  Create new analysis revision
                </button>
              </div>
            )}
            {notice && pending && (
              <button
                className="secondary"
                onClick={() => {
                  setNotice("");
                  setRetry((value) => value + 1);
                }}
              >
                Retry connection
              </button>
            )}
          </section>
        </div>
      )}
      {analysis && evidence && !pending && (
        <div className="inspection-destination" id="inspection-report">
          <ReportControls key={analysis.analysis_id} analysisId={analysis.analysis_id} token={evidence.access_token} onStatusChange={setReportStatus} />
        </div>
      )}
    </>
  );
}
