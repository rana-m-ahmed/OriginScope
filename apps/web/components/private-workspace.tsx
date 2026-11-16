"use client";
import { useRef, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
import { api, auth } from "./api";
import { message, unwrap } from "./workspace-utils";
import CaseManager from "./case-manager";

export default function PrivateWorkspace() {
  const [input, setInput] = useState("");
  const [session, setSession] = useState<{ token: string; owner: components["schemas"]["OwnerInfo"] } | null>(null);
  const [busy, setBusy] = useState(false); const [error, setError] = useState(""); const epoch = useRef(0);
  async function connect(event: React.FormEvent) {
    event.preventDefault(); const current = ++epoch.current; setBusy(true); setError("");
    try { const owner = unwrap(await api.GET("/v1/owner", { headers: auth(input.trim()) })); if (current === epoch.current) { setSession({ token: input.trim(), owner }); setInput(""); } }
    catch (e) { if (current === epoch.current) setError(message(e)); }
    finally { if (current === epoch.current) setBusy(false); }
  }
  if (!session) return <section className="panel"><h2>Open your private workspace</h2><p>Create a local owner key using the setup instructions in README. Paste that key here; it is never saved in browser storage or placed in a URL.</p><form onSubmit={connect}><label htmlFor="owner-key">Workspace key</label><input id="owner-key" type="password" autoComplete="off" value={input} onChange={e => setInput(e.target.value)} required disabled={busy} /><button disabled={busy || !input.trim()}>Open workspace</button></form><p role="alert">{error}</p></section>;
  return <><section className="panel row"><div><h2>{session.owner.label}</h2><p>Key expires {new Date(session.owner.key_expires_at * 1000).toLocaleString()}.</p></div><button className="secondary" onClick={() => { epoch.current++; setSession(null); setInput(""); setBusy(false); }}>Lock workspace</button></section><CaseManager token={session.token} /></>;
}
