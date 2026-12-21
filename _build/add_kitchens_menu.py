#!/usr/bin/env python3
"""Put the kinds of kitchen into the site menu ("Who it's for", desktop and phone) on every page.

Safe to run again: a page that already has the row gets it replaced. Run from the repo root:

    python3 _build/add_kitchens_menu.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from PIL import Image  # noqa: E402
from kitchen_pages_config import HERO, KINDS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CSS_OLD, CSS_NEW = re.compile(r"/site-header-v3\.css\?v=\w+"), "/site-header-v3.css?v=20261221a"
SHORT = {"cafes": "Cafés", "takeaways": "Takeaways", "food-trucks": "Food trucks"}


def desktop():
    out = []
    for k in KINDS:
        n = HERO[k["slug"]][0] + "-t"
        w, h = Image.open(ROOT / f"assets/kitchens/{n}.webp").size
        out.append(f'<a href="/{k["file"]}"><img src="/assets/kitchens/{n}.webp" alt="" width="{w}" height="{h}" loading="lazy"><span>{SHORT.get(k["slug"], k["name"])}</span></a>')
    return '<div class="dd-kinds">' + "".join(out) + "</div>"


def phone():
    links = "".join(f'<a class="mm-link" href="/{k["file"]}">{SHORT.get(k["slug"], k["name"])}</a>' for k in KINDS)
    return f'<div class="mm-kinds">{links}</div>'


def main():
    d, m, done, odd = desktop(), phone(), 0, []
    for f in sorted(ROOT.rglob("*.html")):
        if any(p.startswith((".", "node_modules")) for p in f.relative_to(ROOT).parts):
            continue
        s = old = f.read_text(encoding="utf8")
        s = CSS_OLD.sub(CSS_NEW, s)
        if "dd dd-who" in s:
            s = re.sub(r'\s*<div class="dd-kinds">.*?</div>', "", s, flags=re.S)
            s = re.sub(r'\s*<div class="mm-kinds">.*?</div>', "", s, flags=re.S)
            s, a = re.subn(r'(<a href="/franchise-food-safety\.html" class="dd-item">.*?</a>)', lambda x: x.group(1) + "\n            " + d, s, count=1, flags=re.S)
            s, b = re.subn(r'(<a class="mm-link" href="/?franchise-food-safety\.html">Franchises</a>)', lambda x: x.group(1) + "\n    " + m, s, count=1)
            if (a, b) != (1, 1):
                odd.append((str(f.relative_to(ROOT)), a, b))
        if s != old:
            f.write_text(s, encoding="utf8")
            done += 1
    print("pages changed:", done)
    print("not both menus:", odd)


if __name__ == "__main__":
    main()
