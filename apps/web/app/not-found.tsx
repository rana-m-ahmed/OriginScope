import Link from "next/link";
import { BrandMark } from "../components/brand";

export default function NotFound() {
  return (
    <section className="route-state">
      <BrandMark size={44} />
      <p className="eyebrow">404</p>
      <h1>This page could not be found.</h1>
      <p>The address may have changed. Start a new inspection or read the guide.</p>
      <div className="actions">
        <Link className="button" href="/analyze">
          Inspect an image
        </Link>
        <Link className="button secondary" href="/guide">
          Read the guide
        </Link>
      </div>
    </section>
  );
}
