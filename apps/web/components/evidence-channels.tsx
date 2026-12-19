import type { components } from "../../../packages/contracts/schema";
import Icon, { type IconName } from "./icons";

type Analysis = components["schemas"]["Analysis"];
type Finding = Analysis["findings"][number];
export type Tone = "verified" | "neutral" | "caution" | "alert" | "processing" | "muted";

type Channel = {
  stage: string;
  claim?: string;
  method?: string;
  title: string;
  icon: IconName;
  read: (finding: Finding, analysis: Analysis) => { tone: Tone; state: string; detail: string };
};

const text = (value: unknown) => (typeof value === "string" ? value : "");
const count = (value: unknown) => (typeof value === "number" && Number.isFinite(value) ? value : 0);
const generative = /digitalsourcetype\/(compositeWith)?trainedAlgorithmicMedia$/;

/** Channel order follows the evidence hierarchy: custody, signed history, editable claims, measurements. */
const channels: Channel[] = [
  {
    stage: "integrity",
    claim: "BYTE_INTEGRITY",
    title: "File integrity",
    icon: "fingerprint",
    read: () => ({
      tone: "verified",
      state: "Bytes match upload",
      detail: "The stored original is unchanged since upload. This says nothing about how the image was made.",
    }),
  },
  {
    stage: "c2pa",
    claim: "PROVENANCE_PRESENCE",
    title: "Signed history",
    icon: "signature",
    read: (finding) => {
      const value = finding.value;
      if (value.presence === "ABSENT")
        return { tone: "neutral", state: "None attached", detail: "Sharing often removes signed history. Its absence is neutral." };
      if (value.validation === "VALID")
        return value.trust === "TRUSTED_UNDER_POLICY"
          ? { tone: "verified", state: "Valid · trusted signer", detail: "The signature matches this file and the signer is on the trust list. It does not verify the depicted event." }
          : { tone: "caution", state: "Valid · signer not trusted", detail: "The signature matches this file, but the signer is not on the configured trust list." };
      if (value.validation === "INVALID")
        return { tone: "alert", state: "Invalid", detail: "The record's signature or its binding to this file failed validation." };
      return { tone: "caution", state: "Not validated", detail: "The record could not be validated under this policy." };
    },
  },
  {
    stage: "metadata",
    claim: "METADATA_DECLARED",
    title: "Editable tags",
    icon: "tag",
    read: (finding) => {
      const fields = (finding.value.fields ?? {}) as Record<string, unknown>;
      const total = Object.keys(fields).length;
      const ai = Object.entries(fields).some(([key, v]) => key.endsWith("DigitalSourceType") && generative.test(text(v)));
      if (ai) return { tone: "caution", state: "AI label present", detail: "An editable tag declares generative AI use. Tags can be copied or changed." };
      return total
        ? { tone: "neutral", state: `${total} field${total === 1 ? "" : "s"} read`, detail: "Camera and software tags are editable declarations, not verified history." }
        : { tone: "neutral", state: "No tags found", detail: "Tags often disappear when an image is saved or shared." };
    },
  },
  {
    stage: "generator_traces",
    claim: "GENERATOR_TRACE",
    title: "Generator traces",
    icon: "trace",
    read: (finding) => {
      const generation = count(finding.value.generation_traces);
      const editing = count(finding.value.editing_traces);
      if (generation)
        return {
          tone: "alert",
          state: finding.value.structured_recipe ? "Generation recipe found" : "Generator named",
          detail: "AI image software left entries in the metadata. Cameras do not write these, but they can be copied.",
        };
      if (editing) return { tone: "caution", state: "AI editing label", detail: "A label says generative AI edited part of the image." };
      return { tone: "neutral", state: "None found", detail: "Re-export and sharing usually strip these entries, so absence says little." };
    },
  },
  {
    stage: "cf224",
    claim: "MODEL_ORIGIN_SIGNAL",
    method: "commfor-224",
    title: "Soko-786 AI detector (Primary)",
    icon: "detector",
    read: (finding, analysis) => {
      const score = finding.value.sigmoid_score;
      const band = analysis.assessment.verdict?.detector_band;
      const shown = typeof score === "number" ? score.toFixed(2) : "—";
      const tone: Tone = band === "STRONG" || band === "ELEVATED" ? "alert" : band === "WEAK" ? "caution" : "neutral";
      const label = band ? `${band.charAt(0)}${band.slice(1).toLowerCase()} · ${shown}` : `Score ${shown}`;
      return {
        tone,
        state: label,
        detail:
          band === "LOW"
            ? "A low score does not indicate a camera photo. The detector misses many generated images."
            : "Uncalibrated 0–1 response from Soko-786, the display name for the unchanged OwensLab commfor-224 classifier; not a probability.",
      };
    },
  },
  {
    stage: "dinov3",
    claim: "MODEL_ORIGIN_SIGNAL",
    method: "dinov3l-lora",
    title: "DINOv3-L LoRA detector (Secondary)",
    icon: "detector",
    read: (finding, analysis) => {
      const score = finding.value.sigmoid_score;
      const band = analysis.assessment.verdict?.secondary_detector_band;
      const shown = typeof score === "number" ? score.toFixed(2) : "—";
      const tone: Tone = band === "STRONG" || band === "ELEVATED" ? "alert" : band === "WEAK" ? "caution" : "neutral";
      const label = band ? `${band.charAt(0)}${band.slice(1).toLowerCase()} · ${shown}` : `Score ${shown}`;
      return {
        tone,
        state: label,
        detail:
          band === "LOW"
            ? "Low 5-crop native-resolution response from the team-trained DINOv3-L LoRA model; does not prove camera capture."
            : "Uncalibrated 0–1 5-crop response from DINOv3-L LoRA (step 4,687 EMA); used for secondary corroboration and review.",
      };
    },
  },
  {
    stage: "technical",
    title: "Pixels and encoding",
    icon: "pixels",
    read: () => ({ tone: "neutral", state: "Measured", detail: "Encoding and pixel detail describe the file. They have no camera or AI threshold." }),
  },
  {
    stage: "jpeg_coefficients",
    claim: "JPEG_COEFFICIENT_CONTEXT",
    title: "JPEG compression history",
    icon: "layers",
    read: () => ({ tone: "neutral", state: "Measured", detail: "Experimental grid measurements. Ordinary re-saves produce similar traces." }),
  },
  {
    stage: "copy_move",
    claim: "REGION_CORRESPONDENCE",
    title: "Repeated regions",
    icon: "inspect",
    read: (finding) => {
      const pairs = Array.isArray(finding.value.region_pairs) ? finding.value.region_pairs.length : 0;
      return pairs
        ? { tone: "caution", state: `${pairs} matching pair${pairs === 1 ? "" : "s"}`, detail: "Parts of the image look alike. Copying and natural repetition both match." }
        : { tone: "neutral", state: "No match", detail: "Small, smooth or rotated edits can escape this check." };
    },
  },
  {
    stage: "stability",
    claim: "PROCESSING_SENSITIVITY",
    title: "Processing sensitivity",
    icon: "lab",
    read: () => ({ tone: "neutral", state: "Compared", detail: "The detector re-read processed copies of the same image. They are not independent votes." }),
  },
];

const stageStates: Record<string, string> = {
  QUEUED: "Waiting",
  RUNNING: "Running",
  UNSUPPORTED: "Unavailable",
  NOT_APPLICABLE: "Not applicable",
  ERROR: "Needs attention",
  CANCELLED: "Cancelled",
};

export const toneIcon: Record<Tone, IconName> = {
  verified: "check",
  neutral: "minus",
  caution: "alert",
  alert: "alert",
  processing: "clock",
  muted: "minus",
};

type Row = { channel: Channel; tone: Tone; state: string; detail: string; findingId?: string };

export default function EvidenceChannels({ analysis, onFinding }: { analysis: Analysis; onFinding?: (id: string) => void }) {
  const rows = channels.flatMap<Row>((channel) => {
    const stage = analysis.stages.find((item) => item.name === channel.stage);
    if (!stage) return [];
    const finding = analysis.findings.find((item) =>
      channel.claim
        ? item.claim_type === channel.claim && (!channel.method || item.method_id === channel.method)
        : item.method_id === "bounded-raster-diagnostics",
    );
    if (stage.status === "COMPLETED" && finding)
      return [{ channel, ...channel.read(finding, analysis), findingId: finding.finding_id }];
    const running = stage.status === "QUEUED" || stage.status === "RUNNING";
    return [
      {
        channel,
        tone: running ? "processing" : "muted",
        state: stageStates[stage.status] ?? stage.status.toLowerCase(),
        detail: running
          ? "This check has not finished yet."
          : stage.reason_code
            ? `No result: ${stage.reason_code.replaceAll("_", " ").toLowerCase()}.`
            : "No result. An unavailable check is not evidence either way.",
      },
    ];
  });
  if (!rows.length) return null;
  return (
    <section className="evidence-channels" aria-labelledby={`channels-${analysis.analysis_id}`}>
      <div className="channels-head">
        <h3 id={`channels-${analysis.analysis_id}`}>Evidence channels</h3>
        <p>Each channel is read on its own. They are not added together.</p>
      </div>
      <ul>
        {rows.map((row) => (
          <li key={row.channel.stage} className={`channel tone-${row.tone}`}>
            <span className="channel-icon">
              <Icon name={row.channel.icon} />
            </span>
            <div className="channel-copy">
              <strong>{row.channel.title}</strong>
              <span>{row.detail}</span>
              {row.findingId && onFinding && analysis.assessment.review?.panels.some(panel => panel.finding_ids.includes(row.findingId!)) && (
                <button className="channel-inspect" type="button" onClick={() => onFinding(row.findingId!)}>
                  Inspect finding <Icon name="arrow" size={14} />
                  <span className="sr-only"> for {row.channel.title}</span>
                </button>
              )}
            </div>
            <span className={`chip chip-${row.tone}`}>
              <Icon name={toneIcon[row.tone]} size={14} />
              {row.state}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}
