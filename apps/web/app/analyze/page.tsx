import Workbench from "../../components/workbench";
import ServiceStatus from "../../components/service-status";
export default function Page() {
  return (
    <>
      <div className="page-heading">
        <p className="eyebrow">Image inspection</p>
        <h1>What can this image tell you?</h1>
        <p className="intro">
          Choose an image, follow the checks and explore the findings.
        </p>
      </div>
      <ServiceStatus />
      <Workbench />
    </>
  );
}
