"use client";
import { useEffect, useRef, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
import { api, auth } from "./api";
import { message, unwrap, verifiedDownload } from "./workspace-utils";
import ReportControls from "./report-controls";
import { useEvidencePreview } from "./use-evidence-preview";
import AnalysisView from "./analysis-view";
import ConfirmAction from "./confirm-action";
import SaveToCase from "./save-to-case";
import { useInspection } from "./inspection-session";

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
  useEffect(() => {
    if (evidence) return;
    const controller = new AbortController();
    async function loadDetectorStatus() {
      let label = "Detector availability could not be checked.";
      try {
        const { data } = await api.GET("/v1/models", { signal: controller.signal });
        const detector = data?.find((model) => model.model_id === "commfor-224");
        if (detector?.status === "BLOCKED_EXTERNAL_MODEL")
          label = "AI detector unavailable. File and source checks can still run.";
        else if (detector?.status === "QUALIFIED_LOCAL_ASSET")
          label = "AI detector configured. Its response is experimental.";
      } catch {
        // The upload and file checks can proceed independently of the registry.
      }
      if (!controller.signal.aborted) setDetectorStatus(label);
    }
    void loadDetectorStatus();
    return () => controller.abort();
  }, [evidence]);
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
    const error = fileError(file);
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
  async function remove() {
    if (!evidence) return;
    const result = await api.DELETE("/v1/evidence/{evidence_id}", {
      params: { path: { evidence_id: evidence.evidence_id } },
      headers: auth(evidence.access_token),
    });
    if (result.error) throw new Error(message(result.error));
    setEvidence(null);
    setAnalysis(null);

    setFile(null);
    intent.current = null;
    analysisKey.current = "";
    setNotice(
      "Temporary image access and analyses deleted. You can inspect another image.",
    );
  }
  return (
    <>
      <ol className="journey" aria-label="Inspection steps">
        <li aria-current={!evidence ? "step" : undefined}>Choose image</li>
        <li aria-current={pending ? "step" : undefined}>Run checks</li>
        <li aria-current={analysis && !pending ? "step" : undefined}>
          Understand findings
        </li>
        <li>Keep or export</li>
      </ol>
      {!evidence && (
        <div className="workspace-entry">
          <form
            onSubmit={upload}
            className="panel upload-panel"
            aria-busy={busy}
          >
            <h2>Upload your image</h2>
            <p className="detector-availability" aria-live="polite">
              {detectorStatus || "Checking AI detector availability…"}
            </p>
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
              <div className="picker-prompt" aria-hidden="true">
                <span className="picker-frame"><i /></span>
                <span><strong>{file ? "Choose another image" : "Choose an image"}</strong>
                  <small>or drop your file here</small>
                </span>
              </div>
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
            {file && (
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
            <button disabled={busy || !file}>
              {busy ? "Uploading and validating..." : "Upload and inspect"}
            </button>
          </form>
          <aside className="entry-context" aria-labelledby="inspection-context">
            <h2 id="inspection-context">Before you upload</h2>
            <ul>
              <li>
                Choose the earliest available copy. Sharing can remove source
                records.
              </li>
              <li>
                Temporary access lasts 24 hours. Save to a case before
                reloading.
              </li>
              <li>
                The checks can help explain the file and its history. They
                cannot prove its origin.
              </li>
            </ul>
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
            <ConfirmAction
              label="Delete evidence"
              title="Delete this temporary evidence?"
              onConfirm={remove}
            >
              <p>
                This removes temporary access to this image and its analyses and
                reports. Save or download what you need first. Other live
                retention grants can preserve the image for their owners.
              </p>
            </ConfirmAction>
          </aside>
          <section className="panel" aria-label="Analysis">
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
        <ReportControls
          key={analysis.analysis_id}
          analysisId={analysis.analysis_id}
          token={evidence.access_token}
        />
      )}
      {evidence && <SaveToCase key={evidence.evidence_id} receipt={evidence} />}
    </>
  );
}
