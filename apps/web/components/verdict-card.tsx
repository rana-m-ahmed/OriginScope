import type { components } from "../../../packages/contracts/schema";

type Assessment = components["schemas"]["Assessment"];

export default function VerdictCard({
  assessment,
}: {
  assessment: Assessment;
}) {
  const { origin_summary: result, verdict } = assessment;
  if (!result && !verdict) return null;

  return (
    <aside
      className={`outcome-panel outcome-${result?.state.toLowerCase() ?? "unsure"}`}
      aria-label="Origin verdict"
    >
      <p className="outcome-label">Origin assessment</p>
      <h2>{result?.title ?? verdict?.title}</h2>
      <p>{result?.explanation ?? verdict?.explanation}</p>
      {result && result.state !== "PENDING" && (
        <p className="outcome-action">
          <strong>Next step</strong> {result.next_step}
        </p>
      )}
      {verdict && (
        <details>
          <summary>Read the evidence and limits</summary>
          <p>{verdict.explanation}</p>
          <ul>
            {verdict.limitations.map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ul>
        </details>
      )}
    </aside>
  );
}
