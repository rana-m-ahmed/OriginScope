function phase(value: unknown): number[] | undefined {
  if (Array.isArray(value) && value.length === 2 &&
      value.every(n => Number.isInteger(n) && n >= 0 && n < 8)) return value;
}

export default function JpegGridView({ assessment }: { assessment: Record<string, unknown> }) {
  const selected = phase(assessment.phase);
  const windows = Array.isArray(assessment.windows) ? assessment.windows.slice(0, 4) : [];
  const axis = Array.from({length: 8}, (_, i) => i);
  return (
    <figure className="jpeg-phase-figure">
      {selected && (
        <svg viewBox="0 0 120 120" width="135" aria-hidden="true">
          {axis.map(i => <g key={i} fontSize="8" fill="currentColor" textAnchor="middle">
            <text x={24 + i * 12} y="12">{i}</text>
            <text x="10" y={27 + i * 12}>{i}</text>
            {axis.map(j => <circle key={j} cx={24 + i * 12} cy={24 + j * 12}
              r={selected[0] === i && selected[1] === j ? 5 : 1.5} fill="currentColor" />)}
          </g>)}
        </svg>
      )}
      <figcaption>
        {selected && <p>Possible earlier grid at ({selected.join(", ")}). Count right and down from the top left of the encoded image. The pattern repeats every eight pixels.</p>}
        {windows.length > 0 && <details>
          <summary>Grid measurements in four corners</summary>
          <ul>{windows.map((item, i) => {
            const measured = phase(item?.phase);
            return <li key={i}>{["Upper left", "Upper right", "Lower left", "Lower right"][i]}
              {" · "}{measured ? "(" + measured.join(", ") + ")" : "Too little signal"}</li>;
          })}</ul>
          <p>Each corner shows the best fit in that sample. Agreement and signal strength affect the overall finding.</p>
        </details>}
      </figcaption>
    </figure>
  );
}
