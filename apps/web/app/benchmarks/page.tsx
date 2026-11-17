import PrivateWorkspace from "../../components/private-workspace";
export default function Page() {
  return (
    <>
      <div className="page-heading">
        <p className="eyebrow">Advanced evaluation</p>
        <h1>Put the model to the test.</h1>
        <p className="intro">
          Register datasets, inspect admission checks and run reproducible
          development evaluations.
        </p>
      </div>
      <PrivateWorkspace view="benchmarks" />
    </>
  );
}
