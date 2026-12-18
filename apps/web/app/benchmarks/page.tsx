import PrivateWorkspace from "../../components/private-workspace";
import PageHeader from "../../components/page-header";

export default function Page() {
  return (
    <div className="page-shell">
      <PageHeader
        eyebrow="Benchmark Lab"
        title="Benchmark Lab"
        intro="Register a dataset, review its admission checks and run frozen, reproducible development evaluations."
      />
      <PrivateWorkspace view="benchmarks" />
    </div>
  );
}
