import type { components } from "../../../packages/contracts/schema";
import Icon, { type IconName } from "./icons";

type Assessment = components["schemas"]["Assessment"];

const glyph: Record<string, IconName> = {
  likely_ai_generated: "alert",
  possibly_ai_generated: "alert",
  conflicting: "alert",
  unsure: "info",
  pending: "clock",
};

const agreementCopy: Record<string, string> = {
  BOTH_ELEVATED: "Aligned elevated",
  BOTH_LOW: "Aligned low",
  PRIMARY_ONLY: "CF-224 higher",
  SECONDARY_ONLY: "FVT-639 higher",
  SPLIT_SIGNAL: "Split response",
};

function meterTone(band: string | null | undefined) {
  if (band === "STRONG" || band === "ELEVATED") return "alert";
  if (band === "WEAK") return "caution";
  return "neutral";
}

export default function VerdictCard({ assessment }: { assessment: Assessment }) {
  const { origin_summary: result, verdict } = assessment;
  if (!result && !verdict) return null;
  const state = result?.state.toLowerCase() ?? "unsure";
  const band = verdict?.detector_band;
  const score = verdict?.detector_score;
  const secBand = verdict?.secondary_detector_band;
  const secScore = verdict?.secondary_detector_score;
  const agreement = verdict?.detector_agreement;
  const hasPrimary = !!band && typeof score === "number";
  const hasSecondary = !!secBand && typeof secScore === "number";
  return (
    <aside className={`outcome-panel outcome-${state}`} aria-label="Origin verdict">
      <div className="outcome-head">
        <span className="outcome-glyph">
          <Icon name={glyph[state] ?? "info"} size={22} />
        </span>
        <p className="outcome-label">Origin assessment</p>
        {(hasPrimary || hasSecondary) && (
          <div className="outcome-bands">
            {hasPrimary && (
              <span className="outcome-band" title="Primary detector operating band, not a probability">
                CF-224 {band.toLowerCase()} · {score.toFixed(2)}
              </span>
            )}
            {hasSecondary && (
              <span className="outcome-band" title="Secondary detector operating band, not a probability">
                FVT-639 {secBand.toLowerCase()} · {secScore.toFixed(2)}
              </span>
            )}
            {agreement && agreementCopy[agreement] && (
              <span className="outcome-band outcome-band-consensus">{agreementCopy[agreement]}</span>
            )}
          </div>
        )}
      </div>
      <h2>{result?.title ?? verdict?.title}</h2>
      <p className="outcome-explanation">{result?.explanation ?? verdict?.explanation}</p>
      {(hasPrimary || hasSecondary) && (
        <div className="dual-detector-strip" aria-label="Detector responses">
          {hasPrimary && (
            <div className={`detector-meter tone-${meterTone(band)}`}>
              <div className="detector-meter-head">
                <strong>CF-224</strong>
                <span>Primary · commfor-224</span>
                <span className="detector-meter-score tabular">
                  {score.toFixed(2)} · {band.toLowerCase()}
                </span>
              </div>
              <div
                className="detector-meter-track"
                role="img"
                aria-label={`CF-224 response ${score.toFixed(2)} on a 0 to 1 uncalibrated scale`}
              >
                <span className="detector-meter-fill" style={{ width: `${Math.round(score * 100)}%` }} />
              </div>
            </div>
          )}
          {hasSecondary && (
            <div className={`detector-meter tone-${meterTone(secBand)}`}>
              <div className="detector-meter-head">
                <strong>FVT-639</strong>
                <span>Secondary · DINOv3-L LoRA</span>
                <span className="detector-meter-score tabular">
                  {secScore.toFixed(2)} · {secBand.toLowerCase()}
                </span>
              </div>
              <div
                className="detector-meter-track"
                role="img"
                aria-label={`FVT-639 response ${secScore.toFixed(2)} on a 0 to 1 uncalibrated scale`}
              >
                <span className="detector-meter-fill" style={{ width: `${Math.round(secScore * 100)}%` }} />
              </div>
            </div>
          )}
        </div>
      )}
      {result && result.state !== "PENDING" && (
        <p className="outcome-action">
          <Icon name="arrow" size={18} />
          <span>
            <strong>Next step</strong> {result.next_step}
          </span>
        </p>
      )}
      {verdict && (
        <details className="outcome-limits">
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
