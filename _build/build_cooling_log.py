#!/usr/bin/env python3
"""Cooling log template (UK): the PDF, its previews and the landing page.

    blueroll-cooling-log-template.pdf     A4: cooling log, filled example, chilling methods and a method trial sheet
    uploads/cooling-uk-page-N.png          previews
    cooling-log-template.html              source haccp-template:cooling:<placement> (gets the drip)

The rules are the Food Standards Agency's, from the Safer Food, Better Business safe methods "Chilling down hot food"
and "Prove it" (the SFBB pack sets no fixed cooling time: as quickly as possible, proven with a probe), GOV.UK
"Chilling and freezing" (8°C or below, fridges at 5°C) and Regulation (EC) No 852/2004, Annex II, Chapter IX (6).
The look of the sheets and of the page comes from build_cleaning_pdfs.py and build_cleaning_pages.py. Run from the
repo root:

    python3 _build/build_cooling_log.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cleaning_pdfs as P  # noqa: E402
import build_cleaning_pages as W  # noqa: E402

NAME = "cooling log template"
PDF = "blueroll-cooling-log-template.pdf"
STEM = "cooling-uk-page"
URL = "https://blueroll.app/cooling-log-template.html"

# Filled example: St James's Cafe. (food, method, start time, start °C, check time, check °C, into fridge time, °C, initials, note)
FILLED = [
    ("Beef chilli, 6 portions", "Shallow trays, cold room", "14:10", "88", "14:55", "31", "15:35", "7", "PK", ""),
    ("Rice, 2 kg", "Spread on a tray, blast chiller", "11:40", "92", "12:05", "18", "12:25", "4", "TA", ""),
    ("Tomato soup, 10 litres", "Split into 4 tubs, ice bath, stirred", "15:20", "85", "16:05", "38", "16:50", "8", "SR", ""),
    ("Roast chicken thighs", "Blast chiller", "13:30", "79", "13:55", "26", "14:20", "5", "PK", ""),
    ("Veg curry, 8 portions", "Left in the pot on the side", "16:30", "80", "18:00", "41", "", "",
     "SR", "Too slow: thrown away. Shallow trays from now on."),
]

METHODS = ["Divide food into smaller portions", "Cut joints of meat in half",
           "Cover pans and move them somewhere cold, or stand them in cold water or ice",
           "Stir food while it chills", "Spread food out on a tray, e.g. rice",
           "Use the oven's cool setting, once the oven is cool", "Use a blast chiller"]

SHEET_CSS = """
td.say { font-family: 'Caveat', cursive; font-size: 12pt; line-height: 1.05; color: #1d3a8a; white-space: normal;
         padding-top: 1mm; padding-bottom: 1mm; }
td.t { font-family: 'Caveat', cursive; font-size: 13pt; color: #1d3a8a; text-align: center; padding: 0 .5mm; white-space: nowrap; }
th.sub2 { font-size: 7.6pt; font-weight: 600; color: #454b53; text-align: center; padding-top: 1mm; padding-bottom: 1mm; }
.rule { display: flex; gap: 6mm; margin-top: 3mm; flex: none; }
.rule > div { flex: 1; border: 1px solid #d9dedb; border-radius: 2mm; padding: 2.5mm 3mm; font-size: 8.3pt; line-height: 1.4; color: #2e333a; }
.rule b { display: block; font-size: 8.8pt; color: #16181d; margin-bottom: .8mm; }
.rule ul { margin: 0; padding-left: 4mm; }
.rule li { margin: 0 0 .5mm; }
.box { display: inline-block; width: 3.4mm; height: 3.4mm; border: 1px solid #6b727b; border-radius: .7mm; vertical-align: middle; }
"""

COLS = (17, 19, 6, 5, 6, 5, 6, 5, 25, 6)


def log_sheet(example):
    cols = '<colgroup>' + ''.join(f'<col style="width:{w}%">' for w in COLS) + '</colgroup>'
    th = ('<tr><th rowspan="2">Food and amount</th><th rowspan="2" class="v">How it was chilled</th>'
          '<th colspan="2" class="c v">Out of the cooker</th><th colspan="2" class="c v">Check</th>'
          '<th colspan="2" class="c v">Into the fridge</th>'
          '<th rowspan="2" class="v">Too slow or not cold: what you did</th><th rowspan="2" class="c v">Initials</th></tr>'
          '<tr>' + "".join(f'<th class="sub2 v">{x}</th>' for x in ("Time", "&deg;C") * 3) + '</tr>')
    rows = []
    for i in range(13):
        if example and i < len(FILLED):
            food, how, t1, c1, t2, c2, t3, c3, ini, note = FILLED[i]
            rows.append(f'<tr class="w"><td class="say">{food}</td><td class="say v">{how}</td>'
                        + "".join(f'<td class="t v">{x}</td>' for x in (t1, c1, t2, c2, t3, c3))
                        + f'<td class="say v">{note}</td><td class="t v">{ini}</td></tr>')
        else:
            rows.append('<tr class="w"><td></td>' + '<td class="v"></td>' * 9 + '</tr>')
    table = f'<table>{cols}<thead>{th}</thead><tbody>{"".join(rows)}</tbody></table>'
    rule = ('<div class="rule"><div><b>Chill it as quickly as possible</b>Then into the fridge, which keeps it at 8&deg;C '
            'or below (set it to 5&deg;C). Probe the centre or the thickest part with a clean probe each time.</div>'
            '<div><b>Not chilled safely?</b>Re-cook it if that is right for the food, or throw it away. Some foods, such as rice, '
            'need extra care. Write in the diary what you did.</div></div>')
    if example:
        lead = "Filled example from St James's Cafe. The curry left in the pot was too slow: thrown away, method changed."
        top = P.fields(("Week starting", "Mon 16 Nov 2026"), ("Business", "St James's Cafe"))
        sign = P.fields(("Checked by (manager)", "S Reid"), ("Date", "Fri 20 Nov 2026"))
    else:
        lead = "Probe the food when it comes off the heat, at a check, and when it goes into the fridge."
        top = P.fields(("Week starting", ""), ("Business", ""))
        sign = P.fields(("Checked by (manager)", ""), ("Date", ""))
    return P.page(P.head("Cooling log", lead), top, P.grow(table), rule, sign, P.foot(NAME))


def methods_sheet():
    rows = "".join(f'<tr class="w"><td class="item">{m}</td><td class="cell v"><span class="box"></span></td></tr>' for m in METHODS)
    rows += '<tr class="w"><td class="item" style="color:#8a9099;font-style:italic;font-weight:400">Your own method</td><td class="cell v"></td></tr>'
    methods = ('<div class="fixed" style="margin-top:5mm"><table><thead><tr><th>Ways to chill down hot food (FSA)</th>'
               f'<th class="c v" style="width:16%">We do this</th></tr></thead><tbody>{rows}</tbody></table></div>')
    th = ('<tr><th style="width:22%">Food and amount</th><th class="v" style="width:26%">Method tried</th>'
          + "".join(f'<th class="c v">{x}</th>' for x in ("Start &deg;C", "+30 min", "+60 min", "+90 min"))
          + '<th class="c v" style="width:12%">Fastest?</th></tr>')
    trial = f'<table><thead>{th}</thead><tbody>' + ('<tr class="w"><td></td>' + '<td class="v"></td>' * 6 + '</tr>') + '</tbody></table>'
    lead = "Tick how you chill. To compare two ways, try them once with the same food and probe at the same times."
    return P.page(P.head("Chilling methods", lead), P.fields(("Business", ""), ("Date", "")), methods,
                  P.write("Method trial", 0), P.grow(trial, extend=True), P.foot(NAME))


def build_pdf():
    out = W.ROOT / PDF
    P.render([log_sheet(False), log_sheet(True), methods_sheet()], "A4", "210mm", "297mm", out,
             "Cooling log template (UK) | Blueroll", extra_css=SHEET_CSS)
    P.previews(out, STEM)


CFG = {
    "file": "cooling-log-template.html", "url": URL, "lang": "en-GB", "hreflang": False,
    "slug": "cooling", "source": "haccp-template:cooling", "subject": "New cooling log download (UK)",
    "pdf": PDF, "img": STEM, "hero_sheet": 2,
    "title": "Cooling Log Template UK: Free Printable PDF | Blueroll",
    "desc": "Free cooling log template for UK kitchens: probe cooked food as it chills and goes into the fridge, a filled-in example and the FSA's ways to chill down food.",
    "doc_name": "Cooling log template (UK)",
    "crumb": "Cooling log template",
    "h1": "Cooling log template",
    "lede": "A printable A4 log for chilling down cooked food: the temperature off the heat, at a check and into the fridge, what to do when it is too slow, a filled-in example and the FSA&rsquo;s chilling methods.",
    "button": "Get the free cooling log",
    "note": "The PDF downloads straight away. We also email you our full 16-page HACCP pack, then two short follow-ups. Unsubscribe anytime.",
    "offer": True,
    "chip": ("Rice &middot; into fridge 4&deg;C", "12:25"),
    "bridge": "These same readings save themselves in Blueroll",
    "alts": ["Blank cooling log: food and amount, how it was chilled, time and temperature off the heat, at a check and into the fridge",
             "Filled-in cooling log from a cafe, with a curry that chilled too slowly thrown away and the method changed",
             "Blank chilling methods sheet with the FSA's ways to chill down hot food and a method trial table"],
    "sections": [
        {"type": "split", "sheet": 1, "h2": "How to use the cooling log", "blocks": [
            ("ol", ["Write the food and how much, and how you are chilling it.",
                    "Probe the centre or the thickest part as it comes off the heat, and write the time and temperature.",
                    "Probe again at a check, and once more as it goes into the fridge.",
                    "If it chilled too slowly, re-cook it if that is right for the food or throw it away, and write what you did.",
                    "A manager checks the week&rsquo;s log and signs it."]),
            ("p", 'It is the &lsquo;prove it&rsquo; record for the Chilling down hot food safe method in <a href="sfbb-guide.html">Safer Food, Better Business</a>. The <a href="fridge-temperature-log.html">fridge temperature log</a>, the <a href="hot-holding-temperature-record-sheet.html">hot holding record</a> and the <a href="sfbb-diary-template.html">SFBB diary</a> are free too.')]},
        {"type": "scale", "h2": "Ways to chill down hot food", "intro": [
            ("p", "From the FSA&rsquo;s Chilling down hot food safe method. Use one or more.")],
         "stops": [("Make it smaller", ["Divide food into smaller portions", "Cut joints of meat in half",
                                        "Spread food out on a tray, e.g. rice", "Avoid cooking large amounts in advance"]),
                   ("Make it colder around it", ["Cover pans and move them somewhere cold",
                                                 "Stand pans in cold water, or use ice", "Stir while it chills"]),
                   ("Use the kit", ["A blast chiller, made for this", "The oven&rsquo;s cool setting, once the oven is cool",
                                    "Then into a fridge at 5&deg;C, keeping food at 8&deg;C or below"])]},
        {"type": "split", "sheet": 3, "h2": "What the law expects", "blocks": [
            ("p", "UK food hygiene law says food to be held or served chilled must be cooled as quickly as possible after cooking, to a temperature that is not a risk to health. Chilled food must be kept at 8&deg;C or below in England, Wales and Northern Ireland, and it is recommended in Scotland."),
            ("h3", "No fixed time in SFBB"),
            ("p", "The Safer Food, Better Business pack does not set a number of minutes. It asks you to chill food as quickly as possible and to prove your method with a probe: test the food when it is cooked, then at regular intervals. To compare two methods, try them once with the same food. The third sheet is for that trial.")]},
        {"type": "cards", "cols": "tp-c4", "h2": "What an inspector checks", "intro": [
            ("p", "Cooling counts towards the food handling score of your food hygiene rating.")],
         "cards": [(None, "A method you can name", "Trays, ice, a blast chiller: written down, not left to chance.", True),
                   (None, "Probe readings", "Times and temperatures from the heat to the fridge.", True),
                   (None, "What went wrong", "Food that chilled too slowly, and what you did with it.", True),
                   (None, "Extra care foods", "Rice and other foods that need extra care, chilled quickly.", True)],
         "after": [("p", '<a href="food-hygiene-ratings-explained.html">Food hygiene ratings explained</a> shows how the scores add up, and <a href="how-to-get-a-5-food-hygiene-rating.html">how to get a 5</a> what to fix first.')]},
        {"type": "split", "shot": "checklists", "h2": "How Blueroll does it", "blocks": [
            ("p", 'Blueroll puts cooling checks on your team&rsquo;s phones. Each reading is saved with a name and a time, a slow one asks what was done about it, and the manager signs off the day. See <a href="haccp-checklists.html">how the checklists work</a>.'),
            ("p", 'It costs &pound;24.99 per site per month after a 14-day free trial, with no card needed, and we set it up for you, free. <a href="https://app.blueroll.app/">Start the free trial</a>.')]},
    ],
    "faq": [
        ("How quickly should cooked food be cooled in the UK?",
         "As quickly as possible. That is what the law and the FSA's Safer Food, Better Business pack say; SFBB does not set a fixed number of minutes. It asks you to prove your method with a probe, so a cooling log with times and temperatures is the evidence."),
        ("What temperature should cooled food reach?",
         "Once chilled it goes into the fridge, and chilled food must be kept at 8&deg;C or below in England, Wales and Northern Ireland. GOV.UK advises setting fridges to 5&deg;C so food stays cold enough."),
        ("Can I put hot food straight in the fridge?",
         "Chill it down first, as quickly as possible, then put it in the fridge. Small portions, shallow trays, cold water or ice, or a blast chiller all speed it up."),
        ("What if food cooled too slowly?",
         "The FSA says re-cook it if that is appropriate, or throw it away, then review your chilling method and write in the diary what went wrong and what you did."),
        ("Is this template really free?",
         "Yes. No charge, no account and no watermark. Enter your email, the PDF downloads, and you can print a sheet for every week."),
    ],
    "end_h2": "Get the free cooling log",
    "sources": [
        ("Safer food, better business for caterers (pack, Chilling down hot food and Prove it)", "https://www.gov.uk/government/publications/safer-food-better-business-for-caterers", "Food Standards Agency, GOV.UK"),
        ("Food hygiene for your business: chilling and freezing", "https://www.gov.uk/food-hygiene-businesses/chilling-and-freezing", "Food Standards Agency, GOV.UK"),
        ("Regulation (EC) No 852/2004 on the hygiene of foodstuffs, Annex II", "https://www.legislation.gov.uk/eur/2004/852/annex/II", "legislation.gov.uk"),
        ("Food hygiene rating scheme: guidance for businesses", "https://www.gov.uk/government/publications/food-hygiene-rating-scheme-fhrs-guidance-for-businesses/food-hygiene-rating-scheme-fhrs-guidance-for-businesses", "Food Standards Agency, GOV.UK"),
    ],
    "exit_h2": "Take the cooling log with you",
    "exit_p": "Three printable sheets: the cooling log, a filled-in example and the chilling methods sheet, straight to your Downloads.",
}


def main():
    if "--page-only" not in sys.argv:
        build_pdf()
    W.build([CFG])


if __name__ == "__main__":
    main()
