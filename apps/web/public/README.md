# apps/web/public/

Static, locally served assets bundled with the web app (no external CDN requests).

## Subfolders
| Folder | Contents |
|---|---|
| `art/` | Landing illustration and evidence plate study images (`optical-assembly.webp`, `wing-study-*.webp`) |
| `brand/` | Favicon, app icons, SVG brand marks/wordmarks, and font license |
| `report-fonts/` | Pinned `Source Sans 3` and `Source Serif 4` TTF fonts + licenses + `manifest.json` shared with the PDF renderer |
| `samples/` | Static example report cover and PDF used by documentation/landing previews |

> Note: `wing-study-700.webp` SHA-256 is verified at build/render time against `components/example-plate-measurements.json`.
