import Workbench from "../../components/workbench";
import ServiceStatus from "../../components/service-status";
import PageHeader from "../../components/page-header";

export default function Page() {
  return (
    <div className="page-shell">
      <PageHeader
        eyebrow="Inspect"
        title="Inspect an image"
        intro="Choose an image and a depth. Follow the checks, then read each evidence channel and its limits."
      />
      <ServiceStatus />
      <Workbench />
    </div>
  );
}
