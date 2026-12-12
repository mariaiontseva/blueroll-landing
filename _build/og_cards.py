#!/usr/bin/env python3
"""Share cards (2400x1260 JPEG) for the pages in sitemap.xml: uploads/og/<slug>.jpg, and og:image pointing at them.

A page keeps its own share image when it has a landscape one (haccp, allergen matrix, Natasha's Law, inspection...).
Every other page (no image, the bare logo og-image.png, or a portrait PDF page) gets a card with its og:title.
Builders that write pages (borough, audit, cleaning, owner, points lost, solutions) look for the same file.

  python3 _build/og_cards.py            # make missing cards, point og:image at them
  python3 _build/og_cards.py --force    # remake every card (after a title change)
  python3 _build/og_cards.py --only food-hygiene-ratings/york.html
Slug: the path without .html, "index" for a folder or the home page, "/" becomes "-".
"""
from __future__ import annotations

import concurrent.futures as cf
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "uploads" / "og"
SITE = "https://blueroll.app/"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DEFAULT = SITE + "og-image.png"
ART = Path(__file__).resolve().parent / "og_art"  # engravings from ~/Projects/blueroll-engravings, recoloured Blueroll green
# Which engraving goes on which page's card. Pages not listed (and not matched by a prefix) get a title-only card.
ART_FOR = {
    "index": "cafe", "independent-restaurant-food-safety": "cafe", "about": "cafe", "restaurant-opening-checklist": "cafe",
    "opening-closing-checks-template": "cafe", "haccp-template-cafe": "cafe",
    "multi-site-food-safety": "row", "franchise-food-safety": "row", "hospitality-group-food-safety": "row", "food-safety-consistency": "row",
    "team-accountability": "team", "team-management": "team", "audit-management": "team", "partners": "team",
    "check-food-hygiene-rating": "r5", "free-food-hygiene-rating-badge": "r5", "london-food-hygiene-map": "r5",
    "food-hygiene-ratings-explained": "r5", "how-to-get-a-5-food-hygiene-rating": "r5",
    "food-hygiene-re-rating": "r3", "food-hygiene-ratings-where-points-are-lost": "r3",
    "food-hygiene-certificate-scotland-a-2026-guide-to-business-compliance": "eatsafe", "haccp-template-scotland": "eatsafe",
    "deliveries": "delivery", "fridge-temperature-log": "fridge", "audit-chilling": "fridge",
    "sfbb-guide": "prep", "sfbb-diary-template": "prep", "audit-cross-contamination": "prep",
    "food-temperature-log": "cooking", "audit-cooking": "cooking", "cooling-log-template": "cooling",
    "hot-holding-temperature-record-sheet": "hothold",
    "kitchen-cleaning-schedule-template": "cleaning", "restaurant-cleaning-checklist": "cleaning",
    "kitchen-cleaning-schedule-generator": "cleaning", "audit-cleaning": "cleaning",
    "inspection-ready-compliance": "clipboard", "compliance-reports": "clipboard", "eho-inspection-checklist": "clipboard",
    "tools": "clipboard", "audit-index": "clipboard", "incidents": "clipboard",
    "14-allergens-uk": "allergens", "audit-allergens": "allergens",
    "ai-recipe-import": "plate", "haccp-template-takeaway": "pizza", "haccp-template-bakery": "cake",
    "nyc-restaurant-grade": "nyc", "nyc-restaurant-map": "nyc", "50k-restaurant-grades": "la", "la-restaurant-grade": "la",
    "sf-restaurant-inspection": "sf", "sf-restaurant-map": "sf", "chicago-restaurant-inspection": "chicago",
    "chicago-restaurant-map": "chicago", "seattle-restaurant-inspection": "seattle",
    "paperless-food-safety": "phone", "best-food-safety-apps-uk": "phone", "haccp-checklists": "phone", "sfbb-app": "phone",
    "trail-alternative": "phone", "fooddocs-alternative": "phone", "sfbb-plus-vs-blueroll": "phone",
    "evidence": "binder", "security": "binder", "document-management": "binder", "haccp-pack": "binder",
    "audit-documents": "binder", "guides-uk-index": "binder", "terms": "binder", "privacy": "binder",
    "food-recalls-2026": "recall", "recalls-index": "recall", "recalls-us-index": "recall",
    "haccp-template-food-truck": "food-truck", "fire-partners": "extinguisher",
}


def art_for(slug: str) -> Path | None:
    name = ART_FOR.get(slug) or ("r5" if slug.startswith("food-hygiene-ratings-") else None)
    f = ART / f"{name}.webp" if name else None
    return f if f and f.exists() else None


ART3D = Path(__file__).resolve().parent / "og_3d"  # close-ups of the 3D models in ~/Projects/blueroll-engravings/out/styles, 1080x1260
# Which close-up goes on which page's card ("photo" theme). A page with none gets its PDF page, or the title alone.
ART3D_FOR = {
    "fridge-temperature-log": "fridge-fascia", "audit-chilling": "fridge-labels", "cooling-log-template": "fridge-labels",
    "audit-cross-contamination": "fridge-raw",
}


def art3d_for(slug: str) -> Path | None:
    name = ART3D_FOR.get(slug)
    f = ART3D / f"{name}.jpg" if name else None
    return f if f and f.exists() else None


SIDES = OUT / "sides.json"  # slug -> the portrait page image (a PDF page) shown on the right of that page's card

CARD = """<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@500;700;800&display=swap" rel="stylesheet">
<style>
html,body{margin:0;width:1200px;height:630px;overflow:hidden;background:var(--bg);font-family:Geist,sans-serif;color:var(--fg)}
.panel{position:absolute;top:0;bottom:0;right:0;width:var(--pw);background:var(--pbg)}
body.paneled h1{width:470px}
body.paneled img.ill{right:40px;bottom:auto;top:50%;transform:translateY(-50%);width:500px}
body.sq h1{width:520px}
body.sq img.ill{left:auto;right:56px;top:55px;bottom:auto;width:520px;height:520px;object-fit:contain;transform:none}
.tile{display:none}
body.tiled .tile{display:block;position:absolute;right:60px;top:60px;width:510px;height:510px;border-radius:28px;background:var(--tile);box-shadow:0 24px 60px rgba(8,40,24,.28)}
body.tiled h1{width:500px}
body.tiled .u{display:none}
body.tiled img.ill{left:auto;right:100px;top:100px;bottom:auto;width:430px;height:430px;object-fit:contain;transform:none}
h1{z-index:1}
h1{position:absolute;left:72px;top:72px;width:1000px;margin:0;font-size:84px;line-height:1.02;letter-spacing:-.04em;font-weight:800;text-wrap:balance}
.b{position:absolute;left:72px;bottom:60px;display:flex;align-items:center;gap:14px;font-size:34px;font-weight:800;color:var(--brand);letter-spacing:-.02em}
.b img{width:44px;height:44px;border-radius:10px}
.u{position:absolute;right:72px;bottom:68px;font-size:22px;font-weight:500;color:#7a808a}
body.side h1{width:600px}
body.side .u{display:none}
body.art h1{width:540px}
body.art .u{display:none}
img.ill{position:absolute;right:30px;bottom:34px;width:600px}
body.side.art h1{width:560px}
body.side img.ill{right:auto;left:612px;bottom:18px;width:330px}
.sheet{position:absolute;right:84px;top:64px;width:400px;box-shadow:0 18px 50px rgba(22,24,29,.16),0 2px 6px rgba(22,24,29,.08);transform:rotate(2deg)}
</style></head><body class="__CLS__" style="__VARS__">
<div class="panel"></div><div class="tile"></div>__SIDE____ART__<h1 id="t">__TITLE__</h1>
<div class="b"><img src="__ICON__" alt="">blueroll</div>
<div class="u">__URL__</div>
<script>
document.fonts.ready.then(function () {
  var t = document.getElementById('t'), s = 84;
  while (t.offsetHeight > 400 && s > 44) { s -= 4; t.style.fontSize = s + 'px'; }
});
</script>
</body></html>"""


def slug_for(url: str) -> str:
    p = url[len(SITE):] if url.startswith(SITE) else url
    if p == "" or p.endswith("/"):
        p += "index"
    return re.sub(r"\.html$", "", p).replace("/", "-")


def file_for(url: str) -> Path:
    p = url[len(SITE):]
    if p == "" or p.endswith("/"):
        p += "index.html"
    return ROOT / p


def head_of(s: str) -> tuple[int, str]:
    i = s.find("</head>")
    i = i if i >= 0 else s.index("<style")
    return i, s[:i]


def meta(h: str, key: str) -> str | None:
    m = re.search(rf'<meta (?:property|name)="{re.escape(key)}" content="([^"]*)"', h)
    return html.unescape(m.group(1)) if m else None


def keeps_own_image(img: str | None) -> bool:
    """A landscape image of its own, not the bare logo and not a card from this script."""
    if not img or img == DEFAULT or "/uploads/og/" in img or not img.startswith(SITE):
        return False
    f = ROOT / img[len(SITE):].split("?")[0]
    if not f.exists():
        return False
    from PIL import Image  # only here, so builders can import card_or without Pillow
    w, h = Image.open(f).size
    return w / h > 1.6


def card_or(page_url: str, fallback: str = DEFAULT) -> str:
    """For builders: the page's card URL if the card exists, else the fallback image."""
    slug = slug_for(page_url)
    return SITE + f"uploads/og/{slug}.jpg" if (OUT / f"{slug}.jpg").exists() else fallback


PHOTO = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Geist;src:url(__FONT__) format("woff2");font-weight:100 900}
html,body{margin:0;width:1200px;height:630px;overflow:hidden;background:#eef2ef;font-family:Geist,sans-serif}
.txt{position:absolute;left:0;top:0;bottom:0;width:__TW__px;box-sizing:border-box;padding:60px 64px 58px;display:flex;flex-direction:column;justify-content:space-between}
.logo{height:30px;width:auto;align-self:flex-start}
h1{font-weight:600;font-size:68px;line-height:1.04;letter-spacing:-.028em;color:#14171b;margin:0;text-wrap:balance;max-width:__HW__px}
.sub{font-weight:500;font-size:27px;line-height:1.25;letter-spacing:-.01em;color:#5f6b64;margin:18px 0 0;max-width:__HW__px}
.img{position:absolute;right:0;top:0;width:540px;height:630px;background:center/cover no-repeat}
.sheet{position:absolute;right:70px;top:56px;width:400px;box-shadow:0 18px 50px rgba(22,24,29,.16),0 2px 6px rgba(22,24,29,.08);transform:rotate(2deg)}
</style></head><body>__RIGHT__<div class="txt"><img class="logo" src="__LOGO__" alt=""><div><h1 id="t">__TITLE__</h1>__SUB__</div></div>
<script>
document.fonts.ready.then(function () {
  var t = document.getElementById('t'), s = 68, w = __HW__;
  var fits = function () { return t.scrollWidth <= w && t.offsetHeight <= s * 1.04 * 3 + 2; };
  while (!fits() && s > 40) { s -= 2; t.style.fontSize = s + 'px'; }
});
</script></body></html>"""


def split_title(t: str) -> tuple[str, str]:
    """'Fridge Temperature Log Sheet: Free UK PDF (°C)' -> the name big, the rest small under it."""
    head, sep, tail = t.partition(": ")
    return (head, tail) if sep and len(head) >= 8 else (t, "")


THEMES = {
    # full-bleed ground, the engraving cropped to its drawing and fitted into the same 520px square on the right
    "photo":  dict(photo=True),
    "tile":   dict(bg="linear-gradient(100deg,#1b8754 0%,#2a9a66 45%,#5fb487 100%)", fg="#ffffff", brand="#ffffff", ink=(15, 43, 30), panel=None, tile="#f4f8f5"),
    "flat":   dict(bg="#4c9d77", fg="#ffffff", brand="#ffffff", ink=(10, 26, 18), panel=None, sq=True),
    "grad":   dict(bg="linear-gradient(100deg,#1b8754 0%,#2a9a66 45%,#5fb487 100%)", fg="#ffffff", brand="#ffffff", ink=(10, 26, 18), panel=None, sq=True),
    "spot":   dict(bg="radial-gradient(circle at 900px 315px,#86c9a4 0,#4fae7e 260px,#1f9d63 520px)", fg="#ffffff", brand="#ffffff", ink=(10, 26, 18), panel=None, sq=True),
    "sage":   dict(bg="#5f9f80", fg="#ffffff", brand="#ffffff", ink=(10, 26, 18), panel=None, sq=True),
    # bg, title, wordmark, ink of the engraving, right panel (width, colour) or None
    "pale":   dict(bg="#eaf4ee", fg="#0f2b1e", brand="#1f9d63", ink=(31, 157, 99), panel=None),
    "bright": dict(bg="#1f9d63", fg="#ffffff", brand="#ffffff", ink=(15, 43, 30), panel=None),
    "split":  dict(bg="#1f9d63", fg="#ffffff", brand="#ffffff", ink=(15, 43, 30), panel=("580px", "#eaf4ee")),
    "night":  dict(bg="#0f2b1e", fg="#ffffff", brand="#7fd4a8", ink=(15, 43, 30), panel=("580px", "#eaf4ee")),
}
THEME = "photo"  # 11.12.2026: title on pale sage, a close-up of a 3D model edge to edge on the right (Maria: «годится»)


def inked(art: Path, ink: tuple, d: str) -> Path:
    """The engraving recoloured to the theme's ink (the files are alpha masks)."""
    import numpy as np
    from PIL import Image
    a = np.array(Image.open(art).convert("RGBA"))
    a[..., 0], a[..., 1], a[..., 2] = ink
    from PIL import ImageFilter
    dens = np.array(Image.fromarray(a[..., 3]).filter(ImageFilter.BoxBlur(10)))
    ys, xs = np.nonzero(dens > 20)  # sparse dots at the fringe (the far end of a shadow) do not count
    if len(xs):
        m = 6
        a = a[max(ys.min() - m, 0):ys.max() + m, max(xs.min() - m, 0):xs.max() + m]
    out = Path(d) / f"ink-{art.stem}.png"
    Image.fromarray(a).save(out)
    return out


def render(title: str, url: str, png: Path, side: str | None = None, theme: str | None = None) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        _render(title, url, png, side, theme, tmp)


def _render(title: str, url: str, png: Path, side: str | None, theme: str | None, _tmp: str) -> None:
    th = THEMES[theme or THEME]
    if th.get("photo"):
        return _render_photo(title, png, side)
    pw, pbg = th["panel"] or ("0px", "transparent")
    page = CARD.replace("__VARS__", f"background:{th['bg']};--bg:{th['bg']};--tile:{th.get('tile', 'transparent')};--fg:{th['fg']};--brand:{th['brand']};--pw:{pw};--pbg:{pbg}")
    page = page.replace("__TITLE__", html.escape(title))
    cls = (["paneled"] if th["panel"] else []) + (["sq"] if th.get("sq") else []) + (["tiled"] if th.get("tile") else [])
    if side:
        cls.append("side")
        page = page.replace("__SIDE__", f'<img class="sheet" src="{(ROOT / side).as_uri()}" alt="">')
    page = page.replace("__SIDE__", "")
    art = art_for(png.stem)
    if art:
        art = inked(art, th["ink"], _tmp)
        cls.append("art")
        page = page.replace("__ART__", f'<img class="ill" src="{art.as_uri()}" alt="">')
    page = page.replace("__ART__", "").replace("__CLS__", " ".join(cls)).replace("__URL__", html.escape(url.replace("https://", "").rstrip("/").removesuffix(".html")))
    page = page.replace("__ICON__", (ROOT / "app_icon.png").as_uri())
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "card.html"
        src.write_text(page, encoding="utf-8")
        cmd = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
               "--virtual-time-budget=8000", f"--user-data-dir={d}/chrome", "--window-size=1200,630",
               "--force-device-scale-factor=2", f"--screenshot={d}/shot.png", src.as_uri()]
        for attempt in range(3):  # several Chromes at once now and then exit early; a second go works
            r = subprocess.run(cmd, capture_output=True, timeout=90)
            if r.returncode == 0 and Path(f"{d}/shot.png").exists():
                from PIL import Image  # 2400x1260 JPEG, full chroma so the fine dots of the engraving stay clean
                Image.open(f"{d}/shot.png").convert("RGB").save(png, "JPEG", quality=90, subsampling=0, optimize=True, progressive=True)
                return
        raise RuntimeError(f"{png.name}: Chrome failed: {r.stderr[-300:]!r}")


def _shoot(page: str, png: Path) -> None:
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "card.html"
        src.write_text(page, encoding="utf-8")
        cmd = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
               "--virtual-time-budget=8000", f"--user-data-dir={d}/chrome", "--window-size=1200,630",
               "--force-device-scale-factor=2", f"--screenshot={d}/shot.png", src.as_uri()]
        for attempt in range(3):  # several Chromes at once now and then exit early; a second go works
            r = subprocess.run(cmd, capture_output=True, timeout=90)
            if r.returncode == 0 and Path(f"{d}/shot.png").exists():
                from PIL import Image
                Image.open(f"{d}/shot.png").convert("RGB").save(png, "JPEG", quality=90, subsampling=0, optimize=True, progressive=True)
                return
        raise RuntimeError(f"{png.name}: Chrome failed: {r.stderr[-300:]!r}")


def _render_photo(title: str, png: Path, side: str | None) -> None:
    head, sub = split_title(title)
    art = art3d_for(png.stem)
    if art:
        right, tw, hw = f'<div class="img" style="background-image:url({art.as_uri()})"></div>', 660, 532
    elif side:
        right, tw, hw = f'<img class="sheet" src="{(ROOT / side).as_uri()}" alt="">', 700, 572
    else:
        right, tw, hw = "", 1200, 1000
    page = (PHOTO.replace("__RIGHT__", right).replace("__TW__", str(tw)).replace("__HW__", str(hw))
            .replace("__TITLE__", html.escape(head)).replace("__SUB__", f'<p class="sub">{html.escape(sub)}</p>' if sub else "")
            .replace("__LOGO__", (ROOT / "assets" / "blueroll-wordmark.svg").as_uri())
            .replace("__FONT__", (ROOT / "fonts" / "geist" / "geist-latin.woff2").as_uri()))
    _shoot(page, png)


def point_at(f: Path, card_url: str) -> bool:
    s = f.read_text()
    i, h = head_of(s)
    new = h
    if re.search(r'<meta property="og:image" content="[^"]*">', new):
        new = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{card_url}">', new)
    else:
        anchor = re.search(r'<meta property="og:(?:description|title)" content="[^"]*">', new)
        assert anchor, f"{f}: no og tags to put og:image after"
        new = new[:anchor.end()] + f'\n<meta property="og:image" content="{card_url}">' + new[anchor.end():]
    new = re.sub(r'<meta name="twitter:image" content="[^"]*">', f'<meta name="twitter:image" content="{card_url}">', new)
    new = re.sub(r'"image": *"https://blueroll\.app/(?:og-image\.png|uploads/og/[a-z0-9-]+\.(?:png|jpg))"', f'"image": "{card_url}"', new)
    new = new.replace('<meta name="twitter:card" content="summary">', '<meta name="twitter:card" content="summary_large_image">')
    # A portrait image's size tags no longer apply; the card is 1200x630.
    new = re.sub(r'<meta property="og:image:width" content="\d+">', '<meta property="og:image:width" content="2400">', new)
    new = re.sub(r'<meta property="og:image:height" content="\d+">', '<meta property="og:image:height" content="1260">', new)
    if new != h:
        f.write_text(new + s[i:])
        return True
    return False


def main() -> None:
    force = "--force" in sys.argv
    only = next((a.split("=", 1)[1] if "=" in a else sys.argv[sys.argv.index(a) + 1] for a in sys.argv if a.startswith("--only")), None)
    urls = re.findall(r"<loc>([^<]+)</loc>", (ROOT / "sitemap.xml").read_text())
    sides = json.loads(SIDES.read_text()) if SIDES.exists() else {}
    jobs = []
    for url in urls:
        f = file_for(url)
        if not f.exists() or (only and not str(f).endswith(only)):
            continue
        _, h = head_of(f.read_text())
        img = meta(h, "og:image")
        if keeps_own_image(img):
            continue
        slug = slug_for(url)
        if img and img.startswith(SITE + "uploads/") and "/uploads/og/" not in img:
            sides[slug] = img[len(SITE):].split("?")[0]  # a portrait PDF page: keep it, on the right of the card
        t = meta(h, "og:title")
        if not t:
            m = re.search(r"<title>([^<]*)</title>", h)
            t = html.unescape(m.group(1)) if m else "Blueroll"
        t = re.sub(r"\s*\|\s*Blueroll$", "", t).strip()
        jobs.append((url, f, t, OUT / f"{slug}.jpg"))
    OUT.mkdir(parents=True, exist_ok=True)
    SIDES.write_text(json.dumps(dict(sorted(sides.items())), indent=1) + "\n")
    todo = [j for j in jobs if force or not j[3].exists()]
    with cf.ThreadPoolExecutor(6) as ex:
        # A page with an engraving shows only the engraving; the PDF page goes on the card only when there is none.
        list(ex.map(lambda j: render(j[2], j[0], j[3], None if (art3d_for if THEMES[THEME].get('photo') else art_for)(j[3].stem) else sides.get(j[3].stem)), todo))
    changed = sum(point_at(f, SITE + f"uploads/og/{png.name}") for url, f, t, png in jobs)
    print(f"{len(jobs)} pages use a card, {len(todo)} cards made, {changed} pages changed")


if __name__ == "__main__":
    main()
