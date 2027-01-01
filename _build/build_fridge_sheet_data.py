#!/usr/bin/env python3
"""Fonts and numbers for assets/sheet-core.js, which draws the sheets visitors make on fridge-temperature-log.html and
kitchen-cleaning-schedule-template.html.

Makes three small Geist files (assets/fonts/geist-400.ttf, -600, -700: Latin-1 letters and the marks the sheet
needs) that the script puts inside the PDF it makes, and writes their widths and the wordmark's outline into the
script, between the DATA marks. Geist is under the SIL Open Font License (assets/fonts/OFL.txt).

    python3 _build/build_fridge_sheet_data.py path/to/geist-latin.woff2
"""
import io
import json
import re
import sys
from pathlib import Path

from fontTools import subset
from fontTools.pens.recordingPen import RecordingPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
JS = ROOT / "assets" / "sheet-core.js"
CP = [bytes([c]).decode("cp1252", "ignore") or None for c in range(32, 256)]


def font(src, weight):
    f = TTFont(src)
    f.flavor = None
    f = instantiateVariableFont(f, {"wght": weight}, inplace=False)
    o = subset.Options()
    o.layout_features, o.hinting, o.notdef_outline, o.name_IDs = [], False, True, [0, 1, 2, 13, 14]
    s = subset.Subsetter(o)
    s.populate(text="".join(c for c in CP if c))
    s.subset(f)
    out = io.BytesIO()
    f.save(out)
    (ROOT / "assets" / "fonts" / f"geist-{weight}.ttf").write_bytes(out.getvalue())
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    widths = [round(hmtx[cmap[ord(c)]][0] * 1000 / upm) if c and ord(c) in cmap else 0 for c in CP]
    h, os2 = f["hhea"], f["OS/2"]
    info = {"asc": round(h.ascent * 1000 / upm), "desc": round(h.descent * 1000 / upm), "cap": round(os2.sCapHeight * 1000 / upm),
            "box": [round(f["head"].__dict__[k] * 1000 / upm) for k in ("xMin", "yMin", "xMax", "yMax")], "w": widths}
    missing = [c for c in CP if c and c.isprintable() and ord(c) not in cmap]
    print(f"geist-{weight}.ttf", len(out.getvalue()) // 1024, "KB, missing:", "".join(missing))
    return info


def wordmark():
    """The wordmark as [command, numbers...] with y down, 722 units high, its top at 0."""
    svg = (ROOT / "assets" / "blueroll-wordmark-white.svg").read_text()
    pen = RecordingPen()
    for d in re.findall(r'<path[^>]* d="([^"]+)"', svg):
        parse_path(d, pen)
    out, at = [], (0, 0)
    for op, pts in pen.value:
        if op in ("moveTo", "lineTo"):
            at = pts[0]
            out.append(["M" if op == "moveTo" else "L", *at])
        elif op == "qCurveTo":  # quadratic to cubic: PDF has only cubic curves
            on = [at]
            off = list(pts[:-1])
            for i, c in enumerate(off):
                end = pts[-1] if i == len(off) - 1 else ((c[0] + off[i + 1][0]) / 2, (c[1] + off[i + 1][1]) / 2)
                a = on[-1]
                out.append(["C", a[0] + 2 / 3 * (c[0] - a[0]), a[1] + 2 / 3 * (c[1] - a[1]),
                            end[0] + 2 / 3 * (c[0] - end[0]), end[1] + 2 / 3 * (c[1] - end[1]), *end])
                on.append(end)
            at = pts[-1]
        elif op == "curveTo":
            out.append(["C", *(v for p in pts for v in p)])
            at = pts[-1]
        elif op in ("closePath", "endPath"):
            out.append(["Z"])
        else:
            raise ValueError(op)
    return [[c[0]] + [round(v + (710 if i % 2 else 0), 1) for i, v in enumerate(c[1:])] for c in out]


def main():
    src = sys.argv[1]
    data = {"fonts": {str(w): font(src, w) for w in (400, 600, 700)}, "mark": wordmark()}
    js = JS.read_text()
    block = "/* DATA */ " + json.dumps(data, separators=(",", ":")) + " /* /DATA */"
    js, n = re.subn(r"/\* DATA \*/.*?/\* /DATA \*/", lambda m: block, js, flags=re.S)
    assert n == 1
    JS.write_text(js)
    print("wrote", JS.relative_to(ROOT), JS.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
