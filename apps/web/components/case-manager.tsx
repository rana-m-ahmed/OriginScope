"use client";
import { useEffect, useRef, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
import { api, auth } from "./api";
import { ensure, message, unwrap, verifiedDownload } from "./workspace-utils";
import CaseAnalysis from "./case-analysis";
import BenchmarkManager from "./benchmark-manager";
import CaseImageControls from "./case-image-controls";

type Case = components["schemas"]["CaseInfo"];
type Summary = components["schemas"]["CaseSummary"];
type Note = components["schemas"]["CaseNote"];
type Report = components["schemas"]["ReportInfo"];

export default function CaseManager({ token }: { token: string }) {
  const [items, setItems] = useState<Summary[]>([]); const [selected, setSelected] = useState("");
  const [benchCase, setBenchCase] = useState<Case | null>(null);
  const [title, setTitle] = useState(""); const [busy, setBusy] = useState(false); const [error, setError] = useState("");
  const intent = useRef({ body: "", key: "" });
  async function refresh() { setItems(unwrap(await api.GET("/v1/cases", { headers: auth(token) }))); }
  useEffect(() => { const controller = new AbortController(); api.GET("/v1/cases", { headers: auth(token), signal: controller.signal }).then(r => { if (!controller.signal.aborted) setItems(unwrap(r)); }).catch(e => { if (!controller.signal.aborted) setError(message(e)); }); return () => controller.abort(); }, [token]);
  async function create(event: React.FormEvent) {
    event.preventDefault(); setBusy(true); setError("");
    if (intent.current.body !== title) intent.current = { body: title, key: crypto.randomUUID() };
    try { const value = unwrap(await api.POST("/v1/cases", { headers: { ...auth(token), "Idempotency-Key": intent.current.key }, body: { title, description: "" } })); await refresh(); setSelected(value.case_id); setTitle(""); intent.current = { body: "", key: "" }; }
    catch (e) { setError(message(e)); } finally { setBusy(false); }
  }
  return <><section className="panel"><h2>Cases</h2><form onSubmit={create}><label htmlFor="case-title">New case title</label><input id="case-title" maxLength={160} value={title} onChange={e => setTitle(e.target.value)} required disabled={busy} /><button disabled={busy || !title.trim()}>Create case</button></form><p role="alert">{error}</p><label htmlFor="case-choice">Open a case</label><select id="case-choice" value={selected} onChange={e => setSelected(e.target.value)}><option value="">Choose a case</option>{items.map(item => <option key={item.case_id} value={item.case_id}>{item.title}</option>)}</select><p className="muted">Up to 100 private cases. Deleting a case removes its notes, reports and retention grants; an image remains while another grant or its anonymous lifetime is active.</p></section>{selected && <CaseDetail key={selected} caseId={selected} token={token} onLoaded={setBenchCase} onDeleted={async () => { setSelected(""); setBenchCase(null); await refresh(); }} onChanged={refresh} />}<BenchmarkManager token={token} currentCase={benchCase?.case_id === selected ? benchCase : null} /></>;
}

function CaseDetail({ caseId, token, onDeleted, onChanged, onLoaded }: { caseId: string; token: string; onDeleted: () => Promise<void>; onChanged: () => Promise<void>; onLoaded: (value: Case) => void }) {
  const [data, setData] = useState<Case | null>(null); const [busy, setBusy] = useState(false); const [notice, setNotice] = useState("");
  const [file, setFile] = useState<File | null>(null); const [days, setDays] = useState(1); const [consent, setConsent] = useState(false);
  const [note, setNote] = useState(""); const [noteEvidence, setNoteEvidence] = useState(""); const [deep, setDeep] = useState(false);
  const [runs, setRuns] = useState<components["schemas"]["AnalysisSummary"][]>([]); const [reports, setReports] = useState<Report[]>([]); const [analysisId, setAnalysisId] = useState("");
  const [events, setEvents] = useState<components["schemas"]["CaseEvent"][]>([]);
  const uploadIntent = useRef<{ file: File; token: string; key: string } | null>(null); const noteIntent = useRef({ body: "", key: "" });
  useEffect(() => { if (data) onLoaded(data); }, [data, onLoaded]);
  async function refresh() {
    const results = await Promise.all([api.GET("/v1/cases/{case_id}", { params: { path: { case_id: caseId } }, headers: auth(token) }), api.GET("/v1/cases/{case_id}/analyses", { params: { path: { case_id: caseId } }, headers: auth(token) }), api.GET("/v1/cases/{case_id}/reports", { params: { path: { case_id: caseId } }, headers: auth(token) })]);
    setData(unwrap(results[0])); setRuns(unwrap(results[1])); setReports(unwrap(results[2]));
  }
  useEffect(() => { let disposed = false; api.GET("/v1/cases/{case_id}", { params: { path: { case_id: caseId } }, headers: auth(token) }).then(r => { if (!disposed) setData(unwrap(r)); }).catch(e => { if (!disposed) setNotice(message(e)); }); return () => { disposed = true; }; }, [caseId, token]);
  async function action(work: () => Promise<void>) { setBusy(true); setNotice(""); try { await work(); } catch (e) { setNotice(message(e)); } finally { setBusy(false); } }
  async function attach(event: React.FormEvent) {
    event.preventDefault(); if (!file || !consent || !Number.isInteger(days) || days < 1 || days > 30) return;
    if (file.size > 20 * 1024 * 1024) { setNotice("The image limit is 20 MiB."); return; }
    if (uploadIntent.current?.file !== file) uploadIntent.current = { file, token: Array.from(crypto.getRandomValues(new Uint8Array(32)), n => n.toString(16).padStart(2, "0")).join(""), key: crypto.randomUUID() };
    const intent = uploadIntent.current;
    await action(async () => {
      const receipt = unwrap(await api.POST("/v1/evidence", { headers: { ...auth(intent.token), "Content-Type": file.type || "application/octet-stream", "Idempotency-Key": intent.key }, body: file as unknown as string, bodySerializer: value => value as unknown as Blob }));
      setData(unwrap(await api.POST("/v1/cases/{case_id}/evidence", { params: { path: { case_id: caseId } }, headers: auth(token), body: { evidence_id: receipt.evidence_id, access_token: receipt.access_token, retain_days: days } })));
      uploadIntent.current = null; setFile(null); setConsent(false); setNotice("Image attached with explicit retention."); await onChanged();
    });
  }
  async function addNote(event: React.FormEvent) {
    event.preventDefault(); const body = { text: note, evidence_id: noteEvidence || null }; const signature = JSON.stringify(body);
    if (noteIntent.current.body !== signature) noteIntent.current = { body: signature, key: crypto.randomUUID() };
    await action(async () => { unwrap(await api.POST("/v1/cases/{case_id}/notes", { params: { path: { case_id: caseId } }, headers: { ...auth(token), "Idempotency-Key": noteIntent.current.key }, body })); noteIntent.current = { body: "", key: "" }; setNote(""); await refresh(); });
  }
  if (!data) return <p role="status">{notice || "Loading case…"}</p>;
  return <><section className="panel" aria-label="Selected case"><div className="row"><h2>{data.title}</h2><button className="secondary" disabled={busy} onClick={() => action(refresh)}>Refresh case and history</button></div><p>Case revision {data.version} · {data.evidence.length} live images</p><p role="status">{notice}</p><CaseTitle data={data} token={token} changed={async () => { await refresh(); await onChanged(); }} />
    <form onSubmit={attach}><h3>Attach an image</h3><label htmlFor="case-image">Case image</label><input id="case-image" type="file" accept="image/jpeg,image/png,image/webp" disabled={busy} onChange={e => { setFile(e.target.files?.[0] || null); uploadIntent.current = null; }} /><label htmlFor="retention">Retain for days (1–30)</label><input id="retention" type="number" min={1} max={30} value={days} disabled={busy} onChange={e => setDays(Number(e.target.value))} /><label className="check"><input type="checkbox" checked={consent} disabled={busy} onChange={e => setConsent(e.target.checked)} />I authorize this private case to retain and access the image for the selected period.</label><p className="muted">New uploads also have their separate 24-hour anonymous lifetime. Retention grants allow original download, analysis, report export and logical erasure. If attachment fails, retry in this tab to reuse the upload.</p><button disabled={busy || !file || !consent}>Upload and retain in case</button></form>
    <label className="check"><input type="checkbox" checked={deep} onChange={e => setDeep(e.target.checked)} disabled={busy} />Use Deep processing sensitivity for new analyses (maximum 8 MP)</label>
    {data.evidence.map(image => <article className="evidence-item" key={image.evidence_id}><h3>{image.media_type} · {image.width} × {image.height}</h3><p className="hash">{image.sha256}</p><p>Case access until {new Date(image.retain_until * 1000).toLocaleString()}.</p><CaseImageControls caseId={caseId} evidenceId={image.evidence_id} token={token} changed={refresh} /><div className="actions"><button disabled={busy} onClick={() => action(async () => { const run = unwrap(await api.POST("/v1/analyses", { headers: { ...auth(token), "Idempotency-Key": crypto.randomUUID() }, body: { evidence_id: image.evidence_id, mode: deep ? "deep" : "quick" } })); setAnalysisId(run.analysis_id); await refresh(); })}>Analyze image</button><button className="secondary" disabled={busy} onClick={() => action(async () => { ensure(await api.DELETE("/v1/cases/{case_id}/evidence/{evidence_id}", { params: { path: { case_id: caseId, evidence_id: image.evidence_id } }, headers: auth(token) })); setAnalysisId(""); await refresh(); })}>Detach from case</button><button className="secondary" disabled={busy} onClick={() => action(async () => { ensure(await api.DELETE("/v1/evidence/{evidence_id}", { params: { path: { evidence_id: image.evidence_id } }, headers: auth(token) })); setAnalysisId(""); await refresh(); })}>Erase image and its reports</button></div></article>)}
    <h3>Human notes</h3><form onSubmit={addNote}><label htmlFor="note-scope">Note applies to</label><select id="note-scope" value={noteEvidence} onChange={e => setNoteEvidence(e.target.value)}><option value="">Whole case</option>{data.evidence.map(image => <option key={image.evidence_id} value={image.evidence_id}>{image.evidence_id}</option>)}</select><label htmlFor="case-note">Unverified human note</label><textarea id="case-note" maxLength={4000} value={note} onChange={e => setNote(e.target.value)} required disabled={busy} /><button disabled={busy || !note.trim()}>Add human note</button></form>{data.notes.map(value => <NoteEditor key={value.note_id} note={value} caseId={caseId} token={token} changed={refresh} />)}
    <details><summary>Analysis and report history (latest 100)</summary><button className="secondary" disabled={busy} onClick={() => action(refresh)}>Load history</button><ul>{runs.map(run => <li key={run.analysis_id}><button className="secondary" onClick={() => setAnalysisId(run.analysis_id)}>Open analysis {run.analysis_id.slice(0, 8)}</button> {run.status}</li>)}</ul><ul>{reports.map(report => <li key={report.report_id}>Report revision {report.version}: {report.status} {report.status === "READY" && <button className="secondary" onClick={() => action(async () => { const hash = await verifiedDownload(`/v1/reports/${report.report_id}/pdf`, token, "case-report.pdf"); setNotice(`Report SHA-256 verified: ${hash}`); })}>Download saved PDF</button>}</li>)}</ul></details>
    <details><summary>Case activity</summary><button className="secondary" onClick={() => action(async () => setEvents(unwrap(await api.GET("/v1/cases/{case_id}/events", { params: { path: { case_id: caseId } }, headers: auth(token) }))))}>Load activity</button><ul>{events.map(event => <li key={event.event_id}>{new Date(event.at * 1000).toLocaleString()} · {event.action.replaceAll("_", " ")}</li>)}</ul></details><button className="secondary" disabled={busy} onClick={() => action(async () => { ensure(await api.DELETE("/v1/cases/{case_id}", { params: { path: { case_id: caseId } }, headers: auth(token) })); await onDeleted(); })}>Delete this case</button>
    {analysisId && <CaseAnalysis key={analysisId} analysisId={analysisId} caseId={caseId} token={token} />}</section></>;
}

function CaseTitle({ data, token, changed }: { data: Case; token: string; changed: () => Promise<void> }) {
  const [title, setTitle] = useState(data.title); const [description, setDescription] = useState(data.description); const [baseVersion, setBaseVersion] = useState(data.version); const [notice, setNotice] = useState(""); const [busy, setBusy] = useState(false);
  return <details><summary>Edit case details</summary><form onSubmit={async e => { e.preventDefault(); setBusy(true); try { const updated = unwrap(await api.PATCH("/v1/cases/{case_id}", { params: { path: { case_id: data.case_id } }, headers: auth(token), body: { title, description, expected_version: baseVersion } })); setBaseVersion(updated.version); await changed(); setNotice("Case updated."); } catch (error) { setNotice(message(error)); } finally { setBusy(false); } }}><label htmlFor="edit-title">Case title</label><input id="edit-title" value={title} maxLength={160} required onChange={e => setTitle(e.target.value)} /><label htmlFor="case-description">Case description</label><textarea id="case-description" value={description} maxLength={2000} onChange={e => setDescription(e.target.value)} /><button disabled={busy}>Save case details</button><button className="secondary" type="button" onClick={() => { setTitle(data.title); setDescription(data.description); setBaseVersion(data.version); }}>Load current case details</button><p role="status">{notice}</p></form></details>;
}

function NoteEditor({ note, caseId, token, changed }: { note: Note; caseId: string; token: string; changed: () => Promise<void> }) {
  const [text, setText] = useState(note.text); const [base, setBase] = useState(note.revision); const [history, setHistory] = useState<Note[]>([]); const [notice, setNotice] = useState(""); const [busy, setBusy] = useState(false);
  return <article className="evidence-item"><p>{note.text}</p><small>Human statement · revision {note.revision}</small><details><summary>Revise note or read history</summary><p>Save checks the revision you loaded; concurrent edits are rejected.</p><label htmlFor={`revise-${note.note_id}`}>Revised human note</label><textarea id={`revise-${note.note_id}`} value={text} maxLength={4000} onChange={e => setText(e.target.value)} /><div className="actions"><button disabled={busy || !text.trim()} onClick={async () => { setBusy(true); try { const updated = unwrap(await api.POST("/v1/cases/{case_id}/notes/{note_id}/revisions", { params: { path: { case_id: caseId, note_id: note.note_id } }, headers: auth(token), body: { text, expected_revision: base } })); setBase(updated.revision); await changed(); setNotice("Note revision saved."); } catch (e) { setNotice(message(e)); await changed().catch(() => {}); } finally { setBusy(false); } }}>Save note revision</button><button className="secondary" disabled={busy} onClick={() => { setText(note.text); setBase(note.revision); }}>Load current text</button><button className="secondary" disabled={busy} onClick={async () => { try { setHistory(unwrap(await api.GET("/v1/cases/{case_id}/notes/{note_id}/history", { params: { path: { case_id: caseId, note_id: note.note_id } }, headers: auth(token) }))); } catch (e) { setNotice(message(e)); } }}>Read revision history</button></div><p role="status">{notice}</p><ol>{history.map(item => <li key={item.revision}>Revision {item.revision}: {item.text}</li>)}</ol></details></article>;
}
