"use client";
import Link from "next/link";

export default function ErrorPage({ reset }: { reset: () => void }) {
  return (
    <section className="route-state" role="alert">
      <p className="eyebrow">Something went wrong</p>
      <h1>This view couldn’t load.</h1>
      <p>Retry this view or start a fresh image inspection.</p>
      <div className="actions">
        <button onClick={reset}>Try again</button>
        <Link className="button secondary" href="/analyze">
          Inspect an image
        </Link>
      </div>
    </section>
  );
}
