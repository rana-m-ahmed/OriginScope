"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
import { api, auth } from "./api";
import { attachToCase, message, unwrap, type AttachmentIntent } from "./workspace-utils";
import { useWorkspaceSession } from "./workspace-session";
export default function SaveToCase({
  receipt,
}: {
  receipt: components["schemas"]["UploadReceipt"];
}) {
  const { session, createTemporary } = useWorkspaceSession();
  const [cases, setCases] = useState<components["schemas"]["CaseSummary"][]>(
    [],
  );
  const [selected, setSelected] = useState("");
  const [title, setTitle] = useState("");
  const [days, setDays] = useState(1);
  const [consent, setConsent] = useState(false);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [saved, setSaved] = useState("");
  const intent = useRef({ title: "", key: "" });
  const attachment = useRef<AttachmentIntent>(null);
  const temporary = session?.kind === "TEMPORARY";
  const maxDays = temporary ? 1 : 30;
  useEffect(() => {
    setCases([]);
    setSelected("");
    setSaved("");
    setTitle("");
    setDays(1);
    setConsent(false);
    intent.current = { title: "", key: "" };
    attachment.current = null;
  }, [session?.owner.owner_id]);
  useEffect(() => {
    if (!session) return;
    const controller = new AbortController();
    api
      .GET("/v1/cases", { signal: controller.signal })
      .then((result) => {
        if (!controller.signal.aborted) setCases(unwrap(result));
      })
      .catch((error) => {
        if (!controller.signal.aborted) setNotice(message(error));
      });
    return () => controller.abort();
  }, [session]);
  return (
    <section className="panel">
      <h2>Keep this investigation</h2>
      {saved ? (
        <p role="status">
          Saved to your case{cases.find(item => item.case_id === saved) ? ` “${cases.find(item => item.case_id === saved)!.title}”` : ""}.{" "}
          <Link href={`/workspace?case=${saved}`}>Open case</Link>
        </p>
      ) : !session ? (
        <>
          <p>
            Save this same image and its analysis history in a case for access after reload. Start a temporary workspace here, or open your persistent workspace.
          </p>
          <div className="actions">
            <button type="button" disabled={busy} onClick={async () => {
              setBusy(true);
              setNotice("");
              try { await createTemporary(); } catch (error) { setNotice(message(error)); }
              finally { setBusy(false); }
            }}>{busy ? "Starting..." : "Start a temporary workspace"}</button>
            <Link href="/workspace" className="button secondary">Unlock workspace</Link>
          </div>
          <p className="muted">Temporary cases expire in at most 24 hours.</p>
          <p role="alert">{notice}</p>
        </>
      ) : (
        <form
          onSubmit={async (event) => {
            event.preventDefault();
            setBusy(true);
            setNotice("");
            try {
              let caseId = selected;
              if (!caseId) {
                if (intent.current.title !== title)
                  intent.current = { title, key: crypto.randomUUID() };
                const created = unwrap(
                  await api.POST("/v1/cases", {
                    headers: {
                      ...auth(""),
                      "Idempotency-Key": intent.current.key,
                    },
                    body: { title, description: "" },
                  }),
                );
                caseId = created.case_id;
                setSelected(caseId);
                setCases((current) =>
                  current.some((value) => value.case_id === caseId)
                    ? current
                    : [...current, created],
                );
              }
              await attachToCase(attachment, caseId, {
                evidence_id: receipt.evidence_id,
                access_token: receipt.access_token,
                retain_days: days,
              }, "");
              setSaved(caseId);
            } catch (error) {
              setNotice(message(error));
            } finally {
              setBusy(false);
            }
          }}
        >
          <label htmlFor="save-case">Save to case</label>
          <select
            id="save-case"
            value={selected}
            disabled={busy}
            onChange={(event) => setSelected(event.target.value)}
          >
            <option value="">Create a new case</option>
            {cases.map((value) => (
              <option key={value.case_id} value={value.case_id}>
                {value.title}
              </option>
            ))}
          </select>
          {!selected && (
            <>
              <label htmlFor="save-case-title">New case name</label>
              <input
                id="save-case-title"
                required
                maxLength={160}
                value={title}
                onChange={(event) => setTitle(event.target.value)}
              />
            </>
          )}
          {temporary && <p className="muted">This case expires with your temporary workspace at {new Date(session.expires_at * 1000).toLocaleString()}. For longer retention, open a persistent workspace before saving.</p>}
          <label htmlFor="save-days">Case retention days</label>
          <input
            id="save-days"
            type="number"
            min={1}
            max={maxDays}
            required
            value={days}
            onChange={(event) => setDays(Number(event.target.value))}
          />
          <label className="check">
            <input
              type="checkbox"
              checked={consent}
              onChange={(event) => setConsent(event.target.checked)}
            />
            I authorize this case to retain the image for this period.
          </label>
          <button disabled={busy || !consent}>
            {busy ? "Saving..." : "Save image to case"}
          </button>
          <p role="alert">{notice}</p>
        </form>
      )}
    </section>
  );
}
