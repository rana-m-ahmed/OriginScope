"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
import { api, auth } from "./api";
import { message, unwrap } from "./workspace-utils";
import { useWorkspaceSession } from "./workspace-session";
export default function SaveToCase({
  receipt,
}: {
  receipt: components["schemas"]["UploadReceipt"];
}) {
  const { session } = useWorkspaceSession();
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
          Saved to your case.{" "}
          <Link href={`/workspace?case=${saved}`}>Open case</Link>
        </p>
      ) : !session ? (
        <>
          <p>
            Save the image in a case for access after reload. Unlock your
            workspace, then return to Inspect in this tab.
          </p>
          <Link href="/workspace" className="button secondary">
            Unlock workspace
          </Link>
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
              unwrap(
                await api.POST("/v1/cases/{case_id}/evidence", {
                  params: { path: { case_id: caseId } },
                  headers: auth(""),
                  body: {
                    evidence_id: receipt.evidence_id,
                    access_token: receipt.access_token,
                    retain_days: days,
                  },
                }),
              );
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
          <label htmlFor="save-days">Case retention days</label>
          <input
            id="save-days"
            type="number"
            min={1}
            max={30}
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
