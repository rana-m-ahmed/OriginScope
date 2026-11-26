import Workbench from "../../components/workbench";
import ServiceStatus from "../../components/service-status";
export default function Page() {
  return (
    <>
      <div className="page-heading">
        <h1>Inspect an image</h1>
        <p className="intro">
          Choose an image, follow the checks and explore the findings.
        </p>
      </div>
      <ServiceStatus />
      <Workbench />
    </>
  );
}
