function dimensions(value: unknown, length: number): number[] | null {
  if (!Array.isArray(value) || value.length !== length) return null;
  return value.every((element) => typeof element === "number" && Number.isFinite(element) && element >= 0)
    ? value : null;
}

export default function CorrespondenceView({ observation, preview }: { observation: Record<string, unknown>; preview?: string }) {
  const size = dimensions(observation.shape, 2);
  if (!size || size.some((side) => side < 1) || !Array.isArray(observation.region_pairs)) return null;
  const [width, height] = size;
  const orientation = Number(observation.exif_orientation);
  // Map the sanitized, EXIF-oriented display copy back into encoded coordinates.
  const transforms = ["", "matrix(1 0 0 1 0 0)", `matrix(-1 0 0 1 ${width} 0)`,
    `matrix(-1 0 0 -1 ${width} ${height})`, `matrix(1 0 0 -1 0 ${height})`,
    "matrix(0 1 1 0 0 0)", `matrix(0 -1 1 0 0 ${height})`,
    `matrix(0 -1 -1 0 ${width} ${height})`, `matrix(0 1 -1 0 ${width} 0)`];
  const point = (value: unknown) => {
    const p = dimensions(value, 2);
    return p && p[0] < width && p[1] < height ? p : null;
  };
  const measurements = observation.region_pairs.flatMap((pair) => {
    if (!pair || typeof pair !== "object") return [];
    const first = dimensions(pair.region_a, 4);
    const second = dimensions(pair.region_b, 4);
    const links: number[][][] = (Array.isArray(pair.correspondences) ? pair.correspondences : [])
      .slice(0, 48).flatMap((item: unknown) => {
        if (!Array.isArray(item) || item.length !== 2) return [];
        const a = point(item[0]), b = point(item[1]);
        return a && b ? [[a,b]] : [];
      });
    const polygons: string[] = (Array.isArray(pair.sample_polygons) ? pair.sample_polygons : [])
      .slice(0,2).flatMap((item: unknown) => {
        if (!Array.isArray(item) || item.length !== 4) return [];
        const corners = item.map(point);
        return corners.every(p => p !== null) ? [corners.map(p => p!.join(",")).join(" ")] : [];
      });
    const affine = pair.a_to_b_affine;
    const matrix = Array.isArray(affine) && affine.length === 2 && affine.every(
      row => Array.isArray(row) && row.length === 3 && row.every(Number.isFinite)
    ) ? affine.map(row => row.map((n: number) => Number(n.toFixed(3))).join(", ")).join(" / ") : null;
    return first && second && [first, second].every(([x, y, w, h]) =>
      w > 0 && h > 0 && x + w <= width && y + h <= height
    ) ? [{ regions: [first, second], support: pair.support, links, polygons, matrix }] : [];
  });
  if (!measurements.length) return null;

  return (
    <div className="correspondence-grid">
      <p>Experimental region matches. Natural repetition can produce a match. The boxes show the measured areas and may cover only part of a larger edit.</p>
      {measurements.map(({ regions, support, links, polygons, matrix }, index) => (
        <figure key={index}>
          <div className="correspondence-frame" aria-hidden="true" style={{ aspectRatio: width / height, width: `min(100%, 250px, ${240 * width / height}px)` }}>
            <svg className="correspondence-overlay" viewBox={`0 0 ${width} ${height}`}>
              {preview && transforms[orientation] && <image href={preview}
                width={orientation >= 5 ? height : width} height={orientation >= 5 ? width : height}
                preserveAspectRatio="none" transform={transforms[orientation]} />}
              {polygons.map((points,i) => <polygon key={i} points={points} fill="#e9a749" fillOpacity=".28" />)}
              {links.slice(0,8).map(([a,b],i) => <line key={i} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]}
                stroke="#ffce78" strokeWidth="1" vectorEffect="non-scaling-stroke" />)}
            </svg>
            {regions.map(([x, y, w, h], region) => (
              <span key={region} style={{
                left: `${100 * x / width}%`, top: `${100 * y / height}%`,
                width: `${100 * w / width}%`, height: `${100 * h / height}%`,
              }}>{region === 0 ? "A" : "B"}</span>
            ))}
          </div>
          <figcaption>
            Pair {index + 1} in the original encoded frame.
            {Number.isSafeInteger(support) && support > 0 && <> {support} matched points.</>}
            {regions.map(([x, y, w, h], region) => (
              <span key={region}> {region === 0 ? "A" : "B"} starts at ({Math.round(x)}, {Math.round(y)}) px and covers {Math.round(w)} × {Math.round(h)} px.</span>
            ))}
            {matrix && <details><summary>Measured transform</summary>
              <p>Affine transform from A to B in encoded pixels. Copy direction is unknown.</p><code>{matrix}</code>
              {polygons.length > 0 && <p>Shading marks the sampled patches. The editing boundary is unknown.</p>}
            </details>}
          </figcaption>
        </figure>
      ))}
    </div>
  );
}
