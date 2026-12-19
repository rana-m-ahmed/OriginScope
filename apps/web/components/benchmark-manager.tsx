"use client";
import { useEffect, useRef, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
import { api, auth } from "./api";
import Icon from "./icons";
import ConfirmAction from "./confirm-action";
import {
  ensure,
  message,
  pending,
  unwrap,
  verifiedDownload,
} from "./workspace-utils";

type Dataset = components["schemas"]["DatasetInfo"];
type Manifest = components["schemas"]["DatasetCreate"];
type Run = components["schemas"]["BenchmarkInfo"];

export default function BenchmarkManager({
  token,
  currentCase,
}: {
  token: string;
  currentCase: components["schemas"]["CaseInfo"] | null;
}) {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [selected, setSelected] = useState("");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [name, setName] = useState("");
  const [source, setSource] = useState("");
  const [license, setLicense] = useState("");
  const [rights, setRights] = useState(false);
  const [days, setDays] = useState(1);
  const [manifest, setManifest] = useState<File | null>(null);
  const [runId, setRunId] = useState("");
  const [selection, setSelection] = useState("");
  const [threshold, setThreshold] = useState("");
  const [modelId, setModelId] = useState<"soko-786" | "dinov3l-lora">("soko-786");
  const [models, setModels] = useState<components["schemas"]["ModelCard"][]>([]);
  const [history, setHistory] = useState<
    components["schemas"]["BenchmarkSummary"][]
  >([]);
  const intent = useRef({ signature: "", key: "" });
  const dataset = datasets.find((d) => d.dataset_id === selected);
  function headers(signature: string) {
    if (intent.current.signature !== signature)
      intent.current = { signature, key: crypto.randomUUID() };
    return { ...auth(token), "Idempotency-Key": intent.current.key };
  }
  async function refresh() {
    setDatasets(
      unwrap(
        await api.GET("/v1/benchmarks/datasets", { headers: auth(token) }),
      ),
    );
  }
  useEffect(() => {
    const controller = new AbortController();
    api
      .GET("/v1/benchmarks/datasets", {
        headers: auth(token),
        signal: controller.signal,
      })
      .then((r) => {
        if (!controller.signal.aborted) setDatasets(unwrap(r));
      })
      .catch((e) => {
        if (!controller.signal.aborted) setNotice(message(e));
      });
    api
      .GET("/v1/models", { signal: controller.signal })
      .then((r) => {
        if (!controller.signal.aborted && r.data) {
          setModels(r.data);
          const firstQualified = r.data.find(
            (m) =>
              (m.model_id === "soko-786" || m.model_id === "dinov3l-lora") &&
              m.status === "QUALIFIED_LOCAL_ASSET",
          );
          if (firstQualified?.model_id === "dinov3l-lora" || firstQualified?.model_id === "soko-786")
            setModelId(firstQualified.model_id);
        }
      })
      .catch(() => {});
    return () => controller.abort();
  }, [token]);
  async function action(work: () => Promise<void>) {
    setBusy(true);
    setNotice("");
    try {
      await work();
    } catch (e) {
      setNotice(message(e));
    } finally {
      setBusy(false);
    }
  }
  async function register(body: Manifest) {
    const result = unwrap(
      await api.POST("/v1/benchmarks/datasets", {
        headers: headers("dataset:" + JSON.stringify(body)),
        body,
      }),
    );
    intent.current = { signature: "", key: "" };
    await refresh();
    setSelected(result.dataset_id);
    setRunId("");
    setHistory([]);
    setRights(false);
  }
  async function fromCase(event: React.FormEvent) {
    event.preventDefault();
    if (!currentCase?.evidence.length || !rights) return;
    await action(() =>
      register({
        name,
        source_url: "private-case:" + currentCase.case_id,
        license,
        rights: "DECLARED_PRIVATE_USE_ALLOWED",
        ancestry: "UNVERIFIED",
        exposure: "DEVELOPMENT_EXPOSED",
        retain_days: days,
        task: "DEPLOYMENT_PERFORMANCE",
        images: currentCase.evidence.map((image) => ({
          image_id: image.evidence_id,
          evidence_id: image.evidence_id,
          sha256: image.sha256,
          format: (
            {
              "image/jpeg": "JPEG",
              "image/png": "PNG",
              "image/webp": "WEBP",
            } as const
          )[image.media_type as "image/jpeg" | "image/png" | "image/webp"],
          source,
          parent_id: image.evidence_id,
          label: null,
          role: "DEVELOPMENT",
        })),
      }),
    );
  }
  async function importManifest(event: React.FormEvent) {
    event.preventDefault();
    if (!manifest) return;
    await action(async () => {
      if (manifest.size > 8 * 1024 * 1024)
        throw new Error("The manifest file limit is 8 MiB.");
      const parsed: unknown = JSON.parse(await manifest.text());
      if (!parsed || typeof parsed !== "object" || Array.isArray(parsed))
        throw new Error("Choose a dataset manifest JSON object.");
      await register(parsed as Manifest);
      setManifest(null);
    });
  }
  return (
    <section className="panel benchmark-panel" aria-label="Benchmark Lab">
      <h2>Datasets and runs</h2>
      <p className="scope">
        Use this lab for development evaluation. Dataset checks review submitted
        rights, labels and ancestry. They do not establish detector accuracy.
      </p>
      <ol className="lab-flow" aria-label="Benchmark workflow">
        <li><strong>Register</strong><span>Images and rights</span></li>
        <li><strong>Review</strong><span>Dataset preflight</span></li>
        <li><strong>Evaluate</strong><span>Qualified model</span></li>
        <li><strong>Export</strong><span>Frozen run results</span></li>
      </ol>
      <p role="status">{notice}</p>
      <details>
        <summary>Register images from the selected case</summary>
        <p>
          This creates a performance-only dataset with no AI/camera labels. All
          live images in the selected case are included. Duplicate bytes are
          flagged by preflight.
        </p>
        <form onSubmit={fromCase}>
          <label htmlFor="dataset-name">Dataset name</label>
          <input
            id="dataset-name"
            value={name}
            maxLength={160}
            onChange={(e) => setName(e.target.value)}
            required
          />
          <label htmlFor="dataset-source">
            Source / collection description
          </label>
          <input
            id="dataset-source"
            value={source}
            maxLength={160}
            onChange={(e) => setSource(e.target.value)}
            required
          />
          <label htmlFor="dataset-license">Rights / license record</label>
          <input
            id="dataset-license"
            value={license}
            maxLength={500}
            onChange={(e) => setLicense(e.target.value)}
            required
          />
          <label htmlFor="dataset-days">Dataset retention days (1–30)</label>
          <input
            id="dataset-days"
            type="number"
            min={1}
            max={30}
            value={days}
            onChange={(e) => setDays(Number(e.target.value))}
            required
          />
          <label className="check">
            <input
              type="checkbox"
              checked={rights}
              onChange={(e) => setRights(e.target.checked)}
            />
            I declare private-use rights and consent to dataset access/retention
            for this period.
          </label>
          <button disabled={busy || !rights || !currentCase?.evidence.length}>
            Register case performance dataset
          </button>
        </form>
      </details>
      <details>
        <summary>Import a dataset manifest JSON</summary>
        <p>
          Use the generated DatasetCreate contract documented in the local API
          explorer. Registration applies the manifest&apos;s explicit rights and
          retention declarations. No source URL is fetched. Binary evaluation
          needs both declared classes, parent groups, supported development
          roles and authorized original evidence. Imported tokens are stripped
          by the server before storage.
        </p>
        <form onSubmit={importManifest}>
          <label htmlFor="dataset-manifest">Dataset manifest file</label>
          <input
            id="dataset-manifest"
            type="file"
            accept="application/json,.json"
            onChange={(e) => setManifest(e.target.files?.[0] || null)}
          />
          <button disabled={busy || !manifest}>Import manifest</button>
        </form>
      </details>
      <div className="dataset-tools">
        <div>
          <label htmlFor="dataset-choice">Open a dataset</label>
          <select
            id="dataset-choice"
            value={selected}
            disabled={busy}
            onChange={(e) => {
              setSelected(e.target.value);
              setRunId("");
              setHistory([]);
              setSelection("");
              setThreshold("");
            }}
          >
            <option value="">Choose a dataset</option>
            {datasets.map((value) => (
              <option key={value.dataset_id} value={value.dataset_id}>
                {value.name}
              </option>
            ))}
          </select>
        </div>
        <button
          className="secondary"
          disabled={busy}
          onClick={() => action(refresh)}
        >
          Refresh datasets
        </button>
      </div>
      {dataset && (
        <>
          <div className="dataset-head">
            <h3>{dataset.name}</h3>
            <span className={`chip ${dataset.preflight.status === "BLOCKED" ? "chip-alert" : "chip-caution"}`}>
              <Icon name={dataset.preflight.status === "BLOCKED" ? "alert" : "info"} size={14} />
              {dataset.preflight.status === "BLOCKED" ? "Blocked by admission checks" : "Admitted for development use only"}
            </span>
          </div>
          <dl className="stat-row">
            <div>
              <dt>Admission</dt>
              <dd>
                <code>{dataset.preflight.status}</code>
              </dd>
            </div>
            <div>
              <dt>Unique images</dt>
              <dd className="tabular">{dataset.preflight.unique_images}</dd>
            </div>
            <div>
              <dt>Manifest rows</dt>
              <dd className="tabular">{dataset.preflight.manifest_rows}</dd>
            </div>
            <div>
              <dt>Task</dt>
              <dd>{dataset.task.replaceAll("_", " ").toLowerCase()}</dd>
            </div>
          </dl>
          {dataset.preflight.issues.length > 0 && (
            <ul className="issue-list">
              {dataset.preflight.issues.map((issue) => (
                <li key={issue.code} className={issue.severity === "BLOCK" ? "issue-block" : "issue-warning"}>
                  <span className={`chip ${issue.severity === "BLOCK" ? "chip-alert" : "chip-caution"}`}>
                    {issue.severity === "BLOCK" ? "Blocks runs" : "Warning"}
                  </span>
                  <span>
                    <strong>{issue.code.replaceAll("_", " ").toLowerCase()}</strong>
                    {issue.detail}
                  </span>
                </li>
              ))}
            </ul>
          )}
          <p className="hash">Manifest SHA-256: {dataset.manifest_sha256}</p>
          <div className="actions">
            <button
              className="secondary"
              disabled={busy}
              onClick={() =>
                action(async () => {
                  unwrap(
                    await api.POST(
                      "/v1/benchmarks/datasets/{dataset_id}/preflight",
                      {
                        params: { path: { dataset_id: selected } },
                        headers: auth(token),
                      },
                    ),
                  );
                  await refresh();
                })
              }
            >
              Recheck preflight
            </button>
            <ConfirmAction
              label="Delete dataset and its runs"
              title="Delete this evaluation dataset?"
              disabled={busy}
              onConfirm={async () => {
                ensure(
                  await api.DELETE("/v1/benchmarks/datasets/{dataset_id}", {
                    params: { path: { dataset_id: selected } },
                    headers: auth(token),
                  }),
                );
                setSelected("");
                setRunId("");
                setHistory([]);
                await refresh();
              }}
            >
              <p>
                The dataset, frozen runs and its evidence retention grants will
                be removed. Download the exports you need first.
              </p>
            </ConfirmAction>
          </div>
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              await action(async () => {
                const ids = selection.split(/[\s,]+/).filter(Boolean);
                const body = {
                  dataset_id: selected,
                  image_ids: ids.length ? ids : null,
                  threshold: threshold.trim() === "" ? null : Number(threshold),
                  model_id: modelId,
                };
                const value = unwrap(
                  await api.POST("/v1/benchmarks/runs", {
                    body,
                    headers: headers("run:" + JSON.stringify(body)),
                  }),
                );
                intent.current = { signature: "", key: "" };
                setRunId(value.run_id);
              });
            }}
          >
            <label htmlFor="benchmark-model">Detector model</label>
            <select
              id="benchmark-model"
              value={modelId}
              disabled={busy}
              onChange={(e) => setModelId(e.target.value as "soko-786" | "dinov3l-lora")}
            >
              {[
                { id: "soko-786" as const, label: "Soko-786 (Primary · commfor-224)" },
                { id: "dinov3l-lora" as const, label: "DINOv3-L LoRA (Secondary · step 4,687)" },
              ].map((opt) => {
                const card = models.find((m) => m.model_id === opt.id);
                const state =
                  card?.status === "QUALIFIED_LOCAL_ASSET"
                    ? "Qualified"
                    : card
                      ? "Unavailable"
                      : "Checking";
                return (
                  <option key={opt.id} value={opt.id}>
                    {opt.label} — {state}
                  </option>
                );
              })}
            </select>
            <label htmlFor="benchmark-selection">
              Exact image IDs (optional; separate with spaces or commas)
            </label>
            <textarea
              id="benchmark-selection"
              value={selection}
              onChange={(e) => setSelection(e.target.value)}
            />
            <p className="muted">
              Blank selects the full manifest only when it has at most 100
              images. Larger manifests require an explicit subset of at most 100
              unique IDs.
            </p>
            {dataset.task === "FULL_SYNTHETIC_ORIGIN_BINARY" && (
              <>
                <label htmlFor="benchmark-threshold">
                  Optional declared threshold (0–1, uncalibrated)
                </label>
                <input
                  id="benchmark-threshold"
                  type="number"
                  min={0}
                  max={1}
                  step="any"
                  value={threshold}
                  onChange={(e) => setThreshold(e.target.value)}
                />
                <p>
                  No threshold fitting occurs. Leave blank to omit FPR/recall
                  decisions.
                </p>
              </>
            )}
            <button disabled={busy || dataset.preflight.status === "BLOCKED"}>
              Queue benchmark run
            </button>
          </form>
          <button
            className="secondary"
            disabled={busy}
            onClick={() =>
              action(async () =>
                setHistory(
                  unwrap(
                    await api.GET("/v1/benchmarks/datasets/{dataset_id}/runs", {
                      params: { path: { dataset_id: selected } },
                      headers: auth(token),
                    }),
                  ),
                ),
              )
            }
          >
            Load benchmark history
          </button>
          <ul className="history-list">
            {history.map((run) => (
              <li key={run.run_id}>
                <span className="history-copy">
                  <strong>
                    Run of {new Date(run.created_at * 1000).toLocaleString([], { dateStyle: "medium", timeStyle: "short" })}
                    {run.model_id ? ` · ${run.model_id}` : ""}
                  </strong>
                  <small className={`status-text status-${run.status.toLowerCase()}`}>{run.status.toLowerCase()}</small>
                </span>
                <button className="secondary button-sm" onClick={() => setRunId(run.run_id)}>
                  Open run<span className="sr-only"> {run.run_id.slice(0, 8)}</span>
                </button>
              </li>
            ))}
          </ul>
          {runId && <BenchmarkRun key={runId} token={token} runId={runId} />}
        </>
      )}
    </section>
  );
}

function BenchmarkRun({ token, runId }: { token: string; runId: string }) {
  const [run, setRun] = useState<Run | null>(null);
  const [notice, setNotice] = useState("");
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    async function poll() {
      try {
        const value = unwrap(
          await api.GET("/v1/benchmarks/runs/{run_id}", {
            params: { path: { run_id: runId } },
            headers: auth(token),
            signal: controller.signal,
          }),
        );
        if (controller.signal.aborted) return;
        setRun(value);
        setNotice("");
        if (pending(value.status)) timer = setTimeout(poll, 1500);
      } catch (e) {
        if (!controller.signal.aborted) setNotice(message(e));
      }
    }
    void poll();
    return () => {
      controller.abort();
      clearTimeout(timer);
    };
  }, [token, runId, retry]);
  return (
    <section aria-label="Benchmark run">
      <h3>Benchmark run</h3>
      <p role="status">{notice || run?.status || "Loading run…"}</p>
      {run && (
        <>
          <p>
            {run.model_id ? `Model: ${run.model_id} · ` : ""}
            Completed rows:{" "}
            {run.predictions.filter((p) => p.status === "COMPLETED").length} ·
            Error rows:{" "}
            {run.predictions.filter((p) => p.status === "ERROR").length}
          </p>
          {run.reason_code && <p>{run.reason_code}</p>}
          <p className="hash">Frozen specification: {run.spec_sha256}</p>
          {pending(run.status) ? (
            <button
              onClick={async () => {
                try {
                  setRun(
                    unwrap(
                      await api.POST("/v1/benchmarks/runs/{run_id}/cancel", {
                        params: { path: { run_id: runId } },
                        headers: auth(token),
                      }),
                    ),
                  );
                } catch (e) {
                  setNotice(message(e));
                }
              }}
            >
              Cancel benchmark
            </button>
          ) : (
            <button
              onClick={async () => {
                try {
                  setNotice(
                    `Benchmark SHA-256 verified: ${await verifiedDownload(`/v1/benchmarks/runs/${runId}/export`, token, "benchmark.json")}`,
                  );
                } catch (e) {
                  setNotice(message(e));
                }
              }}
            >
              Download benchmark export
            </button>
          )}
          <dl className="metrics-grid">
            {[
              ["Completed images", "completed_images", "Rows with a model score"],
              ["Images with errors", "error_images", "Rows the model could not score"],
              ["Ranking AUROC", "auroc", "0.5 is chance; this dataset only"],
              ["Partial AUROC at 5% FPR", "standardized_pauc_5pct", "Standardized; this dataset only"],
            ].map(([label, key, note]) =>
              typeof run.metrics?.[key] === "number" ? (
                <div key={key}>
                  <dt>{label}</dt>
                  <dd className="tabular">
                    {Number(run.metrics?.[key]).toLocaleString(undefined, {
                      maximumFractionDigits: 4,
                    })}
                  </dd>
                  <dd className="metric-note">{note}</dd>
                </div>
              ) : null,
            )}
          </dl>
          <p className="muted">Development measurements on the selected dataset. They are not a detector accuracy claim.</p>
          <details>
            <summary>Measured results and limitations</summary>
            <pre>{JSON.stringify(run.metrics, null, 2)}</pre>
          </details>
          <div className="table-scroll" tabIndex={0} role="region" aria-label="Per-image benchmark outcomes">
            <table className="data-table">
              <caption className="sr-only">Per-image benchmark outcomes</caption>
              <thead>
                <tr>
                  <th>Image</th>
                  <th>Outcome</th>
                  <th>Model response</th>
                </tr>
              </thead>
              <tbody>
                {run.predictions.map((row) => (
                  <tr key={row.image_id}>
                    <td className="hash">{row.image_id}</td>
                    <td>
                      {row.status}
                      {row.reason_code && `: ${row.reason_code}`}
                    </td>
                    <td>
                      {row.sigmoid_score === null ||
                      row.sigmoid_score === undefined
                        ? "No score"
                        : row.sigmoid_score.toPrecision(4)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
      <button className="secondary" onClick={() => setRetry((n) => n + 1)}>
        Refresh run
      </button>
    </section>
  );
}
