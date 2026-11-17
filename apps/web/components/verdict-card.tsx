import type { components } from "../../../packages/contracts/schema";
export default function VerdictCard({
  verdict,
}: {
  verdict?: components["schemas"]["OriginVerdict"] | null;
}) {
  if (!verdict) return null;
  return (
    <aside
      className={`verdict verdict-${verdict.color.toLowerCase()}`}
      aria-label="Origin verdict"
    >
      <h2>Verdict: {verdict.title}</h2>
      <p>{verdict.explanation}</p>
      <p className="muted">
        A declaration is a statement about the image&apos;s history. Detector
        scores remain uncalibrated.
      </p>
      <details>
        <summary>Verdict evidence and limits</summary>
        <p>
          Policy: {verdict.policy_id}. Signer trust:{" "}
          {verdict.signer_trust.replaceAll("_", " ")}.
        </p>
        <p className="hash">
          Finding references:{" "}
          {verdict.finding_ids.join(", ") || "No completed origin finding"}
        </p>
        <ul>
          {verdict.limitations.map((line) => (
            <li key={line}>{line}</li>
          ))}
        </ul>
      </details>
    </aside>
  );
}
