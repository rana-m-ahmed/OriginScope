"use client";
import { createContext, useContext, useEffect, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
import { api, auth, setSessionCsrf } from "./api";
import { message, unwrap } from "./workspace-utils";
type Session = components["schemas"]["SessionInfo"];
type WorkspaceSession = {
  session: Session | null;
  loading: boolean;
  error: string;
  unlock: (key: string) => Promise<void>;
  createTemporary: () => Promise<void>;
  lock: () => Promise<void>;
};
const Context = createContext<WorkspaceSession | null>(null);
export function WorkspaceSessionProvider({
  children,
}: {
  children: React.ReactNode;
}) {
  const [session, setSession] = useState<Session | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  function endSession(message = "") {
    setSession(null);
    setSessionCsrf("");
    setError(message);
    window.dispatchEvent(new Event("workspace-ended"));
  }
  useEffect(() => {
    const channel = new BroadcastChannel("originscope-workspace");
    function expired() {
      endSession("Your workspace session ended. Reopen it to continue.");
    }
    channel.onmessage = expired;
    window.addEventListener("workspace-expired", expired);
    return () => {
      channel.close();
      window.removeEventListener("workspace-expired", expired);
    };
  }, []);
  useEffect(() => {
    const controller = new AbortController();
    api
      .GET("/v1/session", { signal: controller.signal })
      .then((result) => {
        if (result.data && !controller.signal.aborted) {
          setSessionCsrf(result.data.csrf_token);
          setSession(result.data);
        }
      })
      .catch(() => {})
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });
    return () => controller.abort();
  }, []);
  async function unlock(key: string) {
    setError("");
    try {
      const value = unwrap(
        await api.POST("/v1/session", { headers: auth(key) }),
      );
      setSessionCsrf(value.csrf_token);
      setSession(value);
    } catch (error) {
      setError(message(error));
      throw error;
    }
  }
  async function createTemporary() {
    setError("");
    const value = unwrap(await api.POST("/v1/session/temporary", {}));
    setSessionCsrf(value.csrf_token);
    setSession(value);
  }
  async function lock() {
    const result = await api.DELETE("/v1/session", { headers: auth("") });
    if (result.error && result.response.status !== 401)
      throw new Error(message(result.error));
    endSession();
    const channel = new BroadcastChannel("originscope-workspace");
    channel.postMessage("locked");
    channel.close();
  }
  return (
    <Context.Provider
      value={{ session, loading, error, unlock, createTemporary, lock }}
    >
      {children}
    </Context.Provider>
  );
}
export function useWorkspaceSession() {
  const context = useContext(Context);
  if (!context) throw new Error("Workspace session provider is required");
  return context;
}
