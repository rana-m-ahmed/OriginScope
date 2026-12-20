// Original vector materials for the model and its zero-WebGL poster.
// All coordinates are in the same local frame, with the hinge at (0, 240).
const fore =
  "M4 231 C34 150 153 51 284 28 Q317 21 315 50 C312 76 299 86 301 103 Q288 122 290 136 Q275 154 273 168 Q256 185 253 197 Q232 211 229 221 Q212 224 197 236 Q174 238 161 247 Q137 246 116 252 Q66 254 4 231Z";
const hind =
  "M6 235 Q121 189 204 220 Q256 258 244 314 Q242 340 229 343 Q227 370 201 373 Q191 399 165 394 Q145 419 125 408 Q95 432 81 412 Q58 419 53 394 Q29 377 32 341 Q9 298 6 235Z";
const veins = [
  "M5 233 Q138 145 212 229 M64 213 Q134 196 244 294 M51 219 Q141 240 233 337 M49 222 Q119 248 206 371 M39 226 Q114 270 165 397 M28 227 Q97 305 126 411 M24 229 Q76 321 82 414 M15 229 Q31 308 54 395 M101 263 Q109 289 88 320 L65 325 43 342",
  "M4 232 Q128 62 310 37 M7 231 Q94 143 139 133 Q172 129 169 159 Q182 178 160 195 Q155 211 138 210 Q61 215 4 234 M139 133 Q183 87 314 49 M172 107 Q228 68 309 79 M168 154 Q224 115 305 100 M172 166 Q234 142 295 131 M160 195 Q226 179 277 166 M149 208 Q198 207 256 194 M134 211 Q173 216 232 222 M7 232 Q104 224 197 236 M5 235 Q66 237 159 249 M6 233 Q148 161 169 159",
];
const spots = [
  [215, 314, 12, 8, 28],
  [191, 345, 14, 8, 39],
  [162, 367, 12, 7, 54],
  [129, 382, 11, 6, 68],
  [95, 392, 9, 6, 75],
  [67, 387, 7, 4, 81],
  [278, 62, 21, 6, -21],
  [257, 94, 18, 8, -20],
  [237, 127, 15, 7, -19],
  [225, 158, 13, 7, -15],
  [212, 188, 11, 5, -8],
  [298, 47, 6, 3, -20],
  [289, 87, 6, 4, -14],
  [277, 119, 6, 4, -8],
  [259, 151, 5, 4, 0],
  [240, 182, 5, 3, 0],
  [219, 207, 5, 3, 0],
  [192, 226, 4, 2, 0],
];

// A small repeating triangulation, with displaced vertices at alternating rows.
function lattice() {
  const nodes = [
    [0, 0],
    [31, 0],
    [60, 0],
    [15, 19],
    [43, 29],
    [75, 19],
    [0, 42],
    [31, 42],
    [60, 42],
  ];
  return `<pattern id="net" width="60" height="42" patternUnits="userSpaceOnUse" patternTransform="rotate(-13) scale(.78)">
    <path d="M0 0H60M0 0L15 19 31 0 43 29 60 0 75 19 60 42 43 29 31 42 15 19 0 42M-17 29L15 19 43 29 75 19M-17 29L0 0M-17 29L0 42" stroke="#7adaff" stroke-width=".85" fill="none"/>
    ${nodes.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="1.65" fill="#bffcff"/>`).join("")}
    <path d="M15 19L43 29 31 0Z" fill="#4aa9ff" opacity=".24"/>
  </pattern>`;
}

export function wingTexture(mesh: boolean) {
  const outlines = [hind, fore];
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 350 460" width="1050" height="1380">
    <defs>
      ${lattice()}
      <filter id="grain" color-interpolation-filters="sRGB">
        <feTurbulence baseFrequency=".86" numOctaves="3" stitchTiles="stitch"/>
        <feColorMatrix type="saturate" values="0"/>
      </filter>
      <radialGradient id="blue" cx="0" cy="232" r="333" gradientUnits="userSpaceOnUse">
        <stop stop-color="#020714"/><stop offset=".12" stop-color="#103373"/>
        <stop offset=".32" stop-color="#1672ed"/><stop offset=".53" stop-color="#34cdff"/>
        <stop offset=".68" stop-color="#0077eb"/><stop offset=".81" stop-color="#183385"/>
        <stop offset=".92" stop-color="#050b1d"/><stop offset="1" stop-color="#070f19"/>
      </radialGradient>
      <linearGradient id="cold" x2=".8" y2=".6">
        <stop stop-color="#67eaff"/><stop offset=".32" stop-color="#1971d3"/><stop offset=".7" stop-color="#092858"/><stop offset="1" stop-color="#0a3981"/>
      </linearGradient>
      <linearGradient id="shine" x1="0" y1="0" x2=".55" y2="1">
        <stop stop-color="#6b94ff"/><stop offset=".34" stop-color="#022464"/><stop offset=".65" stop-color="#a6ffff"/><stop offset="1" stop-color="#132192"/>
      </linearGradient>
      <pattern id="fibers" width="7" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(-32)">
        <path stroke="#acffff" stroke-width=".55" d="M0 0H7 M1 2H5 M3 4H7"/>
      </pattern>
      ${outlines.map((path, i) => `<clipPath id="wing${i}"><path d="${path}"/></clipPath>`).join("")}
    </defs>
    ${outlines
      .map(
        (path, i) => `
    <g clip-path="url(#wing${i})">
      <path d="${path}" fill="url(#${mesh ? "cold" : "blue"})" fill-opacity="${mesh ? 0.65 : 1}"/>
      ${
        mesh
          ? `<path d="${path}" fill="url(#net)" opacity=".84"/>`
          : `
        <path d="${path}" fill="url(#shine)" opacity=".73" style="mix-blend-mode:overlay"/>
        <path d="${path}" fill="url(#fibers)" opacity=".41"/>
        <path d="${path}" stroke="#04091b" stroke-width="${i ? 33 : 46}" fill="none" opacity=".92"/>
        <path d="${path}" stroke="#031034" stroke-width="57" fill="none" stroke-dasharray="3 6" opacity=".45"/>
        <path d="${veins[i]}" stroke="#06153e" stroke-width="9" fill="none" opacity=".32"/>
        <path d="${veins[i]}" stroke="#dbffff" stroke-width="4.5" fill="none" opacity=".62"/>
      `
      }
      <path d="${veins[i]}" stroke="${mesh ? "#abfbff" : "#050d2a"}" stroke-width="${mesh ? 1.5 : 3.2}" fill="none"/>
      ${spots.map(([x, y, rx, ry, angle]) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" transform="rotate(${angle} ${x} ${y})" fill="${mesh ? "none" : "#cbf4ff"}" stroke="#b5f5ff" opacity=".94"/>`).join("")}
      ${mesh ? "" : `<rect width="350" height="460" filter="url(#grain)" opacity=".85" style="mix-blend-mode:overlay"/>`}
      <path d="${path}" fill="none" stroke="${mesh ? "#9cffff" : "#82c7ff"}" stroke-width="2.6"/>
    </g>`,
      )
      .join("")}
  </svg>`;
  return "data:image/svg+xml," + encodeURIComponent(svg);
}
