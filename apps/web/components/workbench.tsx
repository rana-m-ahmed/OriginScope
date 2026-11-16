"use client";
import { useEffect, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
import { api, apiUrl, auth } from "./api";
import ReportControls from "./report-controls";
import VerdictCard from "./verdict-card";

type Evidence = components["schemas"]["UploadReceipt"];
type Analysis = components["schemas"]["Analysis"];

function errorMessage(error: unknown): string {
  if (error && typeof error === "object" && "message" in error) return String(error.message);
  return "Request failed. Check that the API is running and try again.";
}

export default function Workbench() {
  const [evidence, setEvidence] = useState<Evidence | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [deep, setDeep] = useState(false);

  useEffect(() => {
    if (!evidence) return;
    let url: string | undefined;
    const controller = new AbortController();
    fetch(`${apiUrl}/v1/evidence/${evidence.evidence_id}/preview`, { headers: auth(evidence.access_token), signal: controller.signal })
      .then(async response => { if (!response.ok) throw new Error("Preview unavailable."); return response.blob(); })
      .then(blob => { url = URL.createObjectURL(blob); setPreview(url); })
      .catch(error => { if (error.name !== "AbortError") setNotice(errorMessage(error)); });
    return () => { controller.abort(); if (url) URL.revokeObjectURL(url); };
  }, [evidence]);

  useEffect(() => {
    if (!analysis || !evidence || !["QUEUED", "RUNNING"].includes(analysis.status)) return;
    let stopped = false;
    const timer = setInterval(async () => {
      try {
        const { data, error } = await api.GET("/v1/analyses/{analysis_id}", {
          params: { path: { analysis_id: analysis.analysis_id } }, headers: auth(evidence.access_token),
        });
        if (stopped) return;
        if (error) { setNotice(errorMessage(error)); return; }
        if (data) setAnalysis(data);
      } catch (error) { if (!stopped) setNotice(errorMessage(error)); }
    }, 1200);
    return () => { stopped = true; clearInterval(timer); };
  }, [analysis, evidence]);

  async function start(receipt: Evidence) {
    const { data, error } = await api.POST("/v1/analyses", {
      headers: { ...auth(receipt.access_token), "Idempotency-Key": crypto.randomUUID() },
      body: { evidence_id: receipt.evidence_id, mode: deep ? "deep" : "quick" },
    });
    if (error) throw error;
    if (data) setAnalysis(data);
  }

  async function upload(event: React.FormEvent) {
    event.preventDefault();
    if (!file) return;
    if (file.size > 20 * 1024 * 1024) { setNotice("The upload limit is 20 MiB."); return; }
    setBusy(true); setNotice("");
    try {
      const token = Array.from(crypto.getRandomValues(new Uint8Array(32)), n => n.toString(16).padStart(2, "0")).join("");
      const { data, error } = await api.POST("/v1/evidence", {
        headers: { ...auth(token), "Content-Type": file.type || "application/octet-stream", "Idempotency-Key": crypto.randomUUID() },
        body: file as unknown as string,
        bodySerializer: value => value as unknown as Blob,
      });
      if (error) throw error;
      if (data) { setEvidence(data); await start(data); }
    } catch (error) { setNotice(errorMessage(error)); }
    finally { setBusy(false); }
  }

  async function remove() {
    if (!evidence) return;
    setBusy(true);
    try {
      const { error } = await api.DELETE("/v1/evidence/{evidence_id}", { params: { path: { evidence_id: evidence.evidence_id } }, headers: auth(evidence.access_token) });
      if (error) throw error;
      setEvidence(null); setAnalysis(null); setPreview(null); setFile(null); setNotice("Evidence and analysis access deleted.");
    } catch (error) { setNotice(errorMessage(error)); }
    finally { setBusy(false); }
  }

  async function cancel() {
    if (!analysis || !evidence) return;
    try {
      const { data, error } = await api.POST("/v1/analyses/{analysis_id}/cancel", { params: { path: { analysis_id: analysis.analysis_id } }, headers: auth(evidence.access_token) });
      if (error) throw error;
      if (data) setAnalysis(data);
    } catch (error) { setNotice(errorMessage(error)); }
  }

  async function download() {
    if (!analysis || !evidence) return;
    try {
      const response = await fetch(`${apiUrl}/v1/analyses/${analysis.analysis_id}/export`, { headers: auth(evidence.access_token) });
      if (!response.ok) throw new Error("Export is unavailable.");
      const blob = await response.blob();
      const digest = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", await blob.arrayBuffer())), value => value.toString(16).padStart(2, "0")).join("");
      if (digest !== response.headers.get("X-Artifact-SHA256")) throw new Error("Export checksum verification failed.");
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a"); link.href = url; link.download = "analysis.json"; link.click(); URL.revokeObjectURL(url);
      setNotice(`Export SHA-256 verified: ${digest}`);
    } catch (error) { setNotice(errorMessage(error)); }
  }

  return <>
    <aside className="scope">Each channel reports its own evidence and availability. Metadata is editable, signed credentials have a separate trust policy, and CF-224 is an experimental model signal.</aside>
    {!evidence && <form onSubmit={upload} className="panel"><label htmlFor="image">Select an image</label><input id="image" type="file" accept="image/jpeg,image/png,image/webp" disabled={busy} onChange={event => setFile(event.target.files?.[0] ?? null)} /><p>JPEG, PNG or still WebP · 20 MiB · 30 megapixels</p><label className="check"><input type="checkbox" checked={deep} onChange={event => setDeep(event.target.checked)} disabled={busy} />Add processing sensitivity (3 extra model evaluations; maximum 8 megapixels)</label><p className="muted">Private local storage. Access expires after 24 hours. Keep this tab open to retain access; closing it loses the token. You can delete the evidence below.</p><button disabled={busy || !file}>{busy ? "Accepting image…" : "Upload and inspect"}</button></form>}
    <p role="status" aria-live="polite">{notice || (busy ? "Working…" : "")}</p>
    {evidence && <section className="panel"><h2>Intake receipt</h2>{preview && <img className="preview" src={preview} alt="Sanitized preview of uploaded evidence" />}<dl><dt>Original SHA-256</dt><dd className="hash">{evidence.sha256}</dd><dt>Container</dt><dd>{evidence.media_type} · {evidence.width} × {evidence.height} · {evidence.size.toLocaleString()} bytes</dd><dt>Access expires</dt><dd>{new Date(evidence.expires_at * 1000).toLocaleString()}</dd></dl><button className="secondary" disabled={busy} onClick={remove}>Delete evidence</button>{!analysis && <button onClick={() => start(evidence).catch(error => setNotice(errorMessage(error)))}>Start analysis</button>}</section>}
    {analysis && <section className="panel"><div className="row"><h2>Analysis</h2><strong aria-live="polite">{analysis.status}</strong></div>{["QUEUED", "RUNNING"].includes(analysis.status) && <><p>Waiting for the worker or processing. Start the separate worker if this remains queued.</p><button className="secondary" onClick={cancel}>Cancel analysis</button></>}<ul className="stages">{analysis.stages.map(stage => <li key={stage.name}><span>{stage.name}</span><strong>{stage.status}</strong>{stage.reason_code && <small>{stage.reason_code}</small>}</li>)}</ul><VerdictCard verdict={analysis.assessment.verdict} /><h3>Evidence statements</h3>{analysis.assessment.claims.length === 0 && <p>No completed findings yet.</p>}{analysis.assessment.claims.map(claim => <p key={claim.finding_ids.join()}>{claim.text} <small>Finding: {claim.finding_ids.join(", ")}</small></p>)}{analysis.findings.filter(finding => finding.claim_type === "MODEL_ORIGIN_SIGNAL").map(finding => <div className="scope" key={finding.finding_id}><h3>CF-224 / Experimental signal</h3><p>Raw logit: <strong>{String(finding.value.raw_logit)}</strong><br/>Sigmoid score: <strong>{String(finding.value.sigmoid_score)}</strong></p><p>Higher scores indicate a stronger synthetic-origin model response. This is not the probability that the image is AI generated. No calibrated decision threshold is available.</p><p className="hash"><small>Weights: {String(finding.value.weights_sha256)}</small></p></div>)}{analysis.assessment.limitations.map(text => <p className="muted" key={text}>{text}</p>)}<details><summary>Inspect method records</summary><pre>{JSON.stringify(analysis.findings, null, 2)}</pre></details>{!["QUEUED", "RUNNING"].includes(analysis.status) && <div className="actions"><button onClick={download}>Download analysis JSON</button><button className="secondary" onClick={() => start(evidence!).catch(error => setNotice(errorMessage(error)))}>Create new analysis revision</button></div>}</section>}
    {analysis && evidence && !["QUEUED", "RUNNING"].includes(analysis.status) && <ReportControls key={analysis.analysis_id} analysisId={analysis.analysis_id} token={evidence.access_token} />}
  </>;
}
