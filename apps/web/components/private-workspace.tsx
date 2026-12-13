"use client";
import { useState } from "react";
import { useWorkspaceSession } from "./workspace-session";
import CaseManager from "./case-manager";
import { message } from "./workspace-utils";

export default function PrivateWorkspace({
  view = "cases",
}: {
  view?: "cases" | "benchmarks";
}) {
  const { session, loading, error, unlock, createTemporary, lock } =
    useWorkspaceSession();
  const [key, setKey] = useState("");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  if (loading)
    return (
      <section className="panel" role="status">
        Restoring your workspace...
      </section>
    );
  if (!session)
    return (
      <div className="workspace-entry">
        <section className="panel unlock-panel">
          <h2>Start your workspace</h2>
          <p>
            Start a temporary workspace now, or open a persistent private
            workspace with a key from your local administrator.
          </p>
          <button
            type="button"
            className="secondary"
            disabled={busy}
            onClick={async () => {
              setBusy(true);
              setNotice("");
              try {
                await createTemporary();
              } catch (error) {
                setNotice(message(error));
              } finally {
                setBusy(false);
              }
            }}
          >
            {busy ? "Starting..." : "Start a temporary workspace"}
          </button>
          <p className="muted">
            No key or signup needed. It works in this browser for up to 24
            hours; its cases and saved work are automatically deleted when it
            expires. Your access cookie is HttpOnly and secrets are not saved
            in local storage.
          </p>
          <hr />
          <h3>Already have a private workspace?</h3>
          <p>
            Use the private key from your local administrator to unlock this
            workspace.
          </p>
          <form
            onSubmit={async (event) => {
              event.preventDefault();
              setBusy(true);
              setNotice("");
              try {
                await unlock(key.trim());
                setKey("");
              } catch (error) {
                setNotice(message(error));
              } finally {
                setBusy(false);
              }
            }}
          >
            <label htmlFor="owner-key">Workspace key</label>
            <input
              id="owner-key"
              type="password"
              autoComplete="off"
              value={key}
              onChange={(event) => setKey(event.target.value)}
              required
              disabled={busy}
              aria-describedby="unlock-help"
            />
            <p id="unlock-help" className="muted">
              This browser can restore your workspace after reload. Lock it when
              you finish on a shared computer.
            </p>
            <button disabled={busy || !key.trim()}>
              {busy ? "Unlocking..." : "Open workspace"}
            </button>
          </form>
          <p role="alert">{notice || error}</p>
          <details>
            <summary>Need a persistent workspace?</summary>
            <p>
              The local administrator creates a key with{" "}
              <code>python -m scripts.create_owner</code>. Ask them for your
              key, then paste it above.
            </p>
          </details>
        </section>
        <aside className="entry-context">
          <h2>
            {view === "benchmarks"
              ? "Evaluate a dataset"
              : "Keep a record of your work"}
          </h2>
          {view === "benchmarks" ? (
            <p>
              Register images, review dataset checks and run repeatable
              development evaluations. Results apply to the selected dataset.
            </p>
          ) : (
            <p>
              Group related images, add reviewer notes and keep report revisions
              together. Save a temporary inspection before reloading.
            </p>
          )}
        </aside>
      </div>
    );
  return (
    <>
      <section className="workspace-identity row">
        <div>
          <h2>{session.owner.label}</h2>
          <details className="session-details">
            <summary>Session details</summary>
            <p className="muted">
              {session.kind === "TEMPORARY"
                ? "This temporary workspace and its saved data expire at "
                : "Session available until "}
              {new Date(session.expires_at * 1000).toLocaleTimeString([], {
                hour: "2-digit",
                minute: "2-digit",
              })}
              {session.kind === "TEMPORARY"
                ? ". Ending it now deletes its cases, notes, reports and images uploaded in this workspace."
                : ". Inactivity can require another unlock."}
            </p>
          </details>
        </div>
        <button
          className="secondary"
          disabled={busy}
          onClick={async () => {
            setBusy(true);
            try {
              await lock();
            } catch (error) {
              setNotice(message(error));
            } finally {
              setBusy(false);
            }
          }}
        >
          {session.kind === "TEMPORARY"
            ? "End temporary workspace"
            : "Lock workspace"}
        </button>
        <p role="alert">{notice}</p>
      </section>
      <CaseManager token="" mode={view} />
    </>
  );
}
