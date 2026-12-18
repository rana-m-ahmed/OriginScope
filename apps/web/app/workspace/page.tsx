import PrivateWorkspace from "../../components/private-workspace";
import PageHeader from "../../components/page-header";

export default function Page() {
  return (
    <div className="page-shell">
      <PageHeader
        eyebrow="Cases"
        title="Private cases"
        intro="Keep images, reviewer notes and report revisions together, with retention you control."
      />
      <PrivateWorkspace />
    </div>
  );
}
