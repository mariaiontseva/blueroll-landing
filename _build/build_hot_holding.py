#!/usr/bin/env python3
"""Hot holding temperature record sheet (UK): the PDF, its previews and the landing page.

    blueroll-hot-holding-temperature-record.pdf     A4: hot holding sheet, filled example, cooking and reheating log
    uploads/hot-holding-uk-page-N.png                previews
    hot-holding-temperature-record-sheet.html        source haccp-template:hot-holding:<placement> (gets the drip)

The rules are the Food Standards Agency's, from the Safer Food, Better Business safe methods "Hot holding",
"Cooking safely" and "Reheating", and Schedule 4 (paragraphs 6 and 7) of the Food Safety and Hygiene (England)
Regulations 2013. The look of the sheets and of the page comes from build_cleaning_pdfs.py and
build_cleaning_pages.py. Run from the repo root:

    python3 _build/build_hot_holding.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cleaning_pdfs as P  # noqa: E402
import build_cleaning_pages as W  # noqa: E402

E = P.E
NAME = "hot holding temperature record sheet"
PDF = "blueroll-hot-holding-temperature-record.pdf"
STEM = "hot-holding-uk-page"
URL = "https://blueroll.app/hot-holding-temperature-record-sheet.html"

# Filled example: St James's Cafe, one Monday. (food, equipment, time in, checks [(time, temp)], action, initials)
HOT = [
    ("Tomato soup", "Soup kettle", "11:20", [("11:20", "78"), ("13:15", "71"), ("15:10", "68")], "", "PK"),
    ("Beef chilli", "Bain-marie 1", "11:30", [("11:30", "76"), ("13:20", "58"), ("13:45", "74")],
     "13:20 at 58&deg;C: reheated in the oven to 76&deg;C, back in. Reheated once.", "PK"),
    ("Mac and cheese", "Bain-marie 1", "11:45", [("11:45", "81"), ("13:20", "69"), ("15:15", "65")], "", "TA"),
    ("Roast potatoes", "Bain-marie 2", "12:00", [("12:00", "74"), ("13:50", "66"), ("", "")], "Sold out 14:30.", "TA"),
    ("Gravy", "Bain-marie 2", "12:00", [("12:00", "84"), ("13:50", "72"), ("15:40", "67")], "", "SR"),
    ("Veg curry", "Bain-marie 1", "12:15", [("12:15", "79"), ("14:10", "70"), ("16:05", "64")],
     "Left at 16:30, chilled to 6&deg;C in the blast chiller by 18:00.", "SR"),
]

COOK_COMBOS = [("80&deg;C", "6 seconds"), ("75&deg;C", "30 seconds"), ("70&deg;C", "2 minutes"),
               ("65&deg;C", "10 minutes"), ("60&deg;C", "45 minutes")]

SHEET_CSS = """
td.say { font-family: 'Caveat', cursive; font-size: 12pt; line-height: 1.05; color: #1d3a8a; white-space: normal;
         padding-top: 1mm; padding-bottom: 1mm; }
td.t { font-family: 'Caveat', cursive; font-size: 13pt; color: #1d3a8a; text-align: center; padding: 0 .5mm; white-space: nowrap; }
td.low { color: #b42318; }
th.sub2 { font-size: 7.6pt; font-weight: 600; color: #454b53; text-align: center; padding-top: 1mm; padding-bottom: 1mm; }
.rule { display: flex; gap: 6mm; margin-top: 3mm; flex: none; }
.rule > div { flex: 1; border: 1px solid #d9dedb; border-radius: 2mm; padding: 2.5mm 3mm; font-size: 8.3pt; line-height: 1.4; color: #2e333a; }
.rule b { display: block; font-size: 8.8pt; color: #16181d; margin-bottom: .8mm; }
.combo { width: 100%; border-collapse: collapse; margin-top: 1mm; }
.combo td { height: auto; padding: .6mm 0; border: none; font-size: 8.3pt; }
"""


def hot_sheet(example):
    cols = '<colgroup>' + ''.join(f'<col style="width:{w}%">' for w in (14, 12.5, 6.5, 5.5, 5, 5.5, 5, 5.5, 5, 29.5, 6)) + '</colgroup>'
    th = ('<tr><th rowspan="2">Food</th><th rowspan="2" class="v">Equipment</th>'
          '<th rowspan="2" class="c v">Time in</th>'
          '<th colspan="6" class="c v" style="padding-bottom:1mm">Probe checks: time and &deg;C</th>'
          '<th rowspan="2" class="v">Below 63&deg;C or taken out: what you did</th><th rowspan="2" class="c v">Initials</th></tr>'
          '<tr>' + "".join(f'<th class="sub2 v">{x}</th>' for x in ("Time", "&deg;C") * 3) + '</tr>')
    rows = []
    data = HOT if example else []
    for i in range(13):
        if i < len(data):
            food, eq, tin, checks, action, ini = data[i]
            cells = "".join(f'<td class="t v">{t}</td><td class="t v{" low" if c and int(c) < 63 else ""}">{c}</td>'
                            for t, c in checks)
            rows.append(f'<tr class="w"><td class="say">{food}</td><td class="say v">{eq}</td><td class="t v">{tin}</td>'
                        f'{cells}<td class="say v">{action}</td><td class="t v">{ini}</td></tr>')
        else:
            rows.append('<tr class="w"><td></td><td class="v"></td><td class="v"></td>' + '<td class="v"></td>' * 6
                        + '<td class="v"></td><td class="v"></td></tr>')
    table = f'<table>{cols}<thead>{th}</thead><tbody>{"".join(rows)}</tbody></table>'
    rule = ('<div class="rule"><div><b>Keep hot food at 63&deg;C or above</b>Preheat the equipment first. Only cooked, '
            'steaming-hot food goes in: hot holding equipment does not cook or reheat.</div>'
            '<div><b>Below 63&deg;C</b>Reheat until steaming hot and put it back, once only, or chill it to 8&deg;C or below. '
            'If you can do neither, throw it away.</div></div>')
    if example:
        lead = "Filled example from St James's Cafe. A reading below 63&deg;C is in red, with what was done next to it."
        top = P.fields(("Date", "Mon 16 Nov 2026"), ("Business", "St James's Cafe"))
        sign = P.fields(("Checked by (manager)", "S Reid"), ("Date", "Mon 16 Nov 2026"))
    else:
        lead = "Probe each dish when it goes in and at every check. Write the time and the temperature."
        top = P.fields(("Date", ""), ("Business", ""))
        sign = P.fields(("Checked by (manager)", ""), ("Date", ""))
    return P.page(P.head("Hot holding temperature record", lead), top, P.grow(table), rule, sign, P.foot(NAME))


def cook_sheet():
    th = ('<tr><th style="width:12%">Date</th><th class="v" style="width:24%">Food</th>'
          '<th class="c v" style="width:13%">Cooked or reheated</th><th class="c v" style="width:11%">Time</th>'
          '<th class="c v" style="width:11%">Core &deg;C</th><th class="v">Notes</th><th class="c v" style="width:8%">Initials</th></tr>')
    rows = '<tr class="w">' + '<td></td>' + '<td class="v"></td>' * 6 + '</tr>'
    table = f'<table><thead>{th}</thead><tbody>{rows}</tbody></table>'
    combos = "".join(f'<tr><td><b style="display:inline;margin:0">{t}</b></td><td>for at least {d}</td></tr>' for t, d in COOK_COMBOS)
    rule = ('<div class="rule"><div><b>Cooked through: probe the thickest part</b>Safe time and temperature combinations from the FSA:'
            f'<table class="combo">{combos}</table></div>'
            '<div><b>Hot display, e.g. a buffet</b>Food can come out of hot holding for up to 2 hours, once. Not used by then: '
            'reheat until steaming hot and back into hot holding, or chill to 8&deg;C or below. Out longer than 2 hours: '
            'throw it away. Never top up old food with new.</div></div>')
    lead = "For dishes you cook or reheat before they are served or go into hot holding."
    return P.page(P.head("Cooking and reheating log", lead), P.fields(("Week starting", ""), ("Business", "")),
                  P.grow(table, extend=True), rule, P.foot(NAME))


def build_pdf():
    out = W.ROOT / PDF
    P.render([hot_sheet(False), hot_sheet(True), cook_sheet()], "A4", "210mm", "297mm", out,
             "Hot holding temperature record sheet (UK) | Blueroll", extra_css=SHEET_CSS)
    P.previews(out, STEM)


CFG = {
    "file": "hot-holding-temperature-record-sheet.html", "url": URL, "lang": "en-GB", "hreflang": False,
    "slug": "hot-holding", "source": "haccp-template:hot-holding", "subject": "New hot holding record download (UK)",
    "pdf": PDF, "img": STEM, "hero_sheet": 2,
    "title": "Hot Holding Temperature Record Sheet: Free PDF | Blueroll",
    "desc": "Free hot holding temperature record sheet for UK kitchens: probe checks at 63°C or above, a filled-in example and a cooking and reheating log. Printable A4.",
    "doc_name": "Hot holding temperature record sheet (UK)",
    "crumb": "Hot holding temperature record sheet",
    "h1": "Hot holding temperature record sheet",
    "lede": "A printable A4 sheet for bain-maries, soup kettles and hot cupboards: probe checks at 63&deg;C or above, what to do when food drops below, a filled-in example and a cooking and reheating log.",
    "button": "Get the free record sheet",
    "note": "The PDF downloads straight away. We also email you our full 16-page HACCP pack, then two short follow-ups. Unsubscribe anytime.",
    "offer": True,
    "chip": ("Beef chilli &middot; 74&deg;C", "13:45"),
    "bridge": "These same readings save themselves in Blueroll",
    "alts": ["Blank hot holding temperature record: food, equipment, time in, three probe checks with time and temperature, and what you did",
             "Filled-in hot holding record from a cafe, with a chilli at 58&deg;C reheated and put back once",
             "Blank cooking and reheating log with the FSA's safe time and temperature combinations and the two-hour display rule"],
    "sections": [
        {"type": "split", "sheet": 1, "h2": "How to use the record sheet", "blocks": [
            ("ol", ["Preheat the bain-marie, soup kettle or hot cupboard before any food goes in.",
                    "Only put in food that is cooked thoroughly and steaming hot. Hot holding equipment does not cook or reheat.",
                    "Probe each dish with a clean, disinfected probe when it goes in and at each check, and write the time and the temperature.",
                    "Below 63&deg;C: reheat until steaming hot and put it back, once only, or chill it. Write down what you did.",
                    "At the end of the day, a manager checks the sheet and signs it."]),
            ("p", 'It is the &lsquo;prove it&rsquo; record for the Hot holding safe method in <a href="sfbb-guide.html">Safer Food, Better Business</a>. The <a href="cooling-log-template.html">cooling log</a>, the <a href="fridge-temperature-log.html">fridge temperature log</a>, the <a href="opening-closing-checks-template.html">opening and closing checks</a> and the <a href="sfbb-diary-template.html">SFBB diary</a> are free too.')]},
        {"type": "scale", "h2": "The temperatures on the sheet", "intro": [
            ("p", "All from the Food Standards Agency&rsquo;s Safer Food, Better Business pack.")],
         "stops": [("Hot holding", ["63&deg;C or above, all the time", "Preheat the equipment first",
                                    "Below 63&deg;C: reheat once, or chill to 8&deg;C or below", "Neither possible: throw it away"]),
                   ("Hot display, e.g. a buffet", ["Out of hot holding for up to 2 hours, once only",
                                                    "Not used by then: reheat until steaming hot, or chill",
                                                    "Out longer than 2 hours: throw it away", "Never top up old food with new"]),
                   ("Cooking, in the thickest part", [f"{t} for at least {d}" for t, d in COOK_COMBOS])]},
        {"type": "split", "sheet": 3, "h2": "What the law expects", "blocks": [
            ("p", "In England, Schedule 4 of the Food Safety and Hygiene Regulations 2013 makes it an offence to keep cooked or reheated food that is for service or on display below 63&deg;C, where it needs to stay hot to be safe."),
            ("p", "One defence is that the food was below 63&deg;C for less than two hours and had not been kept like that before. That is where the FSA&rsquo;s two-hour, once-only display rule comes from."),
            ("h3", "Prove it"),
            ("p", "The Hot holding safe method asks you to prove your method works with a disinfected probe, and to write in the diary what went wrong and what you did. This sheet is that record.")]},
        {"type": "cards", "cols": "tp-c4", "h2": "What an inspector checks", "intro": [
            ("p", "Hot holding counts towards the food handling score of your food hygiene rating.")],
         "cards": [(None, "Probe readings", "A time and a temperature for each dish, not a tick.", True),
                   (None, "What you did", "Every reading below 63&deg;C with the action next to it.", True),
                   (None, "Equipment used right", "Preheated first, and never used to cook or reheat.", True),
                   (None, "Display times kept", "Food out of hot holding for no more than 2 hours, once.", True)],
         "after": [("p", '<a href="food-hygiene-ratings-explained.html">Food hygiene ratings explained</a> shows how the scores add up, and <a href="how-to-get-a-5-food-hygiene-rating.html">how to get a 5</a> what to fix first.')]},
        {"type": "split", "shot": "checklists", "h2": "How Blueroll does it", "blocks": [
            ("p", 'Blueroll puts hot holding checks on your team&rsquo;s phones. Each reading is saved with a name and a time, one below 63&deg;C asks what was done about it, and the manager signs off the day. See <a href="haccp-checklists.html">how the checklists work</a>.'),
            ("p", 'It costs &pound;24.99 per site per month after a 14-day free trial, with no card needed, and we set it up for you, free. <a href="https://app.blueroll.app/">Start the free trial</a>.')]},
    ],
    "faq": [
        ("What temperature should hot food be held at in the UK?",
         "63&deg;C or above. In England this is set by Schedule 4 of the Food Safety and Hygiene Regulations 2013, and the Food Standards Agency's Safer Food, Better Business pack uses the same figure."),
        ("Can hot food be kept below 63°C?",
         "Once, for up to two hours, while it is served or on display. After that it has to be reheated until steaming hot and put back into hot holding, or chilled to 8&deg;C or below. If it has been out for more than two hours, throw it away."),
        ("How often should I check hot holding temperatures?",
         "The FSA does not set a fixed number. It asks you to prove with a probe that your method keeps food at 63&deg;C or above. A reading when each dish goes in and at set times through service gives you that record."),
        ("Can I reheat food in a bain-marie?",
         "No. The FSA says hot holding equipment is for hot holding only. Reheat food in an oven, on the hob or in a microwave until it is steaming hot, then put it into hot holding."),
        ("Is this template really free?",
         "Yes. No charge, no account and no watermark. Enter your email, the PDF downloads, and you can print a sheet for every day."),
    ],
    "end_h2": "Get the free hot holding record",
    "sources": [
        ("SFBB safe method: hot holding", "https://assets.publishing.service.gov.uk/media/69c53a16b66ff902f454428e/sfbb-caterer-cooking-06-hot-holding_0.pdf", "Food Standards Agency (PDF)"),
        ("SFBB safe method: cooking safely", "https://assets.publishing.service.gov.uk/media/69c53918471d520038d0f6d8/sfbb-caterer-cooking-01-cooking-safely_0.pdf", "Food Standards Agency (PDF)"),
        ("SFBB safe method: reheating", "https://assets.publishing.service.gov.uk/media/69c5399f23fcbcd838a6f76b/sfbb-caterer-cooking-03-reheating_2.pdf", "Food Standards Agency (PDF)"),
        ("The Food Safety and Hygiene (England) Regulations 2013, Schedule 4", "https://www.legislation.gov.uk/uksi/2013/2996/schedule/4", "legislation.gov.uk"),
        ("Safer food, better business for caterers", "https://www.gov.uk/government/publications/safer-food-better-business-for-caterers", "Food Standards Agency, GOV.UK"),
    ],
    "exit_h2": "Take the record sheet with you",
    "exit_p": "Three printable sheets: the hot holding record, a filled-in example and a cooking and reheating log, straight to your Downloads.",
}


def main():
    if "--page-only" not in sys.argv:
        build_pdf()
    W.build([CFG])


if __name__ == "__main__":
    main()
