import Link from "next/link";
export default function NotFound() {
  return (
    <section className="empty-state">
      <h1>This page could not be found.</h1>
      <p>Return to your workspace or start a new inspection.</p>
      <Link className="button" href="/workspace">
        Open workspace
      </Link>
      <Link className="text-link" href="/analyze">
        Inspect an image
      </Link>
    </section>
  );
}
