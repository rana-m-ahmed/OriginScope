"use client";
import { useEffect, useRef, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
import { api, auth } from "./api";
import { attachToCase, ensure, message, unwrap, verifiedDownload, type AttachmentIntent } from "./workspace-utils";
import CaseAnalysis from "./case-analysis";
import BenchmarkManager from "./benchmark-manager";
import CaseImageControls from "./case-image-controls";
import Icon from "./icons";
import ConfirmAction from "./confirm-action";
import DownloadFeedback from "./download-feedback";
import { OpenReport } from "./report-access";
import { useWorkspaceSession } from "./workspace-session";

type Case = components["schemas"]["CaseInfo"];
type Summary = components["schemas"]["CaseSummary"];
type Note = components["schemas"]["CaseNote"];
type Report = components["schemas"]["ReportInfo"];
const readable: Record<string, string> = {
  QUEUED: "Waiting",
  RUNNING: "In progress",
  COMPLETED: "Complete",
  PARTIAL: "Partially complete",
  FAILED: "Failed",
  CANCELLED: "Cancelled",
  READY: "Ready",
};
const when = (seconds: number) =>
  new Date(seconds * 1000).toLocaleString([], { dateStyle: "medium", timeStyle: "short" });

export default function CaseManager({
  token,
  mode = "cases",
}: {
  token: string;
  mode?: "cases" | "benchmarks";
}) {
  const [search, setSearch] = useState("");
  const [pickerOpen, setPickerOpen] = useState(false);
  const pickerButton = useRef<HTMLButtonElement>(null);
  function choose(id: string) {
    setSelected(id);
    setPickerOpen(false);
    if (id && matchMedia("(max-width: 900px)").matches)
      requestAnimationFrame(() => pickerButton.current?.focus());
    const url = new URL(window.location.href);
    if (id) url.searchParams.set("case", id);
    else url.searchParams.delete("case");
    window.history.pushState({}, "", url);
  }
  useEffect(() => {
    function restore() {
      setSelected(
        new URLSearchParams(window.location.search).get("case") || "",
      );
    }
    restore();
    window.addEventListener("popstate", restore);
    return () => window.removeEventListener("popstate", restore);
  }, []);

  const [items, setItems] = useState<Summary[]>([]);
  const [selected, setSelected] = useState("");
  const [benchCase, setBenchCase] = useState<Case | null>(null);
  const [title, setTitle] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const intent = useRef({ body: "", key: "" });
  useEffect(() => {
    if (mode !== "benchmarks" || !selected) {
      setBenchCase(null);
      return;
    }
    const controller = new AbortController();
    api
      .GET("/v1/cases/{case_id}", {
        params: { path: { case_id: selected } },
        headers: auth(token),
        signal: controller.signal,
      })
      .then((result) => {
        if (!controller.signal.aborted) setBenchCase(unwrap(result));
      })
      .catch((error) => {
        if (!controller.signal.aborted) setError(message(error));
      });
    return () => controller.abort();
  }, [mode, selected, token]);
  async function refresh() {
    setItems(unwrap(await api.GET("/v1/cases", { headers: auth(token) })));
  }
  useEffect(() => {
    const controller = new AbortController();
    api
      .GET("/v1/cases", { headers: auth(token), signal: controller.signal })
      .then((r) => {
        if (!controller.signal.aborted) setItems(unwrap(r));
      })
      .catch((e) => {
        if (!controller.signal.aborted) setError(message(e));
      });
    return () => controller.abort();
  }, [token]);
  async function create(event: React.FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    if (intent.current.body !== title)
      intent.current = { body: title, key: crypto.randomUUID() };
    try {
      const value = unwrap(
        await api.POST("/v1/cases", {
          headers: { ...auth(token), "Idempotency-Key": intent.current.key },
          body: { title, description: "" },
        }),
      );
      await refresh();
      choose(value.case_id);
      setTitle("");
      intent.current = { body: "", key: "" };
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      {mode === "benchmarks" ? (
        <div className="benchmark-layout">
          <section className="panel">
            <h2>Choose case evidence</h2>
            <p>
              Select a case to register its images as a performance dataset, or
              import an existing dataset manifest below.
            </p>
            <label htmlFor="case-choice">Open a case</label>
            <select
              id="case-choice"
              value={selected}
              onChange={(event) => choose(event.target.value)}
            >
              <option value="">Choose a case</option>
              {items.map((item) => (
                <option key={item.case_id} value={item.case_id}>
                  {item.title}
                </option>
              ))}
            </select>
            <p role="alert">{error}</p>
          </section>
          <BenchmarkManager token={token} currentCase={benchCase?.case_id === selected ? benchCase : null} />
        </div>
      ) : (
        <div className="case-layout">
          <aside
            className={`panel case-sidebar${selected ? " has-selection" : ""}${pickerOpen ? " is-open" : ""}`}
          >
            <button
              ref={pickerButton}
              className="secondary case-picker-toggle"
              type="button"
              aria-expanded={pickerOpen || !selected}
              aria-controls="case-picker-content"
              onClick={() => setPickerOpen(!pickerOpen)}
            >
              Choose or create a case
            </button>
            <div id="case-picker-content" className="case-picker-content">
              <h2>Cases</h2>
              <label htmlFor="case-search">Search cases</label>
              <input
                id="case-search"
                type="search"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
              />
              <ul className="case-list">
                {items
                  .filter((item) =>
                    item.title.toLowerCase().includes(search.toLowerCase()),
                  )
                  .map((item) => (
                    <li key={item.case_id}>
                      <button
                        className="case-link"
                        aria-current={
                          selected === item.case_id ? "page" : undefined
                        }
                        onClick={() => choose(item.case_id)}
                      >
                        {item.title}
                        <small>
                          Updated{" "}
                          {new Date(
                            item.updated_at * 1000,
                          ).toLocaleDateString()}
                        </small>
                      </button>
                    </li>
                  ))}
              </ul>
              {search &&
                !items.some((item) =>
                  item.title.toLowerCase().includes(search.toLowerCase()),
                ) && <p>No cases match your search.</p>}
              <form onSubmit={create}>
                <h3>Create a case</h3>
                <label htmlFor="case-title">New case title</label>
                <input
                  id="case-title"
                  maxLength={160}
                  value={title}
                  onChange={(event) => setTitle(event.target.value)}
                  required
                  disabled={busy}
                />
                <button disabled={busy || !title.trim()}>Create case</button>
              </form>
              <p role="alert">{error}</p>
            </div>
          </aside>
          <div>
            {selected ? (
              <CaseDetail
                key={selected}
                caseId={selected}
                token={token}
                onLoaded={setBenchCase}
                onDeleted={async () => {
                  choose("");
                  setBenchCase(null);
                  await refresh();
                }}
                onChanged={refresh}
              />
            ) : (
              <section className="panel empty-state">
                <Icon name="cases" size={32} />
                <h2>Open or create a case</h2>
                <p>
                  Create a case to keep images, reviewer notes and report
                  revisions together. Select an existing case to continue.
                </p>
                <button type="button" className="secondary" onClick={() => {
                  setPickerOpen(true);
                  requestAnimationFrame(() => document.getElementById("case-title")?.focus());
                }}>Name a new case</button>
              </section>
            )}
          </div>
        </div>
      )}
    </>
  );
}

function CaseDetail({
  caseId,
  token,
  onDeleted,
  onChanged,
  onLoaded,
}: {
  caseId: string;
  token: string;
  onDeleted: () => Promise<void>;
  onChanged: () => Promise<void>;
  onLoaded: (value: Case) => void;
}) {
  const { session } = useWorkspaceSession();
  const maxRetainDays = session?.kind === "TEMPORARY" ? 1 : 30;
  const [data, setData] = useState<Case | null>(null);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [digest, setDigest] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const fileInput = useRef<HTMLInputElement>(null);
  const [showAttach, setShowAttach] = useState(true);
  const [days, setDays] = useState(1);
  const [consent, setConsent] = useState(false);
  const [note, setNote] = useState("");
  const [noteEvidence, setNoteEvidence] = useState("");
  const [deep, setDeep] = useState(false);
  const [runs, setRuns] = useState<components["schemas"]["AnalysisSummary"][]>(
    [],
  );
  const [reports, setReports] = useState<Report[]>([]);
  const [analysisId, setAnalysisId] = useState("");
  const [view, setView] = useState("images");
  const [events, setEvents] = useState<components["schemas"]["CaseEvent"][]>(
    [],
  );
  const uploadIntent = useRef<{
    file: File;
    token: string;
    key: string;
  } | null>(null);
  const noteIntent = useRef({ body: "", key: "" });
  const attachmentIntent = useRef<AttachmentIntent>(null);
  const analysisIntent = useRef({ signature: "", key: "" });
  useEffect(() => {
    if (data) onLoaded(data);
  }, [data, onLoaded]);
  useEffect(() => {
    if (data?.evidence.length) setShowAttach(false);
    else setShowAttach(true);
  }, [data?.evidence.length]);
  async function refresh() {
    const results = await Promise.all([
      api.GET("/v1/cases/{case_id}", {
        params: { path: { case_id: caseId } },
        headers: auth(token),
      }),
      api.GET("/v1/cases/{case_id}/analyses", {
        params: { path: { case_id: caseId } },
        headers: auth(token),
      }),
      api.GET("/v1/cases/{case_id}/reports", {
        params: { path: { case_id: caseId } },
        headers: auth(token),
      }),
    ]);
    setData(unwrap(results[0]));
    setRuns(unwrap(results[1]));
    setReports(unwrap(results[2]));
  }
  useEffect(() => {
    let disposed = false;
    api
      .GET("/v1/cases/{case_id}", {
        params: { path: { case_id: caseId } },
        headers: auth(token),
      })
      .then((r) => {
        if (!disposed) {
          setData(unwrap(r));
          void refresh().catch((error) => setNotice(message(error)));
        }
      })
      .catch((e) => {
        if (!disposed) setNotice(message(e));
      });
    return () => {
      disposed = true;
    };
  }, [caseId, token]);
  async function action(work: () => Promise<void>) {
    setBusy(true);
    setNotice("");
    setDigest("");
    try {
      await work();
    } catch (e) {
      setNotice(message(e));
    } finally {
      setBusy(false);
    }
  }
  async function attach(event: React.FormEvent) {
    event.preventDefault();
    if (
      !file ||
      !consent ||
      !Number.isInteger(days) ||
      days < 1 ||
      days > maxRetainDays
    )
      return;
    if (file.size > 20 * 1024 * 1024) {
      setNotice("The image limit is 20 MiB.");
      return;
    }
    if (uploadIntent.current?.file !== file)
      uploadIntent.current = {
        file,
        token: Array.from(crypto.getRandomValues(new Uint8Array(32)), (n) =>
          n.toString(16).padStart(2, "0"),
        ).join(""),
        key: crypto.randomUUID(),
      };
    const intent = uploadIntent.current;
    await action(async () => {
      const receipt = unwrap(
        await api.POST("/v1/evidence", {
          headers: {
            ...auth(intent.token),
            "Content-Type": file.type || "application/octet-stream",
            "Idempotency-Key": intent.key,
          },
          body: file as unknown as string,
          bodySerializer: (value) => value as unknown as Blob,
        }),
      );
      setData(await attachToCase(attachmentIntent, caseId, {
        evidence_id: receipt.evidence_id,
        access_token: receipt.access_token,
        retain_days: days,
      }, token));
      uploadIntent.current = null;
      setFile(null);
      if (fileInput.current) fileInput.current.value = "";
      setConsent(false);
      setNotice("Image attached with explicit retention.");
      await onChanged();
    });
  }
  async function addNote(event: React.FormEvent) {
    event.preventDefault();
    const body = { text: note, evidence_id: noteEvidence || null };
    const signature = JSON.stringify(body);
    if (noteIntent.current.body !== signature)
      noteIntent.current = { body: signature, key: crypto.randomUUID() };
    await action(async () => {
      unwrap(
        await api.POST("/v1/cases/{case_id}/notes", {
          params: { path: { case_id: caseId } },
          headers: {
            ...auth(token),
            "Idempotency-Key": noteIntent.current.key,
          },
          body,
        }),
      );
      noteIntent.current = { body: "", key: "" };
      setNote("");
      await refresh();
    });
  }
  if (!data) return <p role="status">{notice || "Loading case…"}</p>;
  return (
    <>
      <section className="panel" aria-label="Selected case">
        <div className="row">
          <h2>{data.title}</h2>
          <button
            className="secondary"
            disabled={busy}
            onClick={() => action(refresh)}
          >
            Refresh case and history
          </button>
        </div>
        <p className="case-meta">
          {data.evidence.length} {data.evidence.length === 1 ? "image" : "images"} · {data.notes.length}{" "}
          {data.notes.length === 1 ? "note" : "notes"} · {runs.length} recent analyses · {reports.filter(report => report.status === "READY").length} ready reports · revision {data.version}
        </p>
        <DownloadFeedback message={notice} sha256={digest} />
        <nav className="section-nav" aria-label="Case sections">
          {[
            ["images", "Images"],
            ["notes", "Notes"],
            ["history", "History"],
            ["settings", "Case settings"],
          ].map(([id, label]) => (
            <button
              type="button"
              className="segment"
              key={id}
              aria-pressed={view === id}
              onClick={() => setView(id)}
            >
              {label}
            </button>
          ))}
        </nav>
        {view === "settings" && (
          <CaseTitle
            data={data}
            token={token}
            changed={async () => {
              await refresh();
              await onChanged();
            }}
          />
        )}
        <section hidden={view !== "images"} aria-label="Case images">
          <details className="case-attach" open={showAttach} onToggle={event => setShowAttach(event.currentTarget.open)}>
            <summary>{data.evidence.length ? "Attach another image" : "Attach an image"}</summary>
          <form onSubmit={attach}>
            <label htmlFor="case-image">Case image</label>
            <input
              id="case-image"
              ref={fileInput}
              type="file"
              accept="image/jpeg,image/png,image/webp"
              disabled={busy}
              onChange={(e) => {
                setFile(e.target.files?.[0] || null);
                uploadIntent.current = null;
              }}
            />
            <label htmlFor="retention">
              {session?.kind === "TEMPORARY"
                ? "Retain for days (up to 1)"
                : "Retain for days (1–30)"}
            </label>
            <input
              id="retention"
              type="number"
              min={1}
              max={maxRetainDays}
              value={days}
              disabled={busy}
              onChange={(e) => setDays(Number(e.target.value))}
            />
            <label className="check">
              <input
                type="checkbox"
                checked={consent}
                disabled={busy}
                onChange={(e) => setConsent(e.target.checked)}
              />
              I authorize this private case to retain and access the image for
              the selected period.
            </label>
            <p className="muted">
              New uploads also have their separate 24-hour anonymous lifetime.
              Retention grants allow original download, analysis, report export
              and logical erasure. If attachment fails, retry in this tab to
              reuse the upload.
            </p>
            <button disabled={busy || !file || !consent}>
              Upload and retain in case
            </button>
          </form>
          </details>
          <label className="check">
            <input
              type="checkbox"
              checked={deep}
              onChange={(e) => setDeep(e.target.checked)}
              disabled={busy}
            />
            Deep inspection for new analyses (maximum 8 MP)
          </label>
          {data.evidence.length > 0 && <h3 className="list-title">Images in this case</h3>}
          {data.evidence.map((image, index) => {
            const latest = runs.filter(run => run.evidence_id === image.evidence_id)
              .sort((a, b) => b.created_at - a.created_at)[0];
            return (
            <article className="evidence-item" key={image.evidence_id}>
              <div className="evidence-item-head">
                <span className="evidence-index" aria-hidden="true">
                  <Icon name="image" />
                </span>
                <div>
                  <h3>
                    Image {index + 1} · {image.media_type.replace("image/", "").toUpperCase()} · {image.width} × {image.height}
                  </h3>
                  <p className="muted">Retained until {when(image.retain_until)}</p>
                </div>
              </div>
              <div className="case-image-history">
                <span>{latest ? `Latest analysis: ${readable[latest.status] ?? latest.status}` : "Awaiting examination"}</span>
                {latest && <button className="secondary button-sm" onClick={() => setAnalysisId(latest.analysis_id)}>Open latest analysis</button>}
              </div>
              <details><summary>Original file fingerprint</summary><p className="hash">{image.sha256}</p></details>
              <CaseImageControls
                caseId={caseId}
                evidenceId={image.evidence_id}
                token={token}
                changed={refresh}
              />
              <div className="actions">
                <button
                  disabled={busy}
                  onClick={() =>
                    action(async () => {
                      const signature = JSON.stringify([image.evidence_id, deep]);
                      if (analysisIntent.current.signature !== signature)
                        analysisIntent.current = { signature, key: crypto.randomUUID() };
                      const run = unwrap(
                        await api.POST("/v1/analyses", {
                          headers: {
                            ...auth(token),
                            "Idempotency-Key": analysisIntent.current.key,
                          },
                          body: {
                            evidence_id: image.evidence_id,
                            mode: deep ? "deep" : "quick",
                          },
                        }),
                      );
                      analysisIntent.current = { signature: "", key: "" };
                      setAnalysisId(run.analysis_id);
                      await refresh();
                    })
                  }
                >
                  Analyze image
                </button>
                <ConfirmAction
                  label="Detach from case"
                  title="Remove this image from the case?"
                  disabled={busy}
                  onConfirm={async () => {
                    ensure(
                      await api.DELETE(
                        "/v1/cases/{case_id}/evidence/{evidence_id}",
                        {
                          params: {
                            path: {
                              case_id: caseId,
                              evidence_id: image.evidence_id,
                            },
                          },
                          headers: auth(token),
                        },
                      ),
                    );
                    setAnalysisId("");
                    await refresh();
                  }}
                >
                  <p>
                    This ends the case retention grant. Other live grants can
                    retain the image.
                  </p>
                </ConfirmAction>
                <ConfirmAction
                  label="Erase image and its reports"
                  title="Erase this image and its reports?"
                  disabled={busy}
                  onConfirm={async () => {
                    ensure(
                      await api.DELETE("/v1/evidence/{evidence_id}", {
                        params: { path: { evidence_id: image.evidence_id } },
                        headers: auth(token),
                      }),
                    );
                    setAnalysisId("");
                    await refresh();
                  }}
                >
                  <p>
                    This removes logical image access and associated analyses
                    and reports. Download the material you need before erasing.
                  </p>
                </ConfirmAction>
              </div>
            </article>
          );})}
        </section>
        <section hidden={view !== "notes"} aria-label="Case notes">
          <h3>Reviewer notes</h3>
          <p className="muted">
            Reviewer observations are unverified statements, separate from
            automated findings.
          </p>
          <form onSubmit={addNote}>
            <label htmlFor="note-scope">Note applies to</label>
            <select
              id="note-scope"
              value={noteEvidence}
              onChange={(e) => setNoteEvidence(e.target.value)}
            >
              <option value="">Whole case</option>
              {data.evidence.map((image, index) => (
                <option key={image.evidence_id} value={image.evidence_id}>
                  Image {index + 1} · {image.media_type.replace("image/", "").toUpperCase()} · {image.width} × {image.height}
                </option>
              ))}
            </select>
            <label htmlFor="case-note">Reviewer note</label>
            <textarea
              id="case-note"
              maxLength={4000}
              value={note}
              onChange={(e) => setNote(e.target.value)}
              required
              disabled={busy}
            />
            <button disabled={busy || !note.trim()}>Add note</button>
          </form>
          {data.notes.map((value) => (
            <NoteEditor
              key={value.note_id}
              note={value}
              caseId={caseId}
              token={token}
              changed={refresh}
            />
          ))}
        </section>
        <section hidden={view !== "history"} aria-label="Case history">
          <p className="muted">Case revision {data.version}</p>
          <details open>
            <summary>Analysis and report history (latest 100)</summary>
            <button
              className="secondary"
              disabled={busy}
              onClick={() => action(refresh)}
            >
              Load history
            </button>
            <ul className="history-list">
              {runs.map((run) => {
                const image = data.evidence.findIndex((item) => item.evidence_id === run.evidence_id);
                return (
                  <li key={run.analysis_id}>
                    <span className="history-copy">
                      <strong>Analysis of {image >= 0 ? `image ${image + 1}` : "a detached image"}</strong>
                      <small>
                        {when(run.created_at)} · <span className={`status-text status-${run.status.toLowerCase()}`}>{readable[run.status] ?? run.status}</span>
                      </small>
                    </span>
                    <button className="secondary button-sm" onClick={() => setAnalysisId(run.analysis_id)}>
                      Open analysis<span className="sr-only"> from {when(run.created_at)}</span>
                    </button>
                  </li>
                );
              })}
            </ul>
            <ul className="history-list">
              {reports.map((report) => {
                const associatedRun = runs.find(run => run.analysis_id === report.analysis_id);
                const image = data.evidence.findIndex(item => item.evidence_id === associatedRun?.evidence_id);
                return (
                <li key={report.report_id}>
                  <span className="history-copy">
                    <strong>Report revision {report.version}{image >= 0 ? ` · Image ${image + 1}` : ""}</strong>
                    <small className={`status-text status-${report.status.toLowerCase()}`}>{readable[report.status] ?? report.status}</small>
                  </span>{" "}
                  {report.status === "READY" && (
                    <>
                      <OpenReport id={report.report_id} token={token}>
                        Open saved report
                      </OpenReport>{" "}
                      <button
                        className="secondary"
                        onClick={() =>
                          action(async () => {
                            const hash = await verifiedDownload(
                              `/v1/reports/${report.report_id}/pdf`,
                              token,
                              "case-report.pdf",
                            );
                            setDigest(hash);
                            setNotice("Report downloaded and verified.");
                          })
                        }
                      >
                        Download saved PDF
                      </button>
                    </>
                  )}
                </li>
              );})}
            </ul>
          </details>
          <details>
            <summary>Case activity</summary>
            <button
              className="secondary"
              onClick={() =>
                action(async () =>
                  setEvents(
                    unwrap(
                      await api.GET("/v1/cases/{case_id}/events", {
                        params: { path: { case_id: caseId } },
                        headers: auth(token),
                      }),
                    ),
                  ),
                )
              }
            >
              Load activity
            </button>
            <ul>
              {events.map((event) => (
                <li key={event.event_id}>
                  {new Date(event.at * 1000).toLocaleString()} ·{" "}
                  {event.action.replaceAll("_", " ")}
                </li>
              ))}
            </ul>
          </details>
        </section>
        {view === "settings" && (
          <ConfirmAction
            label="Delete this case"
            title="Delete this case and its notes?"
            disabled={busy}
            onConfirm={async () => {
              ensure(
                await api.DELETE("/v1/cases/{case_id}", {
                  params: { path: { case_id: caseId } },
                  headers: auth(token),
                }),
              );
              await onDeleted();
            }}
          >
            <p>
              Its notes, case reports and retention grants will be removed.
              Other live grants or temporary image access can retain the
              underlying image.
            </p>
          </ConfirmAction>
        )}
        {analysisId && (
          <div hidden={view === "notes" || view === "settings"}>
            <CaseAnalysis
              key={analysisId}
              analysisId={analysisId}
              caseId={caseId}
              token={token}
            />
          </div>
        )}
      </section>
    </>
  );
}

function CaseTitle({
  data,
  token,
  changed,
}: {
  data: Case;
  token: string;
  changed: () => Promise<void>;
}) {
  const [title, setTitle] = useState(data.title);
  const [description, setDescription] = useState(data.description);
  const [baseVersion, setBaseVersion] = useState(data.version);
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
  return (
    <details>
      <summary>Edit case details</summary>
      <form
        onSubmit={async (e) => {
          e.preventDefault();
          setBusy(true);
          try {
            const updated = unwrap(
              await api.PATCH("/v1/cases/{case_id}", {
                params: { path: { case_id: data.case_id } },
                headers: auth(token),
                body: { title, description, expected_version: baseVersion },
              }),
            );
            setBaseVersion(updated.version);
            await changed();
            setNotice("Case updated.");
          } catch (error) {
            setNotice(message(error));
          } finally {
            setBusy(false);
          }
        }}
      >
        <label htmlFor="edit-title">Case title</label>
        <input
          id="edit-title"
          value={title}
          maxLength={160}
          required
          onChange={(e) => setTitle(e.target.value)}
        />
        <label htmlFor="case-description">Case description</label>
        <textarea
          id="case-description"
          value={description}
          maxLength={2000}
          onChange={(e) => setDescription(e.target.value)}
        />
        <button disabled={busy}>Save case details</button>
        <button
          className="secondary"
          type="button"
          onClick={() => {
            setTitle(data.title);
            setDescription(data.description);
            setBaseVersion(data.version);
          }}
        >
          Load current case details
        </button>
        <p role="status">{notice}</p>
      </form>
    </details>
  );
}

function NoteEditor({
  note,
  caseId,
  token,
  changed,
}: {
  note: Note;
  caseId: string;
  token: string;
  changed: () => Promise<void>;
}) {
  const [text, setText] = useState(note.text);
  const [base, setBase] = useState(note.revision);
  const [history, setHistory] = useState<Note[]>([]);
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
  return (
    <article className="evidence-item">
      <p>{note.text}</p>
      <small>Reviewer note · revision {note.revision}</small>
      <details>
        <summary>Revise note or read history</summary>
        <p>
          If someone updates this note first, reload it before saving your
          changes.
        </p>
        <label htmlFor={`revise-${note.note_id}`}>Revised reviewer note</label>
        <textarea
          id={`revise-${note.note_id}`}
          value={text}
          maxLength={4000}
          onChange={(e) => setText(e.target.value)}
        />
        <div className="actions">
          <button
            disabled={busy || !text.trim()}
            onClick={async () => {
              setBusy(true);
              try {
                const updated = unwrap(
                  await api.POST(
                    "/v1/cases/{case_id}/notes/{note_id}/revisions",
                    {
                      params: {
                        path: { case_id: caseId, note_id: note.note_id },
                      },
                      headers: auth(token),
                      body: { text, expected_revision: base },
                    },
                  ),
                );
                setBase(updated.revision);
                await changed();
                setNotice("Note revision saved.");
              } catch (e) {
                setNotice(message(e));
                await changed().catch(() => {});
              } finally {
                setBusy(false);
              }
            }}
          >
            Save note revision
          </button>
          <button
            className="secondary"
            disabled={busy}
            onClick={() => {
              setText(note.text);
              setBase(note.revision);
            }}
          >
            Load current text
          </button>
          <button
            className="secondary"
            disabled={busy}
            onClick={async () => {
              try {
                setHistory(
                  unwrap(
                    await api.GET(
                      "/v1/cases/{case_id}/notes/{note_id}/history",
                      {
                        params: {
                          path: { case_id: caseId, note_id: note.note_id },
                        },
                        headers: auth(token),
                      },
                    ),
                  ),
                );
              } catch (e) {
                setNotice(message(e));
              }
            }}
          >
            Read revision history
          </button>
        </div>
        <p role="status">{notice}</p>
        <ol>
          {history.map((item) => (
            <li key={item.revision}>
              Revision {item.revision}: {item.text}
            </li>
          ))}
        </ol>
      </details>
    </article>
  );
}
