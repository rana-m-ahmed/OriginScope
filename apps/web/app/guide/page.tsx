import Link from "next/link";
import PageHeader from "../../components/page-header";
import Icon from "../../components/icons";

const results = [
  {
    tone: "alert",
    title: "AI detected",
    text: "A valid signed record from a trusted signer declares that the image was created with AI. Read the record for the scope of its claim.",
  },
  {
    tone: "alert",
    title: "Likely AI-generated",
    text: "A valid signed record declares AI creation, or the file's metadata contains an AI generation recipe or generator name, or the detector responses meet the verdict policy's development bands. Metadata can be copied and the detector is uncalibrated, so confirm with the original source when the stakes are high.",
  },
  {
    tone: "caution",
    title: "Possibly AI-generated",
    text: "A weaker or secondary-only detector response, or other qualified evidence, calls for further review. Treat it as a reason to look further, not a conclusion.",
  },
  {
    tone: "caution",
    title: "Conflicting evidence",
    text: "A trusted signed record declares camera capture, but generator traces or a strong detector response point the other way. Later editing, a mislabeled record or a detector error could explain it.",
  },
  {
    tone: "neutral",
    title: "Unclear",
    text: "The checks do not give enough reliable evidence to decide. A low detector score is not evidence of a camera photo: the detector misses many generated images, especially after compression.",
  },
];

export default function Page() {
  return (
    <div className="page-shell guide-page">
      <PageHeader
        eyebrow="Guide"
        title="Guide to image evidence"
        intro="Choose the right check, read the result, and decide what to look for next."
      />
      <div className="guide-layout">
        <nav className="guide-index" aria-label="Guide sections">
          <a href="#checks">Choose a check</a>
          <a href="#result">Read a result</a>
          <a href="#channels">Evidence channels</a>
          <a href="#privacy">Privacy and access</a>
          <a href="#help">Troubleshoot</a>
        </nav>
        <div className="guide-content">
          <section className="guide-section" id="checks">
            <h2>Choose a check</h2>
            <dl className="guide-definitions">
              <div>
                <dt>Quick Check</dt>
                <dd>
                  File fingerprint, signed history, editable tags, AI generator traces and pixel structure. The AI
                  detector runs when it is installed and qualified on this machine.
                </dd>
              </div>
              <div>
                <dt>Deep inspection</dt>
                <dd>
                  Everything in Quick Check, plus JPEG coefficient measurements, repeated-region correspondence and the
                  detector&apos;s response on resized and recompressed copies. Images up to 8 megapixels.
                </dd>
              </div>
            </dl>
            <Link className="button" href="/analyze">
              Inspect an image <Icon name="arrow" size={18} />
            </Link>
          </section>
          <section className="guide-section" id="result">
            <h2>Understand the result</h2>
            <p>The headline is decided in a fixed order. Signed records come first, then generator traces in metadata, then the detector.</p>
            <dl className="guide-definitions result-key">
              {results.map((item) => (
                <div key={item.title} data-tone={item.tone}>
                  <dt>{item.title}</dt>
                  <dd>{item.text}</dd>
                </div>
              ))}
            </dl>
            <p className="scope">
              <Icon name="info" size={18} />
              <span>
                There is no &ldquo;camera photo&rdquo; result. Missing metadata, a missing signed record or a low detector
                score all occur in generated images too.
              </span>
            </p>
          </section>
          <section className="guide-section" id="channels">
            <h2>Evidence channels</h2>
            <p>Each channel answers a different question. They are reported side by side and never added into one score.</p>
            <dl className="guide-definitions">
              <div>
                <dt>Signed history</dt>
                <dd>Whether a Content Credentials record is attached, whether it is bound to these bytes, and whether its signer is trusted. A valid record does not prove the depicted event.</dd>
              </div>
              <div>
                <dt>Editable tags and generator traces</dt>
                <dd>Camera, software and AI labels, plus generation recipes left by AI tools. Anyone can add, copy or remove them.</dd>
              </div>
              <div>
                <dt>Soko-786 detector (Primary)</dt>
                <dd>
                  Soko-786 is the app display name for the unchanged{" "}
                  <a
                    href="https://huggingface.co/OwensLab/commfor-model-224"
                    target="_blank"
                    rel="noreferrer"
                  >
                    OwensLab commfor-224 classifier
                  </a>
                  ; it is not a separately trained model. Its uncalibrated 0–1
                  response and development bands are not probabilities, and
                  the detector misses many generated images.
                </dd>
              </div>
              <div>
                <dt>DINOv3-L LoRA detector (Secondary)</dt>
                <dd>
                  Team-trained rank-16 LoRA detector over a frozen{" "}
                  <a
                    href="https://huggingface.co/timm/vit_large_patch16_dinov3.lvd1689m"
                    target="_blank"
                    rel="noreferrer"
                  >
                    DINOv3-L backbone
                  </a>{" "}
                  (step 4,687 EMA), evaluated on five aligned native 256 px
                  crops without resizing. Runs alongside Soko-786 for
                  independent cross-detector corroboration without summing
                  scores; NB-9 measured strong ranking (T2 AUC 0.9874, T3 AUC
                  0.9739) alongside 15.2%/5.8% T3 false-positive rates at
                  nominal 5%/1% R-cal targets.
                </dd>
              </div>
              <div>
                <dt>Pixels and processing</dt>
                <dd>Measurements of detail, compression and repeated regions. They describe the file and have no camera or AI threshold.</dd>
              </div>
              <div>
                <dt>Reviewer notes</dt>
                <dd>Human statements. They are always labelled as unverified and kept apart from automated findings.</dd>
              </div>
            </dl>
          </section>
          <section className="guide-section" id="privacy">
            <h2>Privacy, access and retention</h2>
            <p>
              The OriginScope server processes your image. Your original stays intact. Reports can contain a display copy of the image and notes
              you choose to include.
            </p>
            <dl className="guide-definitions">
              <div>
                <dt>Temporary inspection</dt>
                <dd>
                  Access lasts up to 24 hours. Reloading or closing the tab clears the key held in memory. Save important work to a case first.
                </dd>
              </div>
              <div>
                <dt>Private case</dt>
                <dd>
                  Set retention from 1 to 30 days. Your local administrator supplies the key. Lock the workspace when you finish on a shared
                  computer.
                </dd>
              </div>
              <div>
                <dt>Temporary workspace</dt>
                <dd>
                  Start without an administrator key. The server stores cases,
                  notes, reports and image grants for up to 24 hours in an
                  HttpOnly-cookie session; ending it deletes the workspace
                  immediately. Secrets are not written to local storage.
                </dd>
              </div>
              <div>
                <dt>Removing evidence</dt>
                <dd>
                  Removing a case ends its retention grants. An image can remain accessible through a different live grant or its temporary lifetime.
                </dd>
              </div>
            </dl>
          </section>
          <section className="guide-section" id="help">
            <h2>When a check is interrupted</h2>
            <p>
              Keep the tab open and use Retry after a failed upload. A partial result includes the checks that finished. If you contact your
              administrator, share the error&apos;s trace identifier.
            </p>
            <Link className="text-link" href="/workspace">
              Open your workspace <Icon name="arrow" size={16} />
            </Link>
          </section>
        </div>
      </div>
    </div>
  );
}
