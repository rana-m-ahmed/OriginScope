"use client";
import { useEffect, useRef, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
import { api, apiUrl, auth } from "./api";
import { message, unwrap, verifiedDownload } from "./workspace-utils";
import ReportControls from "./report-controls";
import AnalysisView from "./analysis-view";
import ConfirmAction from "./confirm-action";
import SaveToCase from "./save-to-case";
import { useInspection } from "./inspection-session";

type Receipt = components["schemas"]["UploadReceipt"];
export default function Workbench() {
  const { evidence, analysis, setEvidence, setAnalysis } = useInspection();
  const [preview, setPreview] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [deep, setDeep] = useState(false);
  const [retry, setRetry] = useState(0);
  const intent = useRef<{
    file: File;
    token: string;
    uploadKey: string;
    analysisKey: string;
  } | null>(null);
  const analysisKey = useRef("");
  const pending = !!analysis && ["QUEUED", "RUNNING"].includes(analysis.status);
  useEffect(() => {
    if (!evidence) return;
    const controller = new AbortController();
    let url = "";
    async function load() {
      try {
        const response = await fetch(
          `${apiUrl}/v1/evidence/${evidence!.evidence_id}/preview`,
          { headers: auth(evidence!.access_token), signal: controller.signal },
        );
        if (!response.ok)
          throw new Error(
            "Preview unavailable. Your other findings may still be available.",
          );
        const bytes = await response.arrayBuffer();
        const hash = Array.from(
          new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)),
          (n) => n.toString(16).padStart(2, "0"),
        ).join("");
        if (hash !== response.headers.get("X-Artifact-SHA256"))
          throw new Error("The preview failed its integrity check.");
        if (!controller.signal.aborted) {
          url = URL.createObjectURL(new Blob([bytes], { type: "image/jpeg" }));
          setPreview(url);
        }
      } catch (error) {
        if (!controller.signal.aborted) setNotice(message(error));
      }
    }
    void load();
    return () => {
      controller.abort();
      if (url) URL.revokeObjectURL(url);
    };
  }, [evidence]);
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
    if (file.size > 20 * 1024 * 1024) {
      setNotice("Choose an image no larger than 20 MiB.");
      return;
    }
    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setNotice("Choose a JPEG, PNG or still WebP image.");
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
    setPreview(null);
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
        <form onSubmit={upload} className="panel upload-panel">
          <h2>Choose your image</h2>
          <label htmlFor="image">Select an image</label>
          <input
            id="image"
            type="file"
            accept="image/jpeg,image/png,image/webp"
            disabled={busy}
            onChange={(event) => {
              setFile(event.target.files?.[0] ?? null);
              setNotice("");
            }}
            aria-describedby="image-help"
          />
          <p id="image-help" className="muted">
            JPEG, PNG or still WebP ? up to 20 MiB and 30 megapixels
          </p>
          {file && (
            <p className="selected-file">
              {file.name} ?{" "}
              {(file.size / 1024).toLocaleString(undefined, {
                maximumFractionDigits: 1,
              })}{" "}
              KiB
            </p>
          )}
          <fieldset>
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
                  File information, signed history, technical context and model
                  response.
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
                  Add three JPEG and resizing reruns. Images up to 8 megapixels.
                </small>
              </span>
            </label>
          </fieldset>
          <p className="muted">
            Temporary access lasts 24 hours. Internal navigation keeps your
            access in memory. Save to a case before reloading or closing this
            tab.
          </p>
          <button disabled={busy || !file}>
            {busy ? "Uploading and validating?" : "Upload and inspect"}
          </button>
        </form>
      )}
      <p role="status" aria-live="polite" className="notice">
        {notice}
      </p>
      {evidence && (
        <div className="inspection-layout">
          <aside className="panel image-receipt">
            <h2>Your image</h2>
            {preview && (
              <img
                className="preview"
                src={preview}
                alt="Sanitized preview of uploaded evidence"
              />
            )}
            <p>
              {evidence.width} ? {evidence.height} ?{" "}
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
                This removes this image?s temporary access and its analyses and
                reports. Save or download what you need first. Other live
                retention grants can preserve the image for their owners.
              </p>
            </ConfirmAction>
          </aside>
          <section className="panel" aria-label="Analysis">
            {analysis ? (
              <AnalysisView analysis={analysis} />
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
                      setNotice("Analysis export SHA-256 verified.");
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
