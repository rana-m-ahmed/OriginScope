"use client";
import type { components } from "../../../packages/contracts/schema";
import theme from "../../../packages/report-theme/tokens.json";
type Exhibit = components["schemas"]["ReaderExhibit"];
export default function ReportChart({ exhibit }: { exhibit: Exhibit }) {
  const title = `${exhibit.exhibit_key}-chart-title`;
  if (exhibit.kind === "processing")
    return (
      <svg
        className="reader-chart"
        viewBox="0 0 680 242"
        role="img"
        aria-labelledby={title}
      >
        <title id={title}>
          {exhibit.title}. Uncalibrated responses, not origin probabilities.
        </title>
        {[0, 0.25, 0.5, 0.75, 1].map((v) => (
          <g key={v}>
            <line
              x1={180 + v * 400}
              x2={180 + v * 400}
              y1="20"
              y2="191"
              stroke={theme.line}
            />
            <text x={180 + v * 400} y="220" textAnchor="middle">
              {v}
            </text>
          </g>
        ))}
        {(exhibit.responses || []).map((row, i) => (
          <g key={row.label}>
            <text x="0" y={44 + i * 43}>
              {row.label}
            </text>
            <circle
              cx={180 + row.score * 400}
              cy={39 + i * 43}
              r="6"
              fill={theme.accent}
            />
            <text x="674" y={44 + i * 43} textAnchor="end">
              {row.score.toPrecision(3)}
            </text>
          </g>
        ))}
      </svg>
    );
  if (exhibit.kind === "coverage" && exhibit.coverage) {
    const g = exhibit.coverage,
      scale = Math.min(400 / g.width, 180 / g.height);
    const w = g.width * scale,
      h = g.height * scale,
      x = (420 - w) / 2,
      y = (210 - h) / 2;
    return (
      <svg
        className="reader-chart"
        viewBox="0 0 680 242"
        role="img"
        aria-labelledby={title}
      >
        <title id={title}>
          {(g.fraction * 100).toFixed(1)} percent geometric frame coverage in
          the encoded orientation.
        </title>
        <rect
          x={x}
          y={y}
          width={w}
          height={h}
          fill={theme.surface}
          stroke={theme.muted}
        />
        <rect
          x={x + g.x * scale}
          y={y + g.y * scale}
          width={g.crop_width * scale}
          height={g.crop_height * scale}
          fill="none"
          stroke={theme.accent}
          strokeWidth="3"
        />
        <text x="465" y="100" className="reader-chart-number">
          {Math.round(g.fraction * 100)}%
        </text>
        <text x="465" y="130">
          geometric frame area
        </text>
        <text x="465" y="158">
          {g.width} × {g.height} px
        </text>
        <text x="0" y="235">
          Outlined: center crop / encoded orientation
        </text>
      </svg>
    );
  }
  if (exhibit.kind === "detail") {
    const maximum = Math.max(
      ...(exhibit.bands || []).flatMap((b) => [b.x, b.y, b.diagonal]),
      0.000001,
    );
    return (
      <svg
        className="reader-chart"
        viewBox="0 0 680 242"
        role="img"
        aria-labelledby={title}
      >
        <title id={title}>
          Mean square Haar detail coefficients at three native pixel scales.
        </title>
        <text x="0" y="20">
          Shared scale: 0 to {maximum.toPrecision(3)}
        </text>
        {(exhibit.bands || []).map((b, i) => (
          <g key={b.label}>
            {[b.x, b.y, b.diagonal].map((v, j) => (
              <g key={j}>
                <rect
                  x={55 + i * 215 + j * 39}
                  y={185 - (v / maximum) * 125}
                  width="26"
                  height={(v / maximum) * 125}
                  fill={[theme.accent, theme.ink, "#75818A"][j]}
                />
                <text
                  x={68 + i * 215 + j * 39}
                  y={174 - (v / maximum) * 125}
                  textAnchor="middle"
                  fontSize="12"
                >
                  {v.toPrecision(2)}
                </text>
              </g>
            ))}
            <text x={108 + i * 215} y="210" textAnchor="middle">
              {b.label}
            </text>
          </g>
        ))}
        <text x="0" y="240">
          Each group: X direction / Y direction / diagonal
        </text>
      </svg>
    );
  }
  return null;
}
