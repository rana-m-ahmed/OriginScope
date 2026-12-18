"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
import { api } from "./api";
import Icon from "./icons";
import { useWorkspaceSession } from "./workspace-session";
import { useInspection } from "./inspection-session";

type Summary = components["schemas"]["CaseSummary"];

/** Real recent work only: the in-tab inspection and, when unlocked, the latest updated cases. */
export default function ContinuePanel() {
  const { session, loading } = useWorkspaceSession();
  const { evidence, analysis } = useInspection();
  const [cases, setCases] = useState<Summary[] | null>(null);
  useEffect(() => {
    if (!session) {
      setCases(null);
      return;
    }
    const controller = new AbortController();
    api
      .GET("/v1/cases", { signal: controller.signal })
      .then((result) => {
        if (!controller.signal.aborted && result.data)
          setCases([...result.data].sort((a, b) => b.updated_at - a.updated_at).slice(0, 3));
      })
      .catch(() => {});
    return () => controller.abort();
  }, [session]);

  return (
    <div className="continue-panel">
      {evidence && (
        <Link className="continue-item" href="/analyze">
          <Icon name="image" />
          <span>
            <strong>Current inspection</strong>
            <small>
              {evidence.width} × {evidence.height} {evidence.media_type.replace("image/", "").toUpperCase()}
              {analysis ? ` · ${analysis.status === "COMPLETED" ? "complete" : analysis.status.toLowerCase()}` : ""}
            </small>
          </span>
          <Icon name="arrow" size={18} className="continue-arrow" />
        </Link>
      )}
      {session && cases?.map((item) => (
        <Link className="continue-item" key={item.case_id} href={`/workspace?case=${item.case_id}`}>
          <Icon name="cases" />
          <span>
            <strong>{item.title}</strong>
            <small>Updated {new Date(item.updated_at * 1000).toLocaleDateString()}</small>
          </span>
          <Icon name="arrow" size={18} className="continue-arrow" />
        </Link>
      ))}
      {session && cases?.length === 0 && <p className="muted">No cases yet in {session.owner.label}.</p>}
      {!session && !loading && (
        <p className="muted">
          <Icon name="lock" size={16} /> Your workspace is locked. Unlock it to see recent cases.
        </p>
      )}
      <Link className="button secondary" href="/workspace">
        Open your cases <Icon name="arrow" size={18} />
      </Link>
    </div>
  );
}
