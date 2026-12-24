"""Draws the profile images: python assets/source/build.py (needs: pip install fonttools)

Edit ROLES, NOW and the tool lists below, then run it. Text is converted to
outlines because GitHub does not load web fonts inside SVG images.
"""
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
OUT = HERE.parent

NAME = ["Mushfiqur Rahman", "Bhuiyan"]
TITLE = ["Data and analytics,", "from pipeline to product decision"]
NOW = (2026, 12)  # last month drawn
# first month, employer, role split into lines
ROLES = [
    ((2020, 12), "DevsStream", ["Software", "Developer"]),
    ((2021, 5), "Daraz (Alibaba Group)", ["Regional Data Analyst"]),
    ((2023, 7), "Unilever, later A. O. Smith", ["Assistant Manager,", "Data and Insights"]),
    ((2025, 5), "ACI Limited", ["Deputy Manager,", "Data and Insights"]),
    ((2026, 4), "banglalink (Toffee)", ["Performance and", "Analytics Manager"]),
]

SOURCES = ["MySQL", "PostgreSQL", "Microsoft SQL Server"]
STAGES = [
    ("Pipelines", ["Python", "SQL", "dbt"]),
    ("Warehouse", ["BigQuery"]),
    ("Analysis", ["Python", "R"]),
]
OUTPUTS = ["Power BI", "Tableau", "Looker Studio", "Metabase", "Mixpanel", "Retool"]

VIRIDIS = ["#440154", "#482878", "#3e4989", "#31688e", "#26828e",
           "#1f9e89", "#35b779", "#6ece58", "#b5de2b", "#fde725"]
THEMES = {
    "dark": dict(bg="#1a0b2e", ink="#f6f2fb", soft="#b9abcf", ramp=(0.24, 1.0)),
    "light": dict(bg="#f1eef7", ink="#26103f", soft="#5f4f78", ramp=(0.0, 0.66)),
}


class Face:
    def __init__(self, weight):
        self.font = TTFont(HERE / f"saira-latin-{weight}-normal.woff")
        self.cmap = self.font.getBestCmap()
        self.glyphs = self.font.getGlyphSet()
        self.upm = self.font["head"].unitsPerEm

    def width(self, text, size):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in text) * size / self.upm

    def draw(self, text, x, y, size, fill, anchor="start"):
        x -= self.width(text, size) * {"start": 0, "middle": 0.5, "end": 1}[anchor]
        scale = size / self.upm
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in text:
            glyph = self.glyphs[self.cmap[ord(c)]]
            glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
            x += glyph.width * scale
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


REGULAR, BOLD = Face(400), Face(600)


def color(theme, t):
    lo, hi = theme["ramp"]
    pos = (lo + (hi - lo) * t) * (len(VIRIDIS) - 1)
    i = min(int(pos), len(VIRIDIS) - 2)
    a, b = (([int(VIRIDIS[j][k:k + 2], 16) for k in (1, 3, 5)]) for j in (i, i + 1))
    return "#" + "".join(f"{round(p + (q - p) * (pos - i)):02x}" for p, q in zip(a, b))


def svg(w, h, theme, title, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>'
            + (f"<style>{style}</style>" if style else "")
            + f'<rect width="{w}" height="{h}" rx="10" fill="{theme["bg"]}"/>' + "".join(body) + "</svg>\n")


def month_index(ym):
    return (ym[0] - ROLES[0][0][0]) * 12 + ym[1] - ROLES[0][0][1]


TOTAL = month_index(NOW) + 1
STARTS = [month_index(r[0]) for r in ROLES] + [TOTAL]
HERO_TITLE = "Mushfiqur Rahman Bhuiyan. One bar per month of work since December 2020, stepping up with each role."


def grow(axis):
    return (f"@media (prefers-reduced-motion:no-preference){{.b{{animation:g .7s cubic-bezier(.2,.8,.2,1) backwards}}"
            f"@keyframes g{{from{{transform:scale{axis}(0)}}}}}}")


def hero_wide(theme):
    w, h, left, base = 880, 440, 44, 396
    pitch = (w - 2 * left) / TOTAL
    tops = [348, 290, 232, 174, 116]
    out = [BOLD.draw(line, left - 3, 82 + 56 * i, 54, theme["ink"]) for i, line in enumerate(NAME)]
    out += [REGULAR.draw(line, left, 172 + 24 * i, 18, theme["soft"]) for i, line in enumerate(TITLE)]
    for r, (_, employer, role) in enumerate(ROLES):
        for m in range(STARTS[r], STARTS[r + 1]):
            x = left + m * pitch
            out.append(f'<rect class="b" x="{x:.1f}" y="{tops[r]}" width="{pitch * .62:.1f}" height="{base - tops[r]}" '
                       f'fill="{color(theme, m / (TOTAL - 1))}" '
                       f'style="transform-origin:0 {base}px;animation-delay:{m * 14}ms"/>')
        # the first and last labels are right aligned: the next bars and the panel edge are in the way
        right = r in (0, len(ROLES) - 1)
        x, anchor = (left + STARTS[r + 1] * pitch - 4, "end") if right else (left + STARTS[r] * pitch, "start")
        y = tops[r] - 10
        for line in reversed(role):
            out.append(REGULAR.draw(line, x, y, 13, theme["soft"], anchor))
            y -= 16
        out.append(BOLD.draw(employer, x, y, 14, theme["ink"], anchor))
    for year in range(ROLES[0][0][0] + 1, NOW[0] + 1):
        out.append(REGULAR.draw(str(year), left + month_index((year, 1)) * pitch, base + 20, 12, theme["soft"]))
    return svg(w, h, theme, HERO_TITLE, out, grow("Y"))


def hero_narrow(theme):
    w, left, top, pitch = 400, 24, 176, 6.6
    h = round(top + TOTAL * pitch + 24)
    lengths = [40, 72, 104, 136, 168]
    out = [BOLD.draw(line, left - 2, 56 + 41 * i, 39, theme["ink"]) for i, line in enumerate(NAME)]
    out += [REGULAR.draw(line, left, 128 + 21 * i, 17, theme["soft"]) for i, line in enumerate(TITLE)]
    for r, (_, employer, role) in enumerate(ROLES):
        for m in range(STARTS[r], STARTS[r + 1]):
            y = top + (TOTAL - 1 - m) * pitch
            out.append(f'<rect class="b" x="{left}" y="{y:.1f}" width="{lengths[r]}" height="{pitch * .62:.1f}" '
                       f'fill="{color(theme, m / (TOTAL - 1))}" '
                       f'style="transform-origin:{left}px 0;animation-delay:{m * 14}ms"/>')
        x, y = left + lengths[r] + 14, top + (TOTAL - STARTS[r + 1]) * pitch + 11
        out.append(BOLD.draw(employer, x, y, 15.5, theme["ink"]))
        for i, line in enumerate([" ".join(role)] if len(role[0]) < 10 else role):
            out.append(REGULAR.draw(line, x, y + 18 * (i + 1), 14.5, theme["soft"]))
    return svg(w, h, theme, HERO_TITLE, out, grow("X"))


FLOW_TITLE = ("Tools, in the order data moves through them. Databases: " + ", ".join(SOURCES) + ". "
              + " ".join(f"{n}: {', '.join(t)}." for n, t in STAGES) + " Dashboards: " + ", ".join(OUTPUTS) + ".")


def flow_wide(theme):
    w, h, mid = 880, 264, 146
    out, x0, x1, xa, xb = [], 190, 312, 632, 728
    grad = "".join(f'<stop offset="{i / 8}" stop-color="{color(theme, i / 8)}"/>' for i in range(9))
    out.append(f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="{x0}" x2="{xb}" y1="0" y2="0">{grad}</linearGradient></defs>')
    n = len(SOURCES) * len(OUTPUTS)  # one strand per source and dashboard pair
    strands = []
    for i, _ in enumerate(SOURCES):
        for j, _ in enumerate(OUTPUTS):
            k = i * len(OUTPUTS) + j
            ys = mid + (i - (len(SOURCES) - 1) / 2) * 56 + (j - (len(OUTPUTS) - 1) / 2) * 2.4
            ym = mid + (k - (n - 1) / 2) * 2.4
            ye = mid + (j - (len(OUTPUTS) - 1) / 2) * 31 + (i - (len(SOURCES) - 1) / 2) * 2.4
            strands.append(f"M{x0} {ys:.1f}C{x0 + 70} {ys:.1f} {x1 - 60} {ym:.1f} {x1} {ym:.1f}"
                           f"H{xa}C{xa + 50} {ym:.1f} {xb - 50} {ye:.1f} {xb} {ye:.1f}")
    out.append(f'<path d="{"".join(strands)}" fill="none" stroke="url(#g)" stroke-width="1.3"/>')
    for i, s in enumerate(SOURCES):
        out.append(REGULAR.draw(s, x0 - 12, mid + (i - (len(SOURCES) - 1) / 2) * 56 + 5, 14.5, theme["ink"], "end"))
    for j, s in enumerate(OUTPUTS):
        out.append(REGULAR.draw(s, xb + 12, mid + (j - (len(OUTPUTS) - 1) / 2) * 31 + 5, 14.5, theme["ink"]))
    out.append(BOLD.draw("Databases", x0 - 12, 40, 15, theme["soft"], "end"))
    out.append(BOLD.draw("Dashboards", xb + 12, 40, 15, theme["soft"]))
    for i, (name, tools) in enumerate(STAGES):
        x = x1 + 32 + i * (xa - x1 - 64) / (len(STAGES) - 1)
        out.append(f'<circle cx="{x:.1f}" cy="{mid}" r="29" fill="{theme["bg"]}" '
                   f'stroke="{color(theme, (x - x0) / (xb - x0))}" stroke-width="2.5"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{mid}" r="9" fill="{color(theme, (x - x0) / (xb - x0))}"/>')
        out.append(BOLD.draw(name, x, 40, 15, theme["soft"], "middle"))
        out.append(REGULAR.draw(", ".join(tools), x, mid + 56, 14.5, theme["ink"], "middle"))
    return svg(w, h, theme, FLOW_TITLE, out)


def flow_narrow(theme):
    rows = [("Databases", SOURCES), *STAGES, ("Dashboards", OUTPUTS)]
    w, x, step, top = 400, 44, 82, 44
    h = top + step * (len(rows) - 1) + 60
    end = top + step * (len(rows) - 1)
    grad = "".join(f'<stop offset="{i / 8}" stop-color="{color(theme, i / 8)}"/>' for i in range(9))
    out = [f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{top}" y2="{end}">{grad}</linearGradient></defs>',
           f'<path d="{"".join(f"M{x + d * 3.2:.1f} {top}V{end}" for d in (-2, -1, 0, 1, 2))}" fill="none" stroke="url(#g)" stroke-width="1.5"/>']
    for i, (name, tools) in enumerate(rows):
        y, c = top + i * step, color(theme, i / (len(rows) - 1))
        out.append(f'<circle cx="{x}" cy="{y}" r="15" fill="{theme["bg"]}" stroke="{c}" stroke-width="2.5"/><circle cx="{x}" cy="{y}" r="5" fill="{c}"/>')
        out.append(BOLD.draw(name, x + 34, y - 3, 15.5, theme["soft"]))
        lines = [""]
        for j, tool in enumerate(tools):
            word = tool + ("," if j < len(tools) - 1 else "")
            joined = f"{lines[-1]} {word}".strip()
            if REGULAR.width(joined, 16.5) > w - x - 34 - 24:
                lines.append(word)
            else:
                lines[-1] = joined
        for j, line in enumerate(lines):
            out.append(REGULAR.draw(line, x + 34, y + 18 + 20 * j, 16.5, theme["ink"]))
    return svg(w, h, theme, FLOW_TITLE, out)


for mode, palette in THEMES.items():
    for name, draw in [("hero", hero_wide), ("hero-mobile", hero_narrow),
                       ("toolkit", flow_wide), ("toolkit-mobile", flow_narrow)]:
        (OUT / f"{name}-{mode}.svg").write_text(draw(palette), encoding="utf-8")
