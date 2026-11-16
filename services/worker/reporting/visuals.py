"""Local vector charts and safe raster flowables, with explicit units and no decision bands."""

import io

from reportlab.lib import colors
from reportlab.platypus import Flowable, Image


def raster(image, width, height):
    # Embed only the pixels needed at 144 dpi. Large textured previews otherwise
    # become multi-megabyte PNGs and can exhaust the bounded PDF subprocess output.
    from PIL import Image as PillowImage

    image = image.copy()
    image.thumbnail((max(1, round(width * 2)), max(1, round(height * 2))), PillowImage.Resampling.LANCZOS)
    data = io.BytesIO()
    image.save(data, format="PNG")
    data.seek(0)
    scale = min(width / image.width, height / image.height)
    return Image(data, width=image.width * scale, height=image.height * scale)


class Bars(Flowable):
    def __init__(self, rows, *, maximum=1, width=505, unit=""):
        super().__init__()
        self.rows, self.maximum, self.width, self.unit = rows, maximum, width, unit
        self.height = 36 * len(rows) + 22

    def draw(self):
        c = self.canv
        for i, (label, value) in enumerate(self.rows):
            y = self.height - 25 - i * 36
            c.setFont("OriginScopeVera", 8)
            c.setFillColor(colors.HexColor("#31465B"))
            c.drawString(0, y + 7, label)
            c.setFillColor(colors.HexColor("#E4EBF1"))
            c.roundRect(150, y, self.width - 225, 13, 4, fill=1, stroke=0)
            c.setFillColor(colors.HexColor("#297E9D"))
            c.roundRect(
                150,
                y,
                max(1, min(1, max(0, value / self.maximum)) * (self.width - 225)),
                13,
                4,
                fill=1,
                stroke=0,
            )
            c.setFillColor(colors.HexColor("#162F45"))
            shown = (
                ("<0.000001" if 0 < value < 0.000001 else f"{value:.6f}".rstrip("0").rstrip("."))
                if self.maximum == 1
                else f"{value:.3g}"
            )
            c.drawRightString(self.width, y + 2, shown + self.unit)
        c.setFont("OriginScopeVera", 7)
        c.drawString(150, 5, "0")
        c.drawRightString(self.width - 75, 5, f"{self.maximum:g}{self.unit}")


class DetailGrid(Flowable):
    """Relative blue intensity encodes residual RMS; never an origin or tampering mask."""

    def __init__(self, cells):
        super().__init__()
        self.cells = cells
        self.width, self.height = 215, 185

    def draw(self):
        maximum = max((r["residual_rms"] or 0 for r in self.cells), default=0)
        c = self.canv
        for cell in self.cells:
            value = cell["residual_rms"]
            intensity = (value or 0) / maximum if maximum else 0
            x, y = cell["column"] * 51, 140 - cell["row"] * 34
            c.setFillColor(
                colors.Color(0.93 - 0.60 * intensity, 0.96 - 0.43 * intensity, 1 - 0.18 * intensity)
            )
            c.rect(x, y, 49, 32, fill=1, stroke=0)
            c.setFillColor(colors.white if intensity > 0.65 else colors.HexColor("#162F45"))
            c.setFont("OriginScopeVera", 8)
            c.drawCentredString(x + 24, y + 12, f"{value:.2f}" if value is not None else "N/A")
        c.setFillColor(colors.HexColor("#31465B"))
        c.setFont("OriginScopeVera", 7)
        c.drawString(0, 14, "Blue scale: 0 to " + f"{maximum:.2f}" + " luminance levels")
        c.drawString(0, 3, "Scale is relative to this region only")
