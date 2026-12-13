#!/usr/bin/env python3
"""Put the Excel and Word files on the template pages.

add_files(page, stem) is called by build_cleaning_pages.build() for every page whose config has "files": stem.
Three pages are edited by hand and never rebuilt, so main() patches them in place. Both are safe to run again.

    python3 _build/office_pages.py            patch the hand-edited pages
    python3 _build/office_pages.py --shots    also draw the pictures of the Excel sheets (needs LibreOffice)
"""
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

CSS = """<style data-office>
.g-files { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; margin: 12px 0 14px; }
.g-file { display: flex; align-items: center; justify-content: center; min-height: 44px; background: #fff; border: 1px solid #cfe6d9; border-radius: 10px; font-size: 14.5px; font-weight: 700; color: #1f7a52; text-decoration: none; }
.g-file:hover { background: #eaf4ee; }
.tp-excel img { display: block; width: 100%; height: auto; border: 1px solid #e2e4e8; border-radius: 10px; }
@media (min-width: 961px) {
  .tp-split.tp-office { grid-template-columns: minmax(0, 4fr) minmax(0, 7fr); gap: 56px; }
  .tp-split.tp-office.tp-left { grid-template-columns: minmax(0, 7fr) minmax(0, 4fr); }
}
</style>
"""
JS = """<script data-office>
document.addEventListener('click', function (e) {
  var a = e.target.closest && e.target.closest('.g-file');
  if (a && typeof gtag === 'function') gtag('event', 'template_format_download', { format: a.textContent.trim(), placement: location.pathname, transport_type: 'beacon' });
});
</script>
"""


def row(stem, pdf):
    links = ((pdf, "PDF"), (f"{stem}.xlsx", "Excel"), (f"{stem}.docx", "Word"))
    return '<div class="g-files">' + "".join(f'<a class="g-file" href="/{f}" download>{t}</a>' for f, t in links) + "</div>"


def add_files(page, stem):
    """The three files under "Downloading", in every gate; the click on each is counted."""
    for ext in ("xlsx", "docx"):
        assert (ROOT / f"{stem}.{ext}").exists(), f"{stem}.{ext}"
    pdf = re.search(r"(?:var PDF = |a\.href = )'/([^']+\.pdf)'", page).group(1)
    page = re.sub(r"<style data-office>.*?</style>\n", "", page, flags=re.S)
    page = re.sub(r"<script data-office>.*?</script>\n", "", page, flags=re.S)
    page = re.sub(r'\s*<div class="g-files">.*?</div>', "", page, flags=re.S)
    r = row(stem, pdf)
    # UK: under the "downloading" line, above the free-setup offer. US: under the green bar.
    page, a = re.subn(r'(<div style="[^"]*">&#10003; Your PDF is downloading\.</div>)', lambda m: m.group(1) + "\n            " + r, page)
    page, b = re.subn(r"(<span style=\"[^\"]*\">Downloading\. Check your Downloads folder</span>\s*</div>)", lambda m: m.group(1) + "\n          " + r, page)
    assert a + b == page.count("data-gate=\""), (a, b, page.count('data-gate="'))
    page = page.replace(">Send me the PDF<", ">Send me the files<")
    page = page.replace("The PDF downloads straight away. We also email", "The PDF downloads straight away, with Excel and Word next to it. We also email")
    page = page.replace("</head>", CSS + "</head>", 1) if "</head>" in page else page
    page = page.replace("</body>", JS + "</body>", 1)
    page = page.replace('"encodingFormat": "application/pdf"', '"encodingFormat": ' + json.dumps(["application/pdf", XLSX, DOCX]))
    assert page.count("data-office") == 2 and page.count('class="g-files"') == a + b
    return page


def shot(stem, sheet, width=1600):
    """A picture of one sheet of the workbook, with the column letters and row numbers Excel shows."""
    from openpyxl import load_workbook
    from PIL import Image, ImageChops
    with tempfile.TemporaryDirectory() as tmp:
        wb = load_workbook(ROOT / f"{stem}.xlsx")
        for ws in list(wb):
            if ws.title != sheet:
                wb.remove(ws)
        ws = wb[sheet]
        ws.print_options.headings = True
        ws.page_setup.fitToHeight = 1
        ws.oddFooter.left.text = ws.oddFooter.right.text = ""
        src = Path(tmp) / "x.xlsx"
        wb.save(src)
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", tmp, str(src)], check=True, capture_output=True, timeout=180)
        subprocess.run(["pdftoppm", "-r", "260", "-png", "-f", "1", "-l", "1", str(Path(tmp) / "x.pdf"), str(Path(tmp) / "p")], check=True)
        im = Image.open(next(Path(tmp).glob("p*.png"))).convert("RGB")
    im = im.crop(ImageChops.difference(im, Image.new("RGB", im.size, "#fff")).getbbox())
    # tint the strip of letters and numbers, as Excel does, and soften its black lines
    px = im.load()
    x0 = next(x for x in range(im.width) if px[x, im.height // 4][0] < 120 and x > 20)
    y0 = next(y for y in range(im.height) if px[im.width // 2, y][0] < 40 and px[im.width // 2, y][1] > 60)
    for box in ((0, 0, im.width, y0), (0, y0, x0 + 1, im.height)):
        part = im.crop(box).point(lambda v: 96 + round(v * 148 / 255))
        im.paste(part, box[:2])
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    out = ROOT / "uploads" / f"{stem.replace('blueroll-', '')}-excel.png"
    im.quantize(128, dither=Image.Dither.NONE).save(out, optimize=True)
    print("drew", out.name, im.size, out.stat().st_size // 1024, "KB")


def picture(stem, alt, style="margin: 0;"):
    from PIL import Image
    name = f"{stem.replace('blueroll-', '')}-excel.png"
    w, h = Image.open(ROOT / "uploads" / name).size
    return f'<figure class="tp-excel" style="{style}"><img src="/uploads/{name}" width="{w}" height="{h}" alt="{alt}" loading="lazy"></figure>'


SHOTS = {
    "blueroll-fridge-temperature-log": ("Filled example", "Fridge temperature log in Excel: a week of readings in &deg;C, with the one above 5&deg;C in amber and what was done about it"),
    "blueroll-food-temperature-log": ("Filled example", "Food temperature log in Excel: a week of cooler and freezer readings in &deg;F, with the one above 41&deg;F in red and what was done about it"),
    "blueroll-kitchen-cleaning-schedule": ("Filled example", "Kitchen cleaning schedule in Excel: each job with how often, the method, and green initials for the days it was done"),
    "blueroll-restaurant-cleaning-checklist": ("Filled example", "Restaurant cleaning checklist in Excel: kitchen, front of house and restroom tasks with green initials for each day"),
    "blueroll-haccp-plan-template": ("Filled example", "HACCP plan template in Excel, filled in for a cafe: seven steps with the hazard, safe limit, check, action and record"),
}


def section(stem, h2, blocks):
    """A config section for the page builders: what the Excel and Word files do, next to a picture of the sheet."""
    return {"type": "split", "id": "excel-word", "shape": "tp-office", "media": picture(stem, SHOTS[stem][1]), "h2": h2, "blocks": blocks}


CLEANING = {
    "kitchen-cleaning-schedule-template.html": {
        "stem": "blueroll-kitchen-cleaning-schedule",
        "title": "Kitchen Cleaning Schedule Template: Excel, PDF | Blueroll",
        "desc": "Free HACCP kitchen cleaning schedule template for UK food businesses, in Excel, Word and PDF: daily, weekly and monthly jobs and a filled-in example. A4.",
        "lede": ("A printable A4 cleaning schedule for UK kitchens", "A cleaning schedule for UK kitchens in Excel, Word and printable A4 PDF"),
        "h2": "The cleaning schedule in Excel and Word",
        "blocks": [("p", "Change the jobs, how often and the products to match your kitchen, then print it or fill it in on a computer."),
                   ("ul", ["In Excel, type your initials on the day. The cell turns green and the last column counts how many times the job was done.",
                           "In Word, the same schedule opens as a page you can edit: add your name, delete rows, print.",
                           "Both have the monthly and deep-clean log and a filled-in example."])],
    },
    "restaurant-cleaning-checklist.html": {
        "stem": "blueroll-restaurant-cleaning-checklist",
        "title": "Restaurant Cleaning Checklist: PDF, Excel, Word | Blueroll",
        "desc": "Free restaurant cleaning checklist in PDF, Excel and Word: daily kitchen, front-of-house and restroom tasks, plus weekly and monthly jobs, per FDA Food Code.",
        "lede": ("Eight printable sheets for the kitchen, front of house and restrooms:", "Eight printable sheets, plus Excel and Word versions, for the kitchen, front of house and restrooms:"),
        "h2": "The cleaning checklist in Excel and Word",
        "blocks": [("p", "Change the tasks to match your restaurant, then print it or fill it in on a computer."),
                   ("ul", ["In Excel, type your initials on the day. The cell turns green and the last column counts how many times the task was done.",
                           "In Word, the same checklist opens as a page you can edit: add your name, delete rows, print.",
                           "Both have the weekly and monthly log and a filled-in example."])],
    },
}

HACCP = {
    "stem": "blueroll-haccp-plan-template",
    "title": "Free HACCP Plan Template UK: Word, Excel, PDF | Blueroll",
    "desc": "Free UK HACCP plan template in Word, Excel and PDF: seven steps for your kitchen, a filled café example, temperature log, cleaning schedule, allergen matrix.",
}


def retitle(page, title, desc):
    old_t = re.search(r"<title>(.*?)</title>", page).group(1)
    old_d = re.search(r'<meta name="description" content="([^"]*)"', page).group(1)
    t, d = html.escape(title, quote=False), html.escape(desc, quote=False)
    assert 50 <= len(title) <= 60 and 140 <= len(desc) <= 158, (len(title), title, len(desc), desc)
    page = page.replace(f"<title>{old_t}</title>", f"<title>{t}</title>")
    for a, b in ((old_t, t), (old_d, d)):
        page = page.replace(f'content="{a}"', f'content="{b}"')
    return page


BLOCK = re.compile(r"\n<!-- office -->.*?<!-- /office -->\n", re.S)


def flip(tail):
    """Swap the white and grey bands."""
    return re.sub(r'<section class="tp-band( tp-white)?"',
                  lambda m: '<section class="tp-band"' if m.group(1) else '<section class="tp-band tp-white"', tail)


def patch_cleaning():
    from build_cleaning_pages import section_html
    for file, c in CLEANING.items():
        page = (ROOT / file).read_text()
        page = retitle(page, c["title"], c["desc"])
        if c["lede"][1] not in page:
            assert page.count(c["lede"][0]) == 1, (file, c["lede"][0])
            page = page.replace(*c["lede"])
        m = BLOCK.search(page)
        if m:  # patched before: take the band out and put the colours back
            page = page[:m.start()] + "\n" + flip(page[m.end():])
        # in front of the questions, in their colour; the bands after it swap colours
        i = page.rindex('\n<section class="tp-band', 0, page.index("<h2>Frequently asked questions</h2>"))
        white = page.startswith('\n<section class="tp-band tp-white"', i)
        band = section_html(section(c["stem"], c["h2"], c["blocks"]), white, False, None)
        page = page[:i] + "\n<!-- office -->" + band + "\n<!-- /office -->\n" + flip(page[i + 1:])
        page = add_files(page, c["stem"])
        (ROOT / file).write_text(page)
        print("patched", file)


def patch_haccp():
    c = HACCP
    path = ROOT / "free-haccp-template.html"
    page = retitle(path.read_text(), c["title"], c["desc"])
    page = page.replace("Free PDF, 22\u00a0pages, December 2026 edition", "Free 22-page PDF with Word and Excel, December 2026 edition")
    page = page.replace("Free HACCP Plan Template UK (PDF + Daily Logs)", "Free HACCP plan template")
    page = re.sub(r"\n+<!-- office -->.*?<!-- /office -->\n+", "\n\n", page, flags=re.S)
    band = f"""
<section class="hp-sec" aria-labelledby="haccp-office">
  <h2 id="haccp-office">The plan in Word and Excel</h2>
  <p class="hp-intro">Type your own plan instead of writing it by hand. Both files have the seven steps blank, the same plan filled in for a caf&eacute;, and a daily temperature log. In Excel the log marks each reading safe or not.</p>
  {picture(c["stem"], SHOTS[c["stem"]][1], "margin: 28px 0 0;")}
</section>"""
    mark = '\n<section class="hp-sec" aria-labelledby="haccp-pack">'
    assert page.count(mark) == 1
    page = re.sub(r"\n+" + re.escape(mark), lambda m: "\n\n<!-- office -->" + band + "\n<!-- /office -->\n" + mark, page, count=1)
    path.write_text(add_files(page, c["stem"]))
    print("patched free-haccp-template.html")


def main():
    if "--shots" in sys.argv:
        for stem, (sheet, _) in SHOTS.items():
            shot(stem, sheet)
    patch_cleaning()
    patch_haccp()


if __name__ == "__main__":
    main()
