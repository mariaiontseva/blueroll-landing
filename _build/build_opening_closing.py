#!/usr/bin/env python3
"""Opening and closing checks template (UK): the PDF, its previews and the landing page.

    blueroll-opening-closing-checks.pdf     A4: weekly sheet, filled example, extra checks log
    uploads/opening-closing-uk-page-N.png   previews
    opening-closing-checks-template.html    source haccp-template:opening-closing:<placement> (gets the drip)

The checks are the Food Standards Agency's own, from the "Opening and closing checks" and "Extra checks"
safe methods of Safer Food, Better Business for caterers (sheet wording shortened, meaning kept). The look of
the sheets and of the page comes from build_cleaning_pdfs.py and build_cleaning_pages.py, so this page matches
the cleaning schedule, the temperature logs and the allergen matrix. Run from the repo root:

    python3 _build/build_opening_closing.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cleaning_pdfs as P  # noqa: E402
import build_cleaning_pages as W  # noqa: E402

E = P.E
NAME = "opening and closing checks template"
PDF = "blueroll-opening-closing-checks.pdf"
STEM = "opening-closing-uk-page"
URL = "https://blueroll.app/opening-closing-checks-template.html"

OPENING = [
    "Fridges, chilled displays and freezers working properly",
    "Other equipment (e.g. oven) working properly",
    "Staff fit for work and in clean work clothes",
    "Surfaces, equipment and utensils clean and disinfected",
    "No sign of pests in any area",
    "Plenty of soap, paper towels and sanitiser",
    "Hot running water at every sink and handwash basin",
    "Probe thermometer working, probe wipes available",
    "Allergen information right for everything on sale",
    "Cleaning done as the cleaning schedule says",
]
CLOSING = [
    "All food covered, labelled and in the fridge or freezer",
    "Food on its use-by date thrown away",
    "Dirty cleaning equipment cleaned or thrown away",
    "Waste out, new bags in the bins",
    "Prep areas clean and disinfected",
    "All washing up finished",
    "Floors swept and clean",
    "&lsquo;Prove it&rsquo; checks recorded",
    "Cleaning done as the cleaning schedule says",
]

# The filled example: St James's Cafe, Monday to Thursday. Ticks, one fridge problem on Tuesday.
EX_DAYS = 4
EX_WHO = {"open": ["PK", "TA", "PK", "SR"], "close": ["SR", "SR", "TA", "SR"], "sign": ["SR", "SR", "SR", "SR"]}
EX_CROSS = {("open", 0, 1)}  # Tuesday: fridge 2 too warm at opening

SHEET_CSS = """
td { height: 7mm; }
td.item { font-size: 8.4pt; }
td.own { color: #8a9099; font-style: italic; font-weight: 400; }
tr.x td { height: 11.5mm; }
"""


def check_rows(kind, items, example):
    rows = []
    for r, text in enumerate(items + ["Your own check"]):
        own = r == len(items)
        cells = []
        for d in range(7):
            mark = ""
            if example and d < EX_DAYS and not own:
                mark = "&#10007;" if (kind, r, d) in EX_CROSS else "&#10003;"
            cells.append(f'<td class="cell v">{mark}</td>')
        cls = "item own" if own else "item"
        rows.append(f'<tr class="w"><td class="{cls}">{text}</td>' + "".join(cells) + "</tr>")
    return rows


def sign_row(label, key, example):
    who = EX_WHO[key] if example else []
    cells = "".join(f'<td class="cell v">{E(who[d]) if d < len(who) else ""}</td>' for d in range(7))
    return f'<tr class="w"><td class="item">{label}</td>{cells}</tr>'


def weekly(example):
    th = '<tr><th style="width:44%">Check</th>' + P.day_heads() + "</tr>"
    rows = ['<tr class="sec"><td colspan="8">Opening checks, before food prep starts</td></tr>']
    rows += check_rows("open", OPENING, example)
    rows.append('<tr class="sec"><td colspan="8">Closing checks, before the last person leaves</td></tr>')
    rows += check_rows("close", CLOSING, example)
    rows.append('<tr class="sec"><td colspan="8">Sign-off</td></tr>')
    rows += [sign_row("Opening checks done by", "open", example), sign_row("Closing checks done by", "close", example),
             sign_row("Manager: safe methods followed today", "sign", example)]
    table = f'<table><thead>{th}</thead><tbody>{"".join(rows)}</tbody></table>'
    if example:
        lead = "Filled example from St James's Cafe, up to Thursday. A cross means a check failed: say what you did."
        top = P.fields(("Week starting", "Mon 16 Nov 2026"), ("Business", "St James's Cafe"))
        notes = P.write("Problems and what you did", 2,
                        "Tue 07:40 fridge 2 at 9&deg;C. Food moved to fridge 1 and checked, engineer called, "
                        "fridge 2 back at 4&deg;C by 11:30 - PK. Probe checked in ice water Wed: 0.4&deg;C - TA.")
    else:
        lead = "Tick each check when it is done. A cross means it failed: write below what you did about it."
        top = P.fields(("Week starting", ""), ("Business", ""))
        notes = P.write("Problems and what you did", 2)
    return P.page(P.head("Opening and closing checks", lead), top, P.grow(table), notes, P.foot(NAME))


EXTRA = [
    ("Deep clean", "Behind equipment, vents, walls, ceilings, outside waste area"),
    ("Maintenance", "Clear drains and fridge and freezer condensers; check for damage"),
    ("Dishwasher", "Food debris and limescale off jets, filters and drains; door seals"),
    ("Probe thermometer", "Boiling water within 1&deg;C of 100&deg;C, melting ice within 1&deg;C of 0&deg;C"),
    ("Pest control", "Gaps where pests could get in, signs of pests, food covered in store"),
    ("", ""),
]


def extra():
    th = ('<tr><th style="width:17%">Extra check</th><th style="width:35%">What to do</th>'
          '<th class="v" style="width:12%">How often</th><th class="v" style="width:11%">Date done</th>'
          '<th class="v" style="width:9%">Done by</th><th class="v">Notes</th></tr>')
    rows = "".join(f'<tr class="w x"><td class="item">{c}</td><td class="sub">{d}</td>' + '<td class="hand v"></td>' * 4 + "</tr>"
                   for c, d in EXTRA)
    table = f'<table><thead>{th}</thead><tbody>{rows}</tbody></table>'
    text = ('<div class="cols">'
            '<div class="text"><h3>Every day</h3><ol>'
            '<li>The first person in does the opening checks before food prep starts.</li>'
            '<li>The last person out does the closing checks.</li>'
            '<li>Anything that fails goes in the notes, with what you did about it.</li>'
            '<li>The manager signs the day: checks done, safe methods followed.</li></ol></div>'
            '<div class="text"><h3>What an inspector looks for</h3><ul>'
            '<li>Checks ticked every day, at the time, by the person who did them.</li>'
            '<li>A note of what you did when something went wrong.</li>'
            '<li>A manager&rsquo;s signature for each day.</li>'
            '<li>Extra checks done on the schedule you set, with the date.</li></ul></div>'
            '</div>')
    lead = "Less often than every day, but still regular. Set how often from how busy you are."
    return P.page(P.head("Extra checks log", lead), P.fields(("Year", ""), ("Business", "")),
                  P.grow(table, extend=True), text, P.foot(NAME))


def build_pdf():
    out = W.ROOT / PDF
    import build_cleaning_extra as X  # the closing checklist on a sheet of its own
    P.render([weekly(False), weekly(True), extra(), X.closing()], "A4", "210mm", "297mm", out,
             "Opening and closing checks template (UK) | Blueroll", extra_css=SHEET_CSS + X.CSS)
    P.previews(out, STEM)


CFG = {
    "file": "opening-closing-checks-template.html", "url": URL, "lang": "en-GB", "hreflang": False,
    "slug": "opening-closing", "source": "haccp-template:opening-closing", "subject": "New opening and closing checks download (UK)",
    "pdf": PDF, "img": STEM,
    "title": "Opening and Closing Checks Template: Free PDF | Blueroll",
    "desc": "Free opening and closing checks template for UK kitchens, with the Safer Food Better Business checks written in, a filled-in example and an extra checks log.",
    "doc_name": "Opening and closing checks template (UK)",
    "crumb": "Opening and closing checks template",
    "h1": "Opening and closing checks template",
    "lede": "A printable A4 week of opening and closing checks for UK kitchens, with the Safer Food, Better Business checks already on it, a filled-in example and an extra checks log.",
    "button": "Get the free template",
    "note": "The PDF downloads straight away. We also email you our full 22-page HACCP pack, then two short follow-ups. Unsubscribe anytime.",
    "offer": True,
    "chip": ("Opening checks &middot; PK", "07:42"),
    "bridge": "These same checks tick themselves off in Blueroll",
    "alts": ["Blank opening and closing checks sheet: ten opening checks, nine closing checks and a sign-off, with a column for each day",
             "Filled-in opening and closing checks sheet, with ticks, one failed fridge check and the note of what was done",
             "Blank extra checks log: deep clean, maintenance, dishwasher, probe thermometer and pest control"],
    "sections": [
        {"type": "split", "sheet": 2, "h2": "How to use the sheet", "blocks": [
            ("ol", ["Pin the week&rsquo;s sheet up by the kitchen door.",
                    "The first person in ticks the opening checks before any food prep starts.",
                    "The last person out ticks the closing checks.",
                    "If a check fails, write down what you did about it, then and there.",
                    "The manager signs each day, and the sheet goes in your file at the end of the week."]),
            ("p", 'The checks are the ones in <a href="sfbb-guide.html">Safer Food, Better Business</a>, so the sheet fits the <a href="sfbb-diary-template.html">SFBB diary</a>. The <a href="kitchen-cleaning-schedule-template.html">cleaning schedule</a>, the <a href="fridge-temperature-log.html">fridge temperature log</a> and the <a href="free-haccp-template.html">22-page HACCP pack</a> are free too.')]},
        {"type": "scale", "h2": "The checks on the sheet", "intro": [
            ("p", "These come from the Food Standards Agency&rsquo;s own pack. Add your own checks in the spare rows.")],
         "stops": [("Opening, before food prep", [
                        "Fridges, chilled displays and freezers working", "Other equipment working, e.g. the oven",
                        "Staff fit for work, in clean work clothes", "Prep areas clean and disinfected",
                        "No sign of pests", "Soap, paper towels and sanitiser stocked", "Hot water at every sink",
                        "Probe thermometer working, probe wipes there", "Allergen information right", "Cleaning schedule followed"]),
                   ("Closing, before you leave", [
                        "Food covered, labelled and chilled", "Use-by food thrown away", "Cleaning equipment cleaned or binned",
                        "Waste out, new bin bags", "Prep areas clean and disinfected", "Washing up finished",
                        "Floors swept and clean", "&lsquo;Prove it&rsquo; checks recorded", "Cleaning schedule followed"]),
                   ("Extra checks, weekly or monthly", [
                        "Deep clean behind equipment, vents and walls", "Drains, condensers and repairs",
                        "Dishwasher jets, filters and seals", "Probe check: 100&deg;C in boiling water, 0&deg;C in melting ice, within 1&deg;C",
                        "Pest-proofing and signs of pests"])]},
        {"type": "split", "sheet": 3, "h2": "What the law expects", "blocks": [
            ("p", "UK food law requires every food business to have a food safety management system based on HACCP. For small caterers in England and Wales, the Food Standards Agency&rsquo;s Safer Food, Better Business pack is that system, and its opening and closing checks are the part done every single day."),
            ("h3", "One minute a day"),
            ("p", "The SFBB diary asks the manager to sign every day that the opening and closing checks were done and the safe methods followed. The FSA puts it at about a minute a day. If the manager is out, they can hand the diary to a trained member of staff."),
            ("p", "In Scotland most kitchens use CookSafe, and in Northern Ireland Safe Catering. The sheet works alongside either as your daily record.")]},
        {"type": "cards", "h2": "What an inspector scores", "intro": [
            ("p", "A food hygiene rating comes from three scores. Daily checks, signed at the time, count towards two of them.")],
         "cards": [(None, "Food handling", "How food is prepared, cooked, cooled and stored. Fridges and the probe checked each morning sit here.", True),
                   (None, "Condition of the premises", "Cleanliness, pests, handwashing and hot water. The opening and closing rounds cover all four.", True),
                   (None, "Confidence in management", "Your food safety system and its records. A signed sheet for every day scores here.", True)],
         "after": [("p", 'A week ticked in one pen on Friday, a failed fridge with no note of what was done, and no manager&rsquo;s signature all lose marks. <a href="food-hygiene-ratings-explained.html">Food hygiene ratings explained</a> shows how the scores add up, and <a href="how-to-get-a-5-food-hygiene-rating.html">how to get a 5</a> what to fix first.')]},
        {"type": "split", "shot": "checklists", "h2": "How Blueroll does it", "blocks": [
            ("p", 'Blueroll puts the opening and closing checks on your team&rsquo;s phones. Each check is ticked with a name and a time, a failed one asks what was done about it, the manager signs off the day, and the record files itself for your next inspection. See <a href="haccp-checklists.html">how the checklists work</a>.'),
            ("p", 'It costs &pound;24.99 per site per month after a 14-day free trial, with no card needed, and we set it up for you, free. <a href="https://app.blueroll.app/">Start the free trial</a>.')]},
    ],
    "faq": [
        ("What are opening and closing checks?",
         "A short list of things to check every time a kitchen opens and closes: fridges and equipment working, staff fit for work, prep areas clean, no pests, handwashing supplies and hot water at the start; food covered and chilled, use-by food thrown away, rubbish out and the kitchen clean at the end. They are a safe method in the Food Standards Agency's Safer Food, Better Business pack."),
        ("Do I have to do opening and closing checks?",
         'The law asks for a food safety management system based on HACCP, and for most small caterers in England and Wales that is <a href="sfbb-guide.html">Safer Food, Better Business</a>. Its opening and closing checks are the daily part of it, and an inspector will ask to see them.'),
        ("Who should sign the opening and closing checks?",
         "The person who does the checks ticks them at the time. The manager then signs the day to say the checks were done and the safe methods followed. If the manager is not in, they can pass this to a member of staff they have trained."),
        ("Can I add my own checks?",
         "Yes. The Food Standards Agency says you can add your own checks to the list, and the sheet has a spare row in each half for that, such as the coffee machine, the ice machine or a delivery check."),
        ("Is this template really free?",
         "Yes. No charge, no account and no watermark. Enter your email, the PDF downloads, and you can print it for as long as paper works for you."),
    ],
    "end_h2": "Get the free opening and closing checks",
    "sources": [
        ("Safer food, better business for caterers", "https://www.gov.uk/government/publications/safer-food-better-business-for-caterers", "Food Standards Agency, GOV.UK"),
        ("SFBB safe method: opening and closing checks, and extra checks", "https://assets.publishing.service.gov.uk/media/69c53ae523fcbcd838a6f774/sfbb-management-01-opening-closing-checks__1__1.pdf", "Food Standards Agency (PDF)"),
        ("SFBB diary: introduction", "https://assets.publishing.service.gov.uk/media/69c53d69b66ff902f454429b/sfbb-diary-02-introduction_4.pdf", "Food Standards Agency (PDF)"),
        ("Regulation (EC) No 852/2004 on the hygiene of foodstuffs, Article 5 (HACCP)", "https://www.legislation.gov.uk/eur/2004/852/article/5", "legislation.gov.uk"),
        ("Food hygiene rating scheme: guidance for businesses", "https://www.gov.uk/government/publications/food-hygiene-rating-scheme-fhrs-guidance-for-businesses/food-hygiene-rating-scheme-fhrs-guidance-for-businesses", "Food Standards Agency, GOV.UK"),
    ],
    "exit_h2": "Take the checks with you",
    "exit_p": "Three printable sheets: the week of opening and closing checks, a filled-in example and the extra checks log, straight to your Downloads.",
}


def main():
    if "--page-only" not in sys.argv:
        build_pdf()
    W.build([CFG])


if __name__ == "__main__":
    main()
