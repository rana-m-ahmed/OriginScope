import Link from "next/link";

export default function NotFound() {
  return (
    <section className="panel route-state">
      <h1>This page could not be found.</h1>
      <p>
        The address may have changed. Start a new inspection or open your saved
        cases.
      </p>
      <div className="actions">
        <Link className="button" href="/analyze">
          Inspect an image
        </Link>
        <Link className="button secondary" href="/workspace">
          Open workspace
        </Link>
      </div>
    </section>
  );
}
