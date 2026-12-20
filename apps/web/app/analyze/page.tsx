"use client";

import { useInspection } from "../../components/inspection-session";
import Workbench from "../../components/workbench";
import ServiceStatus from "../../components/service-status";
import PageHeader from "../../components/page-header";

export default function Page() {
  const { evidence } = useInspection();
  return (
    <div className="page-shell">
      <PageHeader
        eyebrow={evidence ? "Inspection workspace" : "Inspect an image"}
        title={evidence ? "Image analysis" : "Inspect an image"}
        intro={
          evidence
            ? undefined
            : "Start with the earliest copy you have. Sharing an image can strip its source records."
        }
      />
      <ServiceStatus />
      <Workbench />
    </div>
  );
}
