"use client";
import Link from "next/link";
import {
  createContext,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { useWorkspaceSession } from "./workspace-session";

const Context = createContext<{
  grant: (id: string, token: string) => void;
  token: (id: string) => string;
  epoch: number;
} | null>(null);
export function ReportAccessProvider({
  children,
}: {
  children: React.ReactNode;
}) {
  const grants = useRef(new Map<string, string>());
  const [epoch, setEpoch] = useState(0);
  const { session } = useWorkspaceSession();
  const previousSession = useRef(session);
  useEffect(() => {
    if (previousSession.current && previousSession.current.owner.owner_id !== session?.owner.owner_id) {
      grants.current.clear();
      setEpoch((n) => n + 1);
    }
    previousSession.current = session;
  }, [session]);
  useEffect(() => {
    const clear = () => {
      grants.current.clear();
      setEpoch((n) => n + 1);
    };
    const channel = new BroadcastChannel("originscope-workspace");
    channel.onmessage = clear;
    window.addEventListener("workspace-expired", clear);
    return () => {
      channel.close();
      window.removeEventListener("workspace-expired", clear);
      grants.current.clear();
    };
  }, []);
  const value = useMemo(
    () => ({
      epoch,
      token: (id: string) => grants.current.get(id) || "",
      grant: (id: string, token: string) => {
        if (grants.current.size >= 12)
          grants.current.delete(grants.current.keys().next().value!);
        grants.current.set(id, token);
      },
    }),
    [epoch],
  );
  return <Context.Provider value={value}>{children}</Context.Provider>;
}
export function useReportAccess() {
  const value = useContext(Context);
  if (!value) throw new Error("Report access provider required");
  return value;
}
export function OpenReport({
  id,
  token,
  children = "Open visual report",
}: {
  id: string;
  token: string;
  children?: React.ReactNode;
}) {
  const access = useReportAccess();
  return (
    <Link
      className="report-open-link"
      href={`/reports/${id}`}
      onClick={() => access.grant(id, token)}
    >
      {children}
    </Link>
  );
}
