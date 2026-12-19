import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import path from "node:path";
import reading from "./example-reading.json";

/** Public QA illustration, sourced from the checked-in report fixture at build time. */
export default async function ExampleReading() {
  const raw = await readFile(path.resolve(process.cwd(), "../../docs/implementation_reports/sample-consumer-report/report.json"));
  if (createHash("sha256").update(raw).digest("hex") !== reading.fixture_sha256)
    throw new Error("Example report fixture changed. Rebuild the saved example reading.");
  const { display_image: image } = JSON.parse(raw.toString("utf8"));
  if (image.encoding !== "base64-jpeg" || createHash("sha256").update(Buffer.from(image.data, "base64")).digest("hex") !== reading.image_sha256)
    throw new Error("Example report picture failed validation.");
  const supporting = reading.observations.filter(item => item.direction === "support");
  const challenging = reading.observations.filter(item => item.direction === "challenge");
  return (
    <figure className="example-reading">
      <figcaption>Example report · Archived QA illustration</figcaption>
      <div className="example-result">
        <div>
          <small>01 / Result</small>
          <h3>{reading.title}</h3>
          <p>{reading.scope}</p>
        </div>
        <img src={`data:image/jpeg;base64,${image.data}`} alt="Illustrative mountain scene examined in the archived QA report" width="720" height="480" loading="lazy" />
      </div>
      <div className="example-findings">
        <div>
          <small>02 / Evidence in favour</small>
          {supporting.map(item => <div key={item.title}><strong>{item.title}</strong><p>{item.observation}</p></div>)}
          {!supporting.length && <p>No completed check directly supports AI generation.</p>}
        </div>
        <div>
          <small>03 / Evidence against</small>
          {challenging.map(item => <div key={item.title}><strong>{item.title}</strong><p>{item.observation}</p></div>)}
          {!challenging.length && <p>No completed check directly challenges AI generation. The origin may still be uncertain.</p>}
        </div>
      </div>
      <p className="example-limit">{supporting[0]?.limitation || reading.explanation}</p>
    </figure>
  );
}
