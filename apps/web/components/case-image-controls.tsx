"use client";
import { useEffect, useRef, useState } from "react";
import { apiUrl, auth } from "./api";
import { attachToCase, message, verifiedDownload, type AttachmentIntent } from "./workspace-utils";
import { useWorkspaceSession } from "./workspace-session";
import DownloadFeedback from "./download-feedback";

export default function CaseImageControls({
  caseId,
  evidenceId,
  token,
  changed,
}: {
  caseId: string;
  evidenceId: string;
  token: string;
  changed: () => Promise<void>;
}) {
  const [show, setShow] = useState(false);
  const { session } = useWorkspaceSession();
  const maxDays = session?.kind === "TEMPORARY" ? 1 : 30;
  const attachmentIntent = useRef<AttachmentIntent>(null);
  const [url, setUrl] = useState("");
  const [notice, setNotice] = useState("");
  const [digest, setDigest] = useState("");
  const [busy, setBusy] = useState(false);
  const [days, setDays] = useState(1);
  const [consent, setConsent] = useState(false);
  useEffect(() => {
    if (!show) return;
    const controller = new AbortController();
    let picture = "";
    async function load() {
      try {
        const response = await fetch(
          `${apiUrl}/v1/evidence/${evidenceId}/preview`,
          { headers: auth(token), signal: controller.signal },
        );
        if (!response.ok)
          throw new Error("Preview unavailable or access expired.");
        const bytes = await response.arrayBuffer();
        const digest = Array.from(
          new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)),
          (n) => n.toString(16).padStart(2, "0"),
        ).join("");
        if (digest !== response.headers.get("X-Artifact-SHA256"))
          throw new Error("Preview integrity check failed.");
        if (controller.signal.aborted) return;
        picture = URL.createObjectURL(
          new Blob([bytes], { type: "image/jpeg" }),
        );
        setUrl(picture);
      } catch (e) {
        if (!controller.signal.aborted) setNotice(message(e));
      }
    }
    void load();
    return () => {
      controller.abort();
      if (picture) URL.revokeObjectURL(picture);
    };
  }, [show, evidenceId, token]);
  return (
    <>
      <div className="actions">
        <button
          className="secondary"
          onClick={() => {
            setShow((v) => !v);
            setUrl("");
          }}
        >
          {" "}
          {show ? "Hide preview" : "Show preview"}
        </button>
        <button
          className="secondary"
          disabled={busy}
          onClick={async () => {
            setBusy(true);
            setDigest("");
            try {
              const hash = await verifiedDownload(
                `/v1/evidence/${evidenceId}/content`,
                token,
                "original-image",
              );
              setDigest(hash);
              setNotice("Original downloaded and verified.");
            } catch (e) {
              setNotice(message(e));
            } finally {
              setBusy(false);
            }
          }}
        >
          Download verified original
        </button>
      </div>
      {show && url && (
        <img
          className="preview"
          src={url}
          alt="Sanitized preview of case evidence"
        />
      )}
      <details>
        <summary>Change this image&apos;s case retention</summary>
        <p>
          {maxDays === 1 ? "Access ends no later than the temporary workspace expiry." : "Set case access to 1–30 days from now."} Other grants or original temporary access may retain it longer.
        </p>
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            if (!consent) return;
            setBusy(true);
            setDigest("");
            try {
              await attachToCase(attachmentIntent, caseId, { evidence_id: evidenceId, retain_days: days }, token);
              await changed();
              setConsent(false);
              setNotice("Case retention updated.");
            } catch (e) {
              setNotice(message(e));
            } finally {
              setBusy(false);
            }
          }}
        >
          <label htmlFor={`retain-${evidenceId}`}>
            New case retention days
          </label>
          <input
            id={`retain-${evidenceId}`}
            type="number"
            min={1}
            max={maxDays}
            value={days}
            onChange={(e) => setDays(Number(e.target.value))}
            required
          />
          <label className="check">
            <input
              type="checkbox"
              checked={consent}
              onChange={(e) => setConsent(e.target.checked)}
            />
            I authorize the new retention period for this image.
          </label>
          <button disabled={busy || !consent}>Update case retention</button>
        </form>
      </details>
      <DownloadFeedback message={notice} sha256={digest} />
    </>
  );
}
