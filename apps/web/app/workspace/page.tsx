import PrivateWorkspace from "../../components/private-workspace";
export default function Page() {
  return (
    <>
      <div className="page-heading">
        <h1>Your investigations.</h1>
        <p className="intro">
          Keep images, notes and report revisions together in a case.
        </p>
      </div>
      <PrivateWorkspace />
    </>
  );
}
