"""Genera il logo: la lettera ر (rāʾ di riǧāl) da Amiri dentro una stella a otto punte (ḫātam).

Strumento di sviluppo (fonttools). Uso: python scripts/logo.py <Amiri-Regular.ttf>
Scrive static/favicon.svg e layouts/_partials/logo.html (versione inline per la testata).
"""
import math
import sys
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

RADICE = Path(__file__).resolve().parent.parent
num = lambda v: ("%.1f" % v).rstrip("0").rstrip(".")


def stella(cx=32, cy=32, r=31):
    """Contorno della stella a otto punte formata da due quadrati sovrapposti."""
    ri = r * math.cos(math.pi / 4) / math.cos(math.pi / 8)
    pt = []
    for k in range(16):
        a = -math.pi / 2 + k * math.pi / 8
        rr = r if k % 2 == 0 else ri
        pt.append(f"{num(cx + rr * math.cos(a))} {num(cy + rr * math.sin(a))}")
    return "M" + "L".join(pt) + "Z"


def ra(amiri, lato=34):
    f = TTFont(amiri)
    gs = f.getGlyphSet()
    g = gs[f.getBestCmap()[0x631]]
    b = BoundsPen(gs)
    g.draw(b)
    x0, y0, x1, y1 = b.bounds
    s = lato / max(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    sp = SVGPathPen(gs, ntos=num)
    g.draw(TransformPen(sp, (s, 0, 0, -s, 32 - cx * s, 33 + cy * s)))
    return sp.getCommands()


def main():
    d_stella, d_ra = stella(), ra(sys.argv[1])
    favicon = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        "<style>.s{fill:#8b2e1f}.r{fill:#f6f1e7}"
        "@media(prefers-color-scheme:dark){.s{fill:#e39a7d}.r{fill:#16130f}}</style>"
        f'<path class="s" d="{d_stella}"/><path class="r" d="{d_ra}"/></svg>\n'
    )
    (RADICE / "static" / "favicon.svg").write_text(favicon, encoding="utf-8", newline="\n")
    inline = (
        '<svg class="logo" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
        f'<path class="logo-s" d="{d_stella}"/><path class="logo-r" d="{d_ra}"/></svg>'
    )
    (RADICE / "layouts" / "_partials" / "logo.html").write_text(inline, encoding="utf-8", newline="\n")
    print(f"favicon.svg {len(favicon)} byte, logo inline {len(inline)} byte")


if __name__ == "__main__":
    main()
