#!/usr/bin/env python3
"""The UK EHO inspection checklist: 38 checks in the three areas the officer scores.

  blueroll-eho-inspection-checklist.pdf    A4: checks 1 to 25, checks 26 to 38 with a fix list, the same two pages filled in
  blueroll-eho-inspection-checklist.xlsx   the checklist with a count for each area, a filled example, how to use
  blueroll-eho-inspection-checklist.docx   the two pages to edit and print

The page eho-inspection-checklist.html is edited by hand; its on-screen list has the same 38 checks in the same order
(main() compares the two). The limits are the ones on that page, with its sources. Run from the repo root:

    python3 _build/build_eho_checklist.py            everything; then recalculate the .xlsx
    python3 _build/build_eho_checklist.py --shots    the picture of the Excel sheet
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cleaning_pdfs as P  # noqa: E402
import office_files as X  # noqa: E402
import office_pages as O  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.formatting.rule import FormulaRule  # noqa: E402
from openpyxl.worksheet.datavalidation import DataValidation  # noqa: E402

E = P.E
STEM = "blueroll-eho-inspection-checklist"
IMG = "eho-checklist-uk-page"
URL = "https://blueroll.app/eho-inspection-checklist.html"
TITLE = "EHO inspection checklist"
CAFE = "St James's Cafe"

AREAS = [
    ("Food handling", [
        "Fridges at 5°C or below (the law says 8°C). Probe one and compare it with today's log",
        "Freezers at around −18°C, nothing thawed and refrozen",
        "Raw meat, fish and poultry in a separate fridge, or below ready-to-eat food",
        "Separate chopping boards and utensils for raw food, and staff use them",
        "Cooking checked with a clean probe: 70°C for 2 minutes or 75°C for 30 seconds",
        "Hot food held at 63°C or above; below that for no more than 2 hours",
        "Reheated food steaming hot all the way through, and reheated only once",
        "Hot food cooled quickly before it goes into the fridge",
        "Food covered, labelled and in date, older stock used first",
        "Defrosting in the fridge, not on the counter",
        "Hands washed with soap and warm water between tasks and after raw food",
        "Clean workwear, hair tied back, cuts covered; staff report illness before a shift",
        "Allergen information for every dish on today's menu, and staff know where it is",
    ]),
    ("Building and cleaning", [
        "Handwash basin used only for hands, with hot water, soap and paper towels",
        "Work surfaces clean and in good repair: no chips, cracks or peeling paint",
        "Floors, walls and ceilings clean: no grease, damaged tiles or mould",
        "Fridges, ovens, fryers, dishwasher and extraction filters clean and working",
        "Good lighting and working ventilation in every food area",
        "No signs of pests: droppings, gnaw marks or dead insects",
        "Gaps sealed around pipes and doors, fly screens in place",
        "Bins with lids, emptied regularly, and a clean outside bin area",
        "Cleaning chemicals labelled and stored away from food",
        "Separate cloths for raw food areas, or disinfected between uses",
        "A working probe thermometer and wipes, checked for accuracy",
        "Chopping boards in good condition: no deep cuts or warping",
    ]),
    ("Management and records", [
        "SFBB pack or HACCP plan written for your menu, updated when it changes",
        "Opening and closing checks filled in every day, with no gaps",
        "Temperature records up to date: fridges, freezers, cooking, hot holding",
        "Cleaning schedule in use: what, how often, by whom, signed off",
        "Problems written down, with what you did about them",
        "Training records on site: certificates, and inductions for new starters",
        "Supplier list and delivery checks, with invoices kept",
        "Pest control contract and visit reports, with any actions taken",
        "Allergen records up to date for every dish and menu change",
        "Records reviewed by a manager. The SFBB pack does it every 4 weeks",
        "Every point from your last inspection letter fixed, with evidence",
        "Staff can answer on handwashing, fridge temperatures, allergens and problems",
        "Business registered with the council, with current details",
    ]),
]
CHECKS = [(area, c) for area, cs in AREAS for c in cs]
# the filled example: number -> what to fix, who, by when
NO = {
    9: ("Open cream had no date. Labelled it", "TA", "done 18 Nov"),
    16: ("Grease behind the fryer. Deep clean", "PK", "Thu 19 Nov"),
    29: ("Two days not signed. Added to closing", "SR", "done 18 Nov"),
    36: ("Photo of the new door seal for the file", "SR", "Fri 20 Nov"),
}
ASK = [("What should this fridge read?", "5 or below. 8 is the legal limit"),
       ("A customer asks about allergens. What do you do?", "Open the matrix, check the dish, never guess"),
       ("A chilled delivery arrives too warm. What next?", "Send it back, ring them, write it down")]
EX = [("Date and time", "Wed 18 Nov 2026, 12:40"), ("Done by", "S Reid, manager")]
NOTE = ("Score yourself honestly", "a 5 needs every one of the three areas in good order. Fix the weakest area first: it sets the ceiling.")

CSS = """
td.yn { text-align: center; padding: 0; font-family: 'Caveat', cursive; font-size: 14pt; line-height: 1; color: #1d3a8a; }
td.num { color: #5c626b; font-size: 8pt; text-align: right; padding: 0 1.5mm 0 0; }
td.chk { font-size: 8.4pt; font-weight: 500; line-height: 1.2; padding-top: .3mm; padding-bottom: .3mm; text-wrap: balance; }
td.fix { font-family: 'Caveat', cursive; font-size: 11.5pt; line-height: .95; color: #1d3a8a; }
td.q { font-weight: 600; font-size: 8.8pt; }
.score { display: flex; justify-content: space-between; margin-top: 3mm; flex: none; }
.score div { display: flex; align-items: flex-end; gap: 2mm; font-size: 9pt; white-space: nowrap; }
.score b { font-weight: 600; } .score span { padding-bottom: 0; }
.score i { width: 14mm; border-bottom: 1px solid #5d6a64; height: 8mm; font: 500 15pt/9.2mm 'Caveat', cursive; color: #1d3a8a; text-align: center; }
table.chkl td { height: 5.9mm; } table.chkl tr.sec td { height: 6mm; }
"""


def rows_html(areas, start, example):
    out, n = [], start
    for area, checks in areas:
        out.append(f'<tr class="sec"><td colspan="5">{E(area)}</td></tr>')
        for c in checks:
            yes = no = fix = ""
            if example and n in NO:
                what, who, when = NO[n]
                no, fix = "&#10007;", E(f"{what}, {who}, {when}")
            elif example:
                yes = "&#10003;"
            out.append(f'<tr class="w"><td class="num">{n}</td><td class="chk">{E(c)}</td><td class="yn v">{yes}</td>'
                       f'<td class="yn v">{no}</td><td class="fix v">{fix}</td></tr>')
            n += 1
    head = ('<tr><th style="width:4.5%"></th><th style="width:57.5%">Check</th><th class="c v" style="width:5.5%">Yes</th>'
            '<th class="c v" style="width:5.5%">No</th><th class="v">If no: what to fix,<br>who, by when</th></tr>')
    return f'<table class="chkl"><thead>{head}</thead><tbody>{"".join(out)}</tbody></table>'


def page_one(example):
    lead = f"Filled example from {E(CAFE)}, a sample business." if example else "Walk the kitchen during an ordinary service, the way the officer would."
    return P.page(P.head(TITLE, lead), P.fields(*(EX if example else [(a, "") for a, _ in EX])),
                  P.grow(rows_html(AREAS[:2], 1, example)), P.foot(TITLE))


def page_two(example):
    ask = "".join(f'<tr class="w"><td class="q">{E(q)}</td><td class="fix v">{E(a) if example else ""}</td></tr>' for q, a in ASK)
    ask = ('<table><thead><tr><th style="width:50%">Ask whoever is on shift</th><th class="v">What they said</th></tr></thead>'
           f'<tbody>{ask}</tbody></table>')
    yes = [sum(1 for i, (a, _) in enumerate(CHECKS, 1) if a == area and i not in NO) for area, _ in AREAS]
    score = "".join(f'<div><b>{E(area)}</b><i>{y if example else ""}</i><span>of {len(cs)}</span></div>' for (area, cs), y in zip(AREAS, yes))
    return P.page(P.head("Records and staff", "The papers the officer asks to see, and the questions your team should be able to answer."),
                  P.grow(rows_html(AREAS[2:], 26, example)),
                  f'<div class="fixed" style="margin-top:5mm">{ask}</div>',
                  "<h2>Count the yes answers</h2>", f'<div class="score">{score}</div>',
                  f'<p class="note" style="margin-top:4mm"><b>{E(NOTE[0])}:</b> {E(NOTE[1])}</p>', P.foot(TITLE))


def build_pdf():
    out = P.ROOT / f"{STEM}.pdf"
    P.render([page_one(False), page_two(False), page_one(True), page_two(True)], "A4", "210mm", "297mm", out,
             "EHO inspection checklist (UK): 38 checks | Blueroll", extra_css=CSS)
    P.previews(out, IMG)


# ================================================================ Excel and Word

HEADS = ["Area", "Check", "Yes or No", "If no: what to fix", "Who", "By when"]


def xl_sheet(wb, tab, example):
    ws = wb.create_sheet(tab)
    first = 3 + 5 + 1 + 1  # title, lead, five lines of fields, a gap, the header
    last = first + len(CHECKS) - 1
    count = lambda a: f'=COUNTIFS($A${first}:$A${last},"{a}",$C${first}:$C${last},"Yes")&" of "&COUNTIF($A${first}:$A${last},"{a}")&" yes"'  # noqa: E731
    meta = list(EX if example else [(a, "") for a, _ in EX]) + [(a, count(a)) for a, _ in AREAS]
    lead = (f"Filled example from {CAFE}, a sample business." if example else
            "Pick Yes or No for each check. The lines above the table count the yes answers in each area.")
    row = X.xl_head(ws, TITLE, lead, len(HEADS), meta)
    assert row + 1 == first, (row, first)
    rows = []
    for i, (area, c) in enumerate(CHECKS, start=1):
        fix = NO.get(i) if example else None
        rows.append((area, c, ("No" if fix else "Yes") if example else "", *(fix[:2] + (fix[2][:1].upper() + fix[2][1:],) if fix else ("", "", ""))))
    a, b = X.xl_table(ws, row, HEADS, [25, 84, 11, 40, 9, 15], rows, aligns=[None, None, "center", None, "center", None], hand_from=3)
    assert (a, b) == (first, last), (a, b)
    for k in range(first, last + 1):
        ws.row_dimensions[k].height = 22
    dv = DataValidation(type="list", formula1='"Yes,No"', allow_blank=True, showErrorMessage=False)
    ws.add_data_validation(dv)
    dv.add(f"C{first}:C{last}")
    for rng, f, fill in ((f"C{first}:C{last}", f'$C{first}="Yes"', X.OK), (f"C{first}:F{last}", f'$C{first}="No"', X.RED)):
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f], fill=fill))
    X.xl_notes(ws, last + 2, [NOTE], len(HEADS))


SOURCES = [("Food hygiene for your business, GOV.UK", "https://www.gov.uk/food-hygiene-businesses"),
           ("Safer food, better business, Food Standards Agency, GOV.UK", "https://www.gov.uk/government/publications/safer-food-better-business-sfbb"),
           ("Food Hygiene Rating Scheme guidance for businesses, GOV.UK", "https://www.gov.uk/government/publications/food-hygiene-rating-scheme-fhrs-guidance-for-businesses/food-hygiene-rating-scheme-fhrs-guidance-for-businesses")]


def build_xlsx():
    wb = Workbook()
    wb.remove(wb.active)
    xl_sheet(wb, "Checklist", False)
    xl_sheet(wb, "Filled example", True)
    X.xl_howto(wb, ["Do it on an ordinary busy day, without telling the team first. Real inspections usually come without notice.",
                    "Walk the kitchen and pick Yes or No for each check. A No turns red: write what to fix, who and by when in the same line.",
                    "Look at the three counts at the top and start with the weakest area.",
                    "Copy the Checklist tab for the next time, so you can see what has changed."], SOURCES, URL)
    X.xl_save(wb, STEM, f"{TITLE} (UK)")


def build_docx():
    d = X.dx_new(f"{TITLE} (UK)")
    n = 1
    for k, (title, lead, areas) in enumerate(((TITLE, "Walk the kitchen during an ordinary service, the way the officer would.", AREAS[:2]),
                                              ("Records and staff", "The papers the officer asks to see.", AREAS[2:]))):
        X.dx_title(d, title, lead, [(a, "") for a, _ in EX] if k == 0 else (), new_page=k > 0)
        for j, (area, checks) in enumerate(areas):
            if j:
                d.add_paragraph().paragraph_format.line_spacing = 0.5
            rows = [(str(n + i), c, "", "", "") for i, c in enumerate(checks)]
            n += len(checks)
            X.dx_table(d, ["", area, "Yes", "No", "If no: what to fix, who, by when"], [5, 58, 7, 7, 34], rows, size=8.5, height=7.2,
                       aligns=["center", None, "center", "center", None], bold_first=False)
    d.add_paragraph().paragraph_format.line_spacing = 0.5
    X.dx_table(d, ["Ask whoever is on shift", "What they said"], [50, 50], [(q, "") for q, _ in ASK], size=9, height=10)
    X.dx_notes(d, [NOTE])
    X.dx_sources(d, SOURCES, URL)
    X.dx_save(d, STEM)


def crop_shot(rows=24):
    """The picture for the page stops after the first rows: the two areas with a No in red are enough."""
    from PIL import Image
    f = P.ROOT / "uploads" / "eho-inspection-checklist-excel.png"
    im = Image.open(f).convert("RGB")
    px = im.load()
    lines = [y for y in range(im.height) if px[10, y][0] < 150]  # the rules between the row numbers
    im.crop((0, 0, im.width, lines[rows + 1] + 1)).quantize(128, dither=Image.Dither.NONE).save(f, optimize=True)
    print("cropped", f.name, im.width, lines[rows + 1] + 1)


def compare():
    """The list on the page has the same number of checks in each area."""
    t = (P.ROOT / "eho-inspection-checklist.html").read_text()
    got = [len(re.findall(r'class="cl-item"', x)) for x in re.split(r'<div class="cl-cat"', t)[1:]]
    assert got == [len(cs) for _, cs in AREAS], got


def main():
    if "--shots" in sys.argv:
        O.shot(STEM, "Filled example")
        crop_shot()
        return
    compare()
    build_pdf()
    build_xlsx()
    build_docx()


if __name__ == "__main__":
    main()
