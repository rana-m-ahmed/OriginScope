"use client";
import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import type { components } from "../../../packages/contracts/schema";
import theme from "../../../packages/report-theme/tokens.json";
import fieldTheme from "../../../packages/report-theme/tokens-v3.json";
import revisedTheme from "../../../packages/report-theme/tokens-v2.json";
import { api, auth } from "./api";
import { useReportAccess } from "./report-access";
import { useWorkspaceSession } from "./workspace-session";
import { verifiedDownload } from "./workspace-utils";
import briefTheme from "../../../packages/report-theme/tokens-v4.json";
import currentTheme from "../../../packages/report-theme/tokens-v5.json";
import evidenceTheme from "../../../packages/report-theme/tokens-v6.json";
import ReportBrief from "./report-brief";
import ReportChart from "./report-charts";
import Brand from "./brand";
import "./report-viewer.css";
import "./report-brief.css";
type View = components["schemas"]["ReportReadView"];
type Evidence = components["schemas"]["ReaderEvidence"];
const hex = (buffer: ArrayBuffer) =>
  Array.from(new Uint8Array(buffer), (n) =>
    n.toString(16).padStart(2, "0"),
  ).join("");
export default function ReportViewer({ reportId }: { reportId: string }) {
  const access = useReportAccess(),
    token = access.token(reportId);
  const { session } = useWorkspaceSession();
  const [view, setView] = useState<View | null>(null),
    [image, setImage] = useState("");
  const [error, setError] = useState(""),
    [loading, setLoading] = useState(true),
    [attempt, setAttempt] = useState(0);
  const [notice, setNotice] = useState(""),
    [selected, setSelected] = useState<Evidence | null>(null);
  const [zoom, setZoom] = useState(1),
    [active, setActive] = useState("overview");
  const zoomDialog = useRef<HTMLDialogElement>(null),
    drawer = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const controller = new AbortController();
    let url = "",
      timer: ReturnType<typeof setTimeout>;
    setView(null);
    setImage("");
    setError("");
    setLoading(true);
    zoomDialog.current?.close();
    drawer.current?.close();
    function deny(message: string) {
      if (url) {
        URL.revokeObjectURL(url);
        url = "";
      }
      setView(null);
      setImage("");
      setSelected(null);
      setError(message);
      zoomDialog.current?.close();
      drawer.current?.close();
    }
    async function checkAccess() {
      try {
        const response = await api.GET("/v1/reports/{report_id}", {
          params: { path: { report_id: reportId } },
          headers: auth(token),
          signal: controller.signal,
        });
        if (controller.signal.aborted) return;
        if (response.error) {
          deny(
            "Report access expired or the saved evidence is no longer available. Reopen it from your analysis or workspace.",
          );
          return;
        }
        timer = setTimeout(checkAccess, 30000);
      } catch {
        if (!controller.signal.aborted)
          deny(
            "The access check could not complete. Retry the connection to reopen this private report.",
          );
      }
    }
    async function load() {
      let preparing = false;
      try {
        const result = await api.GET("/v1/reports/{report_id}/document", {
          params: { path: { report_id: reportId } },
          headers: auth(token),
          signal: controller.signal,
        });
        if (controller.signal.aborted) return;
        if (result.error?.code === "REPORT_NOT_READY") {
          const status = await api.GET("/v1/reports/{report_id}", {
            params: { path: { report_id: reportId } },
            headers: auth(token),
            signal: controller.signal,
          });
          if (controller.signal.aborted) return;
          if (
            status.data?.status === "QUEUED" ||
            status.data?.status === "RUNNING"
          ) {
            preparing = true;
            timer = setTimeout(load, 1400);
            return;
          }
          throw new Error(
            "Report generation failed. Return to the analysis to generate a new revision.",
          );
        }
        if (result.error || !result.data)
          throw new Error(result.error?.message || "Report unavailable.");
        const data = result.data;
        if (
          data.display_image.encoding !== "base64-jpeg" ||
          data.display_image.data.length > 1400000
        )
          throw new Error("Report image failed validation.");
        const bytes = Uint8Array.from(atob(data.display_image.data), (c) =>
          c.charCodeAt(0),
        );
        if (
          hex(await crypto.subtle.digest("SHA-256", bytes)) !==
          data.display_image.sha256
        )
          throw new Error("Report image checksum mismatch.");
        if (controller.signal.aborted) return;
        url = URL.createObjectURL(new Blob([bytes], { type: "image/jpeg" }));
        setImage(url);
        setView(data);
        timer = setTimeout(checkAccess, 30000);
      } catch (failure) {
        if (!controller.signal.aborted)
          setError(
            failure instanceof Error
              ? failure.message
              : "Could not open report.",
          );
      } finally {
        if (!controller.signal.aborted && !preparing) setLoading(false);
      }
    }
    void load();
    return () => {
      controller.abort();
      clearTimeout(timer);
      if (url) URL.revokeObjectURL(url);
    };
  }, [reportId, token, access.epoch, session?.owner.owner_id, attempt]);
  useEffect(() => {
    if (!view) return;
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries)
          if (entry.isIntersecting) setActive(entry.target.id);
      },
      { rootMargin: "-15% 0px -60% 0px" },
    );
    for (const id of ["overview", "evidence", "measurements", "sources"]) {
      const section = document.getElementById(id);
      if (section) observer.observe(section);
    }
    return () => observer.disconnect();
  }, [view]);
  useEffect(() => {
    if (selected && drawer.current && !drawer.current.open)
      drawer.current.showModal();
  }, [selected]);
  async function download(kind: "pdf" | "json" | "bundle") {
    setNotice("");
    try {
      await verifiedDownload(
        `/v1/reports/${reportId}/${kind}`,
        token,
        kind === "bundle"
          ? "reviewer-bundle.zip"
          : `originscope-report.${kind}`,
      );
      setNotice("Downloaded and checksum verified.");
    } catch (failure) {
      setNotice(
        failure instanceof Error ? failure.message : "Download failed.",
      );
    }
  }
  const doc = view?.document;
  const revised = doc && doc.policy !== "investigation-reader-v1";
  const fieldbook = view?.presentation === "fieldbook";
  const brief = view?.presentation === "brief";
  const palette = doc?.policy === "investigation-reader-v10" ? evidenceTheme : doc?.policy === "investigation-reader-v6" ||
    doc?.policy === "investigation-reader-v7" ||
    doc?.policy === "investigation-reader-v8"
    ? currentTheme
    : brief
    ? briefTheme
    : fieldbook
      ? fieldTheme
      : revised
        ? revisedTheme
        : theme;
  const variables = Object.fromEntries(
    Object.entries(palette).map(([key, value]) => [`--report-${key}`, value]),
  ) as React.CSSProperties;
  const photo = view && (
    <figure className="reader-photo">
      <button
        aria-label="Enlarge image preview"
        onClick={() => {
          setZoom(1);
          zoomDialog.current?.showModal();
        }}
      >
        <img
          src={image}
          alt="Sanitized preview of the image examined in this report"
        />
        <span>Enlarge preview</span>
      </button>
      <figcaption>
        Sanitized display preview. Original bytes preserved.
      </figcaption>
    </figure>
  );
  return (
    <div
      className={`investigation${revised ? " investigation-revised" : ""}`}
      data-reader-policy={doc?.policy}
      data-presentation={view?.presentation}
      style={variables}
    >
      <div className="reader-toolbar">
        <Link href={view?.case_id ? `/workspace?case=${encodeURIComponent(view.case_id)}` : "/analyze"}>
          {view?.case_id ? "Back to case" : "Back to inspection"}
        </Link>
        <div className="reader-export-actions">
          <button onClick={() => download("pdf")}>Download PDF</button>
          <details>
            <summary>Technical exports</summary>
            <button onClick={() => download("json")}>Report JSON</button>
            <button onClick={() => download("bundle")}>Reviewer bundle</button>
          </details>
        </div>
      </div>
      {notice && (
        <p role="status" className="reader-notice">
          {notice}
        </p>
      )}
      {loading && (
        <div className="reader-loading" role="status">
          Opening your saved investigation…
          <div />
          <div />
          <div />
        </div>
      )}
      {error && (
        <section className="reader-error" role="alert">
          <h1>Report unavailable</h1>
          <p>{error}</p>
          <p>
            Reopen a private report from its analysis, or unlock your saved
            workspace. Earlier revisions keep their original PDF.
          </p>
          <div className="actions">
            <button onClick={() => setAttempt((n) => n + 1)}>
              Retry connection
            </button>
            <Link href="/workspace">Open workspace</Link>
          </div>
        </section>
      )}
      {view && brief && (
        <ReportBrief
          view={view}
          image={image}
          onEvidence={setSelected}
          onZoom={() => {
            setZoom(1);
            zoomDialog.current?.showModal();
          }}
        />
      )}
      {view && doc && !brief && (
        <div className="reader-layout">
          <nav className="reader-nav" aria-label="Report sections">
            {["overview", "evidence", "measurements", "sources"].map((id) => (
              <a
                key={id}
                href={`#${id}`}
                aria-current={active === id ? "location" : undefined}
              >
                {id[0].toUpperCase() + id.slice(1)}
              </a>
            ))}
            <small>Saved revision {view.version}</small>
          </nav>
          <article className="reader-paper">
            <section id="overview" aria-labelledby="reader-result">
              <header className="reader-masthead">
                <Brand />
                <span>
                  Image origin assessment
                  <br />
                  {new Date(view.created_at * 1000).toLocaleDateString(
                    "en-GB",
                    {
                      timeZone: "UTC",
                      day: "numeric",
                      month: "long",
                      year: "numeric",
                    },
                  )}
                </span>
              </header>
              <p className="reader-disclaimer">
                Automated assessment. It cannot prove how this image was made.
              </p>
              <div className={fieldbook ? "folio-overview" : undefined}>
                <div className={`reader-result reader-tone-${doc.tone}`}>
                  <h1 id="reader-result">{doc.title}</h1>
                  <p>{doc.explanation}</p>
                  {doc.trust !== "Signer trust not assessed" && (
                    <p className="reader-trust">{doc.trust}</p>
                  )}
                  <div className="reader-next">
                    <strong>Next action</strong>
                    <p>{doc.next_step}</p>
                  </div>
                </div>
                {fieldbook && photo}
              </div>
              <div className="reader-summary-grid">
                <div className="reader-summary-evidence">
                  <h2>What we found</h2>
                  <div className="reader-evidence-list">
                    {doc.evidence.map((row) => (
                      <button
                        key={row.evidence_key}
                        className="reader-evidence-row"
                        onClick={() => setSelected(row)}
                      >
                        <span className="reader-row-copy">
                          <strong>{row.title}</strong>
                          <span
                            className={`reader-status reader-tone-${row.tone}`}
                          >
                            {row.status}
                          </span>
                        </span>
                        <span className="reader-row-open" aria-hidden="true">
                          →
                        </span>
                      </button>
                    ))}
                  </div>
                </div>
                {!fieldbook && photo}
              </div>
            </section>
            <section id="evidence">
              <h2>{doc.policy === "investigation-reader-v4" ? "Visual evidence" : "What stood out"}</h2>
              {doc.exhibits
                .filter((item) => !revised || item.kind !== "detail")
                .map((exhibit) => (
                  <figure
                    className="reader-exhibit"
                    key={exhibit.exhibit_key}
                    tabIndex={0}
                  >
                    <div className="reader-exhibit-heading">
                      <h3>{exhibit.title}</h3>
                    </div>
                    <ReportChart exhibit={exhibit} revised={revised} />
                    <figcaption>
                      {exhibit.caption}{" "}
                      <a href="#sources">{exhibit.reference_ids.join(", ")}</a>
                    </figcaption>
                    <details>
                      <summary>Measured values and evidence</summary>
                      <p>Completed finding: {exhibit.finding_ids.join(", ")}</p>
                      {(exhibit.responses || []).map((row) => (
                        <p key={row.label}>
                          {row.label}: {row.score}
                        </p>
                      ))}
                      {(exhibit.regions || []).map((row) => (
                        <p key={row.label}>
                          {row.label}: {row.detail.toFixed(3)} luminance levels
                          RMS
                        </p>
                      ))}
                      {(exhibit.bands || []).map((row) => (
                        <p key={row.label}>
                          {row.label}: X {row.x.toPrecision(4)}, Y{" "}
                          {row.y.toPrecision(4)}, diagonal{" "}
                          {row.diagonal.toPrecision(4)}
                        </p>
                      ))}
                      {exhibit.coverage && (
                        <p>
                          Encoded crop: x {exhibit.coverage.x.toFixed(1)}, y{" "}
                          {exhibit.coverage.y.toFixed(1)}, width{" "}
                          {exhibit.coverage.crop_width.toFixed(1)}, height{" "}
                          {exhibit.coverage.crop_height.toFixed(1)} pixels.
                        </p>
                      )}
                    </details>
                  </figure>
                ))}
              {!doc.exhibits.some((e) => e.kind === "processing") && (
                <p className="reader-context">
                  {doc.deep_requested
                    ? "A detector comparison is unavailable for this report."
                    : "Deep inspection adds a comparison of detector responses when the model is available."}
                </p>
              )}
              {!doc.exhibits.length && (
                <p>
                  Visual measurements are unavailable for this revision. The
                  completed evidence remains listed above.
                </p>
              )}
            </section>
            <section id="measurements">
              <p className="reader-eyebrow">Supporting observations</p>
              <h2>Measurements in context</h2>
              <p className="reader-intro">
                Camera photographs and generated images can share these values.
                Lighting, texture, editing and compression affect both.
              </p>
              {doc.measurements.length ? (
                <div className="reader-table-wrap">
                  <table className="reader-table">
                    <caption>
                      Observed measurements, with units and primary references
                    </caption>
                    <thead>
                      <tr>
                        <th scope="col">Measurement</th>
                        <th scope="col">Observed value</th>
                        <th scope="col">Source</th>
                      </tr>
                    </thead>
                    <tbody>
                      {doc.measurements.map((metric) => (
                        <tr key={metric.title}>
                          <th scope="row">{metric.title}</th>
                          <td>
                            <strong>{metric.value}</strong>
                            <small>{metric.units}</small>
                          </td>
                          <td>
                            <a href="#sources">
                              {metric.reference_ids.join(", ")}
                            </a>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <p>No completed pixel measurements are available.</p>
              )}
              <details className="reader-guide">
                <summary>How can camera and AI images behave alike?</summary>
                <p>
                  These are hypothetical explanations, separate from the
                  findings about your image. There are no validated camera/AI
                  bands for these measurements.
                </p>
                <svg
                  viewBox="0 0 600 100"
                  role="img"
                  aria-label="Hypothetical smooth and textured areas can occur in both camera and generated images"
                >
                  <defs>
                    <pattern
                      id="reader-texture"
                      width="8"
                      height="8"
                      patternUnits="userSpaceOnUse"
                    >
                      <rect width="8" height="8" fill="#ddd" />
                      <path d="M0 0L8 8" stroke="#777" />
                    </pattern>
                  </defs>
                  <rect
                    x="0"
                    y="0"
                    width="280"
                    height="54"
                    fill="url(#reader-texture)"
                  />
                  <rect
                    x="320"
                    y="0"
                    width="280"
                    height="54"
                    fill="url(#reader-texture)"
                  />
                  <text x="0" y="85">
                    Camera image: texture can occur
                  </text>
                  <text x="320" y="85">
                    AI image: texture can occur
                  </text>
                </svg>
                {doc.measurements.map((metric) => (
                  <div key={metric.title}>
                    <h3>{metric.title}</h3>
                    <p>
                      Camera: {metric.camera}
                      <br />
                      Generated: {metric.generated}
                    </p>
                  </div>
                ))}
              </details>
              <h3>Limits to this investigation</h3>
              <ul>
                {doc.limitations.map((line) => (
                  <li key={line}>{line}</li>
                ))}
              </ul>
              {!!doc.notes.length && (
                <aside className="reader-notes">
                  <h3>Reviewer notes</h3>
                  <p>
                    Unverified human statements, separate from automatic
                    findings.
                  </p>
                  {doc.notes.map((note, i) => (
                    <p key={i} dir="auto">
                      {note}
                    </p>
                  ))}
                </aside>
              )}
            </section>
            <section id="sources">
              <p className="reader-eyebrow">Traceable evidence</p>
              <h2>Sources used in this report</h2>
              <ol className="reader-sources">
                {doc.references.map((source) => (
                  <li key={source.reference_id}>
                    <span>{source.reference_id}</span>
                    <div>
                      <h3>{source.title}</h3>
                      <p>
                        {source.publisher} · {source.year}
                      </p>
                      <p>{source.scope}</p>
                      {source.url.startsWith("https://") ? (
                        <a href={source.url} target="_blank" rel="noreferrer">
                          Read primary source ↗
                        </a>
                      ) : null}
                    </div>
                  </li>
                ))}
              </ol>
              <details>
                <summary>Report identity and integrity</summary>
                <dl>
                  <dt>Report</dt>
                  <dd>
                    {view.report_id} / revision {view.version}
                  </dd>
                  <dt>Original file SHA-256</dt>
                  <dd>{view.original_sha256}</dd>
                  <dt>Frozen snapshot SHA-256</dt>
                  <dd>{view.snapshot_sha256}</dd>
                </dl>
                <p>
                  Digests check byte integrity. They do not establish image
                  origin.
                </p>
              </details>
            </section>
          </article>
        </div>
      )}
      <dialog
        ref={zoomDialog}
        className="reader-zoom"
        aria-labelledby="reader-zoom-title"
        onKeyDown={(event) => {
          if (event.key === "+" || event.key === "=")
            setZoom((v) => Math.min(4, v + 0.5));
          if (event.key === "-") setZoom((v) => Math.max(1, v - 0.5));
          if (event.key === "0") setZoom(1);
        }}
      >
        <header>
          <h2 id="reader-zoom-title">Image preview</h2>
          <button onClick={() => zoomDialog.current?.close()}>
            Close image
          </button>
        </header>
        <p>
          Sanitized preview resolution. Zoom does not reveal original-pixel
          detail.
        </p>
        <div className="reader-zoom-controls">
          <button
            onClick={() => setZoom((v) => Math.max(1, v - 0.5))}
            disabled={zoom === 1}
          >
            Zoom out
          </button>
          <span aria-live="polite">{Math.round(zoom * 100)}%</span>
          <button
            onClick={() => setZoom((v) => Math.min(4, v + 0.5))}
            disabled={zoom === 4}
          >
            Zoom in
          </button>
          <button onClick={() => setZoom(1)}>Reset zoom</button>
        </div>
        <div
          className="reader-zoom-stage"
          tabIndex={0}
          aria-label="Scrollable enlarged image"
        >
          {image && (
            <img
              src={image}
              alt="Enlarged sanitized report preview"
              style={{ width: `${zoom * 100}%`, maxWidth: "none" }}
            />
          )}
        </div>
      </dialog>
      <dialog
        ref={drawer}
        className="reader-drawer"
        aria-labelledby="reader-drawer-title"
        onClose={() => setSelected(null)}
      >
        <button onClick={() => drawer.current?.close()}>Close evidence</button>
        {selected && (
          <>
            <p className="reader-eyebrow">Evidence detail</p>
            <h2 id="reader-drawer-title">{selected.title}</h2>
            <p className={`reader-status reader-tone-${selected.tone}`}>
              {selected.status}
            </p>
            <h3>Observed</h3>
            <p>{selected.observation}</p>
            <h3>What it means</h3>
            <p>{selected.interpretation}</p>
            <h3>Alternative viewpoint</h3>
            <p>{selected.alternative}</p>
            <h3>Method and sources</h3>
            <p>{selected.methods.join(", ")}</p>
            <p>{selected.reference_ids.join(", ")}</p>
            <details>
              <summary>Finding identifiers</summary>
              <p>{selected.finding_ids.join(", ")}</p>
            </details>
          </>
        )}
      </dialog>
    </div>
  );
}
