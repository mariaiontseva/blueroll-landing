#!/usr/bin/env python3
"""The template links in the footer of every page: one list here, written into all pages. Safe to run again.

    python3 _build/footer.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = [("free-haccp-template.html", "HACCP plan template"), ("haccp-template-butchers.html", "HACCP plan for butchers"),
             ("haccp-template-catering.html", "HACCP plan for catering"), ("allergen-matrix.html#template", "Allergen matrix template"),
             ("food-safety-policy-template.html", "Food safety policy"), ("sfbb-diary-template.html", "SFBB diary"), ("sfbb-guide.html", "Safer Food, Better Business guide"), ("14-allergens-uk.html", "The 14 allergens"),
             ("natashas-law-2026.html", "Natasha's Law 2027"), ("natashas-law-label-maker.html", "Natasha's Law label maker")]
SHEETS = [("opening-closing-checks-template.html", "Opening and closing checks"), ("kitchen-cleaning-schedule-template.html", "Kitchen cleaning schedule"),
          ("fridge-temperature-log.html", "Fridge temperature log"), ("delivery-temperature-record-sheet.html", "Delivery record"),
          ("hot-holding-temperature-record-sheet.html", "Hot holding record"), ("cooling-log-template.html", "Cooling log"),
          ("probe-calibration-log-template.html", "Probe calibration record"), ("food-waste-log-template.html", "Food waste log"),
          ("pest-control-log-template.html", "Pest control log"), ("staff-training-record-template.html", "Staff training record"),
          ("dishwasher-temperature-log.html", "Dishwasher temperature log"), ("grease-trap-cleaning-log.html", "Grease trap cleaning log"),
          ("ice-machine-cleaning-log.html", "Ice machine cleaning log"), ("kitchen-prep-list-template.html", "Kitchen prep list")]


def col(head, links):
    return ('      <div class="bf-col">\n        <p class="bf-h">' + head + "</p>\n"
            + "".join(f'        <a href="/{u}">{t}</a>\n' for u, t in links) + "      </div>\n")


def main():
    new, n = col("Free templates", TEMPLATES) + col("Record sheets", SHEETS), 0
    for p in sorted(ROOT.rglob("*.html")):
        if "_build" in p.parts:
            continue
        s = p.read_text(encoding="utf-8")
        t, k = re.subn(r' *<div class="bf-col">\s*<p class="bf-h">Free templates</p>.*?</div>\n(?: *<div class="bf-col">\s*<p class="bf-h">Record sheets</p>.*?</div>\n)?', lambda m: new, s, flags=re.S)
        if k:
            assert k == 1, p
            n += 1
            if t != s:
                p.write_text(t, encoding="utf-8")
    print("footer on", n, "pages")


if __name__ == "__main__":
    main()
