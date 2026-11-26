"use client";
import Link from "next/link";
export default function ErrorPage({ reset }: { reset: () => void }) {
  return (
    <section className="panel route-state">
      <h1>This view couldn’t load.</h1>
      <p>
        Your saved cases are available in the workspace. Retry this view or
        return to your investigations.
      </p>
      <div className="actions">
        <button onClick={reset}>Try again</button>
        <Link className="button secondary" href="/workspace">
          Open workspace
        </Link>
      </div>
    </section>
  );
}
