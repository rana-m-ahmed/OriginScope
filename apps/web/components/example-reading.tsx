import data from "./example-reading.json";
export default function ExampleReading() {
  return (
    <article className="paper" aria-label="Saved example inspection">
      <div>
        <div>
          <small>Result · Quick Check</small>
          <h3>{data.title}</h3>
        </div>
        <img
          loading="lazy"
          src="/samples/blue.png"
          width="1050"
          height="690"
          alt="Inspected sample"
        />
      </div>
      <p>{data.explanation}</p>
      <h4>Evidence in favour</h4>
      <p>No completed check directly supports AI generation.</p>
      <h4>Evidence against</h4>
      <p>No completed check directly challenges AI generation.</p>
      <details>
        <summary>View sample report details</summary>
        <p>{data.scope}</p>
        <p>{data.next}</p>
        <small>
          {data.schema} · {data.reader}
        </small>
      </details>
    </article>
  );
}
