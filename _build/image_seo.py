#!/usr/bin/env python3
"""Tell Google Images which picture stands for each template page: the blank sheet.

The blank sheet already ranks above the filled-in one, so on every page below it is the
primaryImageOfPage (WebPage JSON-LD), and the og:image where the page has no landscape share
card of its own. The page may be previewed large, and sitemap.xml lists its sheets under the
exact addresses the page uses. Those addresses never change: a new one starts from zero.

Safe to run again. The template builders call stamp() for the pages they write;
for the pages edited by hand run it from the repo root:

    python3 _build/image_seo.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://blueroll.app"

# page: (blank sheet, use it as og:image too). False keeps the page's own 1200x630 share card.
PAGES = {
    "restaurant-cleaning-checklist.html": ("cleaning-us-page-1.png", True),
    "kitchen-cleaning-schedule-template.html": ("cleaning-uk-page-1.png", True),
    "fridge-temperature-log.html": ("temperature-uk-page-1.png", True),
    "food-temperature-log.html": ("temperature-us-page-1.png", True),
    "cooling-log-template.html": ("cooling-uk-page-1.png", True),
    "hot-holding-temperature-record-sheet.html": ("hot-holding-uk-page-1.png", True),
    "opening-closing-checks-template.html": ("opening-closing-uk-page-1.png", True),
    "delivery-temperature-record-sheet.html": ("delivery-record-uk-page-1.png", True),
    "food-waste-log-template.html": ("food-waste-log-uk-page-1.png", True),
    "probe-calibration-log-template.html": ("probe-calibration-uk-page-1.png", True),
    "pest-control-log-template.html": ("pest-control-log-uk-page-1.png", True),
    "staff-training-record-template.html": ("staff-training-record-uk-page-1.png", True),
    "dishwasher-temperature-log.html": ("dishwasher-log-uk-page-1.png", True),
    "grease-trap-cleaning-log.html": ("grease-trap-log-uk-page-1.png", True),
    "ice-machine-cleaning-log.html": ("ice-machine-log-uk-page-1.png", True),
    "kitchen-prep-list-template.html": ("prep-list-uk-page-1.png", True),
    "food-safety-policy-template.html": ("food-safety-policy-uk-page-1.png", True),
    "haccp-template-butchers.html": ("haccp-plan-butchers-uk-page-1.png", True),
    "haccp-template-catering.html": ("haccp-plan-catering-uk-page-1.png", True),
    "sfbb-diary-template.html": ("sfbb-diary-uk-page-1.png", True),
    "restaurant-opening-checklist.html": ("opening-checklist-uk-page-1.png", True),
    "14-allergens-uk.html": ("14-allergens-poster-uk-page-1.png", True),
    "eho-inspection-checklist.html": ("eho-checklist-uk-page-1.png", True),
    "allergen-matrix.html": ("allergen-matrix-template-1.webp", False),
    "free-haccp-template.html": ("haccp/page-06.webp", False),
    "restaurant-health-inspection-checklist.html": ("inspection/page-01.webp", False),
}
SHEET = re.compile(r"^/uploads/(?:[a-z0-9-]+-page-\d+\.png|[a-z0-9-]+-excel\.png|allergen-matrix-template-\d\.webp|(?:haccp|inspection)/page-\d+\.webp)(?:\?v=\w+)?$")
LD = re.compile(r'<script type="application/ld\+json" data-image-seo>.*?</script>\n', re.S)
ROBOTS = '<meta name="robots" content="max-image-preview:large">\n'


def sheets(page):
    """The page's sheets in order, once each, as (src, alt, width, height): only the ones with an alt."""
    out = {}
    for tag in re.findall(r"<img\b[^>]*>", page):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        if SHEET.match(a.get("src", "")) and a.get("alt") and a["src"] not in out:
            out[a["src"]] = (a["src"], html.unescape(a["alt"]), int(a["width"]), int(a["height"]))
    return list(out.values())


def main_sheet(file, page):
    name = "/uploads/" + PAGES[file][0]
    found = [s for s in sheets(page) if s[0].split("?")[0] == name]
    assert len(found) == 1, (file, name, found)
    return found[0]


def stamp(file, page):
    """`page` with its blank sheet named as the main image. Pages not listed come back unchanged."""
    if file not in PAGES:
        return page
    src, alt, w, h = main_sheet(file, page)
    url = SITE + src
    title = html.unescape(re.search(r"<title>(.*?)</title>", page).group(1)).replace(" | Blueroll", "")
    ld = {"@context": "https://schema.org", "@type": "WebPage", "url": f"{SITE}/{file}", "name": title,
          "primaryImageOfPage": {"@type": "ImageObject", "contentUrl": url, "width": w, "height": h, "caption": alt}}
    block = '<script type="application/ld+json" data-image-seo>' + json.dumps(ld, ensure_ascii=False) + "</script>\n"
    page = LD.sub("", page)
    first = page.index('<script type="application/ld+json">')
    page = page[:first] + block + page[first:]
    if PAGES[file][1]:
        for attr in ('property="og:image"', 'name="twitter:image"'):
            page, n = re.subn(rf'(<meta {attr} content=")[^"]*(">)', lambda m: m[1] + url + m[2], page)
            assert n == 1, (file, attr, n)
    if 'name="robots"' not in page:
        page = page.replace('<meta property="og:type"', ROBOTS + '<meta property="og:type"', 1)
    assert "max-image-preview:large" in page, file
    return page


def sitemap(xml, pages):
    """List each page's sheets first, at the addresses the page uses; keep its other images, matched the same way."""
    for file, page in pages.items():
        row = re.search(rf"  <url><loc>{re.escape(f'{SITE}/{file}')}</loc>.*?</url>", xml)
        assert row, file
        used = {m.split("?")[0]: m for m in re.findall(r'<img\b[^>]*?src="(/[^"]+)"', page)}
        old = [l[len(SITE):].split("?")[0] for l in re.findall(r"<image:loc>(.*?)</image:loc>", row[0])]
        locs = dict.fromkeys([main_sheet(file, page)[0]] + [s[0] for s in sheets(page)] + [used.get(o, o) for o in old])
        new = re.sub(r"<image:image.*</image:image>", "", row[0])
        new = new.replace("</url>", "".join(f"<image:image><image:loc>{SITE}{l}</image:loc></image:image>" for l in locs) + "</url>")
        xml = xml.replace(row[0], new)
    return xml


def main():
    pages = {}
    for file in PAGES:
        path = ROOT / file
        before = path.read_text()
        pages[file] = after = stamp(file, before)
        if after != before:
            path.write_text(after)
        print(f"{file}: {main_sheet(file, after)[0]}, {len(sheets(after))} sheets{'' if after != before else ' (no change)'}")
    sm = ROOT / "sitemap.xml"
    sm.write_text(sitemap(sm.read_text(), pages))


if __name__ == "__main__":
    main()
