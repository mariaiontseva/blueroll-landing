#!/usr/bin/env python3
"""SFBB diary template (UK): the PDF, its previews and the landing page.

    blueroll-sfbb-diary-2027.pdf          the year the page offers: build_sfbb_diary_2027.py, dated, 67 pages
    uploads/sfbb-diary-2027/*              the year laid out, for the first screen
    uploads/sfbb-diary-2027-*.webp         a filled-in week and a review, for the sections
    blueroll-sfbb-diary-template.pdf      A4, undated: a week of the diary, a filled-in week, the 4-weekly review
    uploads/sfbb-diary-uk-page-N.png       previews
    sfbb-diary-template.html               source haccp-template:sfbb-diary:<placement> (gets the drip)

What goes in the diary and the 4-weekly review questions are the Food Standards Agency's own, from the
"Diary introduction" and "Diary and 4-weekly review" pages of Safer Food, Better Business for caterers. The look of
the sheets and of the page comes from build_cleaning_pdfs.py and build_cleaning_pages.py. Run from the repo root:

    python3 _build/build_sfbb_diary.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cleaning_pdfs as P  # noqa: E402
import build_cleaning_pages as W  # noqa: E402

E = P.E
NAME = "SFBB diary template"
PDF = "blueroll-sfbb-diary-template.pdf"
YEAR_PDF = "blueroll-sfbb-diary-2027.pdf"
STEM = "sfbb-diary-uk-page"
URL = "https://blueroll.app/sfbb-diary-template.html"

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
TICK = "&#10003;"

# The filled-in week: St James's Cafe, w/c 16 Nov 2026. (opening, closing, problems and what we did, name, signed)
FILLED = [
    (TICK, TICK, "No problems.", "Sam R", "S Reid"),
    (TICK, TICK, "Fridge 2 at 9&deg;C at opening. Food moved to fridge 1 and checked, engineer called, back at 4&deg;C by 11:30.", "Priya K", "S Reid"),
    (TICK, TICK, "New bread supplier, added to the suppliers&rsquo; list.", "Sam R", "S Reid"),
    (TICK, TICK, "Probe checked in iced water: 0.4&deg;C.", "Tom A", "S Reid"),
    (TICK, TICK, "Chicken delivered at 9&deg;C, rejected and sent back with the driver.", "Sam R", "S Reid"),
    (TICK, TICK, "New starter Amy trained on handwashing, cleaning and allergens.", "Priya K", "S Reid"),
    ("", "", "Closed.", "", ""),
]

QUESTIONS = [
    "Have you reviewed your safe methods?",
    "Has allergen information been updated for any menu or ingredient changes?",
    "Have you changed any equipment or processes that change your safe methods?",
    "Have any new suppliers been recorded with contact details?",
    "Does the cleaning schedule need updating?",
    "Have new staff been trained in all safe methods?",
    "Do any existing staff need refresher training on safe methods?",
    "Are any extra opening or closing checks needed?",
    "Have any food complaints been investigated and safe methods reviewed?",
    "Have probes been calibrated in the last 4 weeks and the results recorded?",
    "Have extra checks been done and recorded weekly?",
    "Are &lsquo;prove it&rsquo; checks done regularly and recorded?",
]

SHEET_CSS = """
td.day { font-weight: 700; font-size: 8.6pt; }
td.say { font-family: 'Caveat', cursive; font-size: 12.5pt; line-height: 1.05; color: #1d3a8a; white-space: normal; padding-top: 1mm; padding-bottom: 1mm; }
.box { display: inline-block; width: 3.4mm; height: 3.4mm; border: 1px solid #6b727b; border-radius: .7mm; vertical-align: middle; }
td.q { font-size: 8.4pt; }
tr.qrow td { height: 6.4mm; }
.statement { font-size: 8.5pt; color: #454b53; margin: 2.5mm 0 0; flex: none; }
.statement b { color: #16181d; }
"""


def week(example):
    th = ('<tr><th style="width:13%">Day</th><th class="c v" style="width:9%">Opening checks</th>'
          '<th class="c v" style="width:9%">Closing checks</th><th class="v">Any problems or changes: what did you do?</th>'
          '<th class="v" style="width:13%">Name</th><th class="v" style="width:13%">Signed (manager)</th></tr>')
    rows = []
    for i, day in enumerate(DAYS):
        o, c, say, name, signed = FILLED[i] if example else ("", "", "", "", "")
        rows.append(f'<tr class="w"><td class="day">{day}</td><td class="cell v">{o}</td><td class="cell v">{c}</td>'
                    f'<td class="say v">{say}</td><td class="hand v">{name}</td><td class="hand v">{signed}</td></tr>')
    table = f'<table><thead>{th}</thead><tbody>{"".join(rows)}</tbody></table>'
    statement = ('<p class="statement"><b>By signing each day the manager confirms:</b> our safe methods were followed '
                 'and effectively supervised today.</p>')
    if example:
        lead = "Filled example from St James's Cafe: one minute a day, more only when something happens."
        top = P.fields(("Week commencing", "Mon 16 Nov 2026"), ("Business", "St James's Cafe"))
        extra = P.write("Extra checks this week", 2,
                        "Deep clean behind the fryer and hood filters, Fri - Priya K. Pest check inside and out, "
                        "no signs, Sat - Sam R. Dishwasher filters and seals cleaned, Sat - Tom A.")
    else:
        lead = "Tick the opening and closing checks each day. Write anything that went wrong and what you did."
        top = P.fields(("Week commencing", ""), ("Business", ""))
        extra = P.write("Extra checks this week", 2)
    return P.page(P.head("SFBB diary", lead), top, P.grow(table), statement, extra, P.foot(NAME))


def review():
    problems = ('<div class="write"><span>Did you see any problems, or did the same thing happen three times or more in the '
                'last 4 weeks?&nbsp;&nbsp;Yes <span class="box"></span>&nbsp;&nbsp;No <span class="box"></span></span></div>')
    pt = ('<table style="margin-top:2.5mm"><thead><tr><th style="width:50%">Details</th>'
          '<th class="v">What did you do about it?</th></tr></thead><tbody>'
          + '<tr><td style="height:9mm"></td><td class="v"></td></tr>' * 3 + '</tbody></table>')
    th = ('<tr><th>Safe method checklist</th><th class="c v" style="width:8%">Yes</th>'
          '<th class="c v" style="width:8%">No</th></tr>')
    rows = "".join(f'<tr class="w qrow"><td class="q">{q}</td><td class="cell v"><span class="box"></span></td>'
                   f'<td class="cell v"><span class="box"></span></td></tr>' for q in QUESTIONS)
    checklist = f'<table><thead>{th}</thead><tbody>{rows}</tbody></table>'
    lead = "Walk round the kitchen, then look back over the last 4 weeks of the diary. Fill it in even if nothing went wrong."
    return P.page(P.head("4-weekly review", lead), P.fields(("Review date", ""), ("Business", "")),
                  problems, f'<div class="fixed">{pt}</div>', P.grow(checklist),
                  P.write("Additional details", 2), P.fields(("Name", ""), ("Signed", "")), P.foot(NAME))


def build_pdf():
    out = W.ROOT / PDF
    P.render([week(False), week(True), review()], "A4", "210mm", "297mm", out,
             "SFBB diary template (UK) | Blueroll", extra_css=SHEET_CSS)
    P.previews(out, STEM)


FILLED_WEEK = W.sheet_html("/uploads/sfbb-diary-2027-filled.webp", 1240, 1754, "Filled-in week of the SFBB diary 2027 from a cafe, with a fridge problem, a rejected delivery and a new starter trained")
REVIEW = W.sheet_html("/uploads/sfbb-diary-2027-review.webp", 1240, 1754, "4-weekly review from the SFBB diary 2027: problems found, what was done, and the twelve safe method checklist questions")

# The first screen. The finished picture is shown to everybody; with motion allowed the script lays the year out
# leaf by leaf and writes the first week in.
HERO_CSS = """
/* First screen: the whole year laid out in one curve (pictures and script: blueroll-engravings, gen/diary-year). */
body:has(.tp-top) { background: #f0f7fa; }
.tp-top { position: relative; overflow: hidden; background: #d9ecf5; }
.tp-top .tp-hero { position: relative; display: block; margin-top: 0; padding-top: 0; padding-bottom: 0; }
.tp-copy { position: relative; box-sizing: border-box; min-height: 744px; max-width: 480px; padding: 192px 0 72px; display: flex; flex-direction: column; justify-content: center; }
.tp-top .tp-hero h1 { font-size: 84px; line-height: .94; letter-spacing: -.05em; margin-left: -4px; }
.tp-top .tp-lede { max-width: 440px; color: #23272d; margin-top: 24px; }
.tp-top .g-form div[style*="8a9099"] { color: #46525c !important; }
.tp-top .tp-cta { width: 100%; max-width: 440px; }
.tp-scene { position: absolute; left: 50%; top: 0; width: max(2400px, 100vw); aspect-ratio: 2400 / 760; transform: translateX(-50%); }
.tp-scene .f, .tp-scene .g, .tp-scene canvas { position: absolute; left: 0; top: 0; width: 100%; height: 100%; display: block; }
.tp-scene.wait .f { visibility: hidden; }
@media (min-width: 961px) and (max-width: 1199px) {
  .tp-scene { margin-left: 60px; }
}
@media (max-width: 960px) {
  .tp-copy { min-height: 0; max-width: 560px; padding: 56px 0 720px; }
  .tp-top .tp-hero h1 { font-size: 76px; }
  .tp-scene { top: auto; bottom: 0; width: max(640px, 100vw); aspect-ratio: 1600 / 2250; -webkit-mask-image: linear-gradient(transparent, #000 24%); mask-image: linear-gradient(transparent, #000 24%); }
}
@media (max-width: 600px) {
  .tp-copy { padding: 36px 0 536px; }
  .tp-top .tp-hero h1 { font-size: clamp(52px, 17.4vw, 72px); margin-left: -3px; }
  .tp-top .tp-lede { font-size: 17px; line-height: 1.5; margin-top: 18px; }
  .tp-top .tp-cta { margin-top: 24px; max-width: none; }
  .tp-top .g-open { max-width: none !important; }
}
"""
HERO_SCENE = """<div class="tp-scene"><picture><source media="(max-width: 960px)" type="image/avif" srcset="/uploads/sfbb-diary-2027/year-m.avif"><source media="(max-width: 960px)" srcset="/uploads/sfbb-diary-2027/year-m.webp"><source type="image/avif" srcset="/uploads/sfbb-diary-2027/year.avif, /uploads/sfbb-diary-2027/year@2x.avif 2x"><img class="f" src="/uploads/sfbb-diary-2027/year.webp" alt="The weeks of the SFBB diary 2027 laid out in order as one long curve of A4 pages, the first one, 4 to 10 January, filled in by hand" fetchpriority="high"></picture><script>(function(s){if(!matchMedia('(prefers-reduced-motion: no-preference)').matches)return;var i=new Image();s.classList.add('wait');i.className='g';i.alt='';i.src='/uploads/sfbb-diary-2027/year-'+(matchMedia('(max-width: 960px)').matches?'m-start':devicePixelRatio>1?'start@2x':'start')+'.avif';s.appendChild(i)})(document.currentScript.parentNode)</script></div>"""


CFG = {
    "file": "sfbb-diary-template.html", "url": URL, "lang": "en-GB", "hreflang": False,
    "slug": "sfbb-diary", "source": "haccp-template:sfbb-diary", "subject": "New SFBB diary download (UK)",
    "pdf": YEAR_PDF, "img": STEM,
    "title": "SFBB Diary 2027: Free Printable Template (PDF) | Blueroll",
    "desc": "Free SFBB diary for 2027 to print: a dated A4 page for every week of the Safer Food Better Business diary and a 4-weekly review after every fourth week.",
    "doc_name": "SFBB diary 2027 (UK)",
    "crumb": "SFBB diary 2027",
    "h1": "SFBB diary <br>2027",
    "lede": "The Safer Food, Better Business diary with every date filled in: a page for each week of 2027 and a review after every fourth week. Print it, write your name on the cover and start.",
    "hero_scene": HERO_SCENE, "css": HERO_CSS, "scripts": ["/assets/sfbb-diary-year.js"],
    "og": "https://blueroll.app/uploads/sfbb-diary-2027/og.jpg",
    "button": "Get the 2027 diary",
    "note": "The PDF downloads straight away. We also email you our full 22-page HACCP pack, then two short follow-ups. Unsubscribe anytime.",
    "offer": True,
    "chip": ("Diary signed &middot; S Reid", "22:05"),
    "bridge": "This same diary signs itself off in Blueroll",
    "alts": ["Blank SFBB diary week: a row for each day with opening and closing checks, problems and what you did, name and the manager's signature",
             "Filled-in SFBB diary week from a cafe, with a fridge problem, a rejected delivery and a new starter trained",
             "Blank SFBB 4-weekly review: problems found, what was done, and the twelve safe method checklist questions"],
    "sections": [
        {"type": "split", "media": FILLED_WEEK, "shape": "tp-portrait", "h2": "How to fill in the SFBB diary", "blocks": [
            ("ol", ["Print the whole year, 67 A4 pages, or a month at a time, and keep it with your SFBB pack.",
                    "Each day, tick when the opening checks and the closing checks are done.",
                    "If anything goes wrong or changes, write what happened and what you did about it.",
                    "The manager signs the day: safe methods followed and effectively supervised.",
                    "Note any extra checks at the bottom, and do the 4-weekly review every fourth week."]),
            ("p", 'The FSA puts it at about a minute a day. The <a href="opening-closing-checks-template.html">opening and closing checks</a>, the <a href="fridge-temperature-log.html">fridge temperature log</a> and the <a href="kitchen-cleaning-schedule-template.html">cleaning schedule</a> are free too, and <a href="sfbb-guide.html">our SFBB guide</a> walks through the whole pack.')]},
        {"type": "scale", "h2": "What goes in the diary", "intro": [
            ("p", "Three rhythms, all from the Food Standards Agency&rsquo;s own diary pages.")],
         "stops": [("Every day", ["Opening checks done", "Closing checks done", "Problems or changes, and what you did",
                                  "The manager&rsquo;s name and signature"]),
                   ("Every week", ["Extra checks: deep clean, maintenance, dishwasher, probe check, <a href=\"pest-control-log-template.html\">pest control</a>",
                                   "Written in the diary on the day they are done"]),
                   ("Every 4 weeks", ["A walk round the kitchen", "A look back over four weeks of entries",
                                      "Anything serious, or the same thing three times: find out why",
                                      "Twelve checklist questions, from allergens to probe calibration"])]},
        {"type": "split", "media": REVIEW, "shape": "tp-portrait", "h2": "The 4-weekly review", "blocks": [
            ("p", "Every fourth week, walk round the kitchen and watch whether the safe methods are being followed, then look back over the last four weeks of the diary. If something serious happened, or the same thing went wrong three times or more, note it, find out why and write down what you did."),
            ("p", "The review has to be filled in even when nothing went wrong. The checklist asks about allergen information after menu changes, new suppliers, the cleaning schedule, training, food complaints, probe calibration and your extra and &lsquo;prove it&rsquo; checks.")]},
        {"type": "split", "sheet": 1, "h2": "Need a week without dates?", "blocks": [
            ("p", 'Starting part-way through a week, or a page got wet? Print <a href="/blueroll-sfbb-diary-template.pdf">the undated sheets</a>: a blank week, a filled-in example and the 4-weekly review.')]},
        {"type": "cards", "cols": "tp-c4", "h2": "What an inspector looks for in the diary", "intro": [
            ("p", "A diary counts towards the confidence in management score of your food hygiene rating.")],
         "cards": [(None, "No gaps", "A signature for every day you were open, not a week filled in on Friday.", True),
                   (None, "What you did", "Problems written down with the action taken, not just a cross.", True),
                   (None, "Reviews done", "A 4-weekly review every fourth week, even when nothing went wrong.", True),
                   (None, "It matches the kitchen", "What the diary says is what the inspector sees on the day.", True)],
         "after": [("p", '<a href="food-hygiene-ratings-explained.html">Food hygiene ratings explained</a> shows how the three scores add up, and <a href="eho-inspection-checklist.html">the EHO inspection checklist</a> what else to have ready.')]},
        {"type": "split", "shot": "checklists", "h2": "How Blueroll does it", "blocks": [
            ("p", 'Blueroll is the SFBB diary on your team&rsquo;s phones. Opening and closing checks are ticked with a name and a time, a problem asks what was done about it, the manager signs off the day, and the 4-weekly review is ready when it is due. See <a href="sfbb-app.html">the SFBB app</a>.'),
            ("p", 'It costs &pound;24.99 per site per month after a 14-day free trial, with no card needed, and we set it up for you, free. <a href="https://app.blueroll.app/">Start the free trial</a>.')]},
    ],
    "faq": [
        ("What is the SFBB diary?",
         "The diary is the daily record of Safer Food, Better Business, the Food Standards Agency's food safety pack for small caterers. It has week-to-view pages where the manager signs each day that the opening and closing checks were done and the safe methods followed, plus the 4-weekly review, a staff training record, a suppliers' list and a cleaning schedule."),
        ("How do I fill in the SFBB diary?",
         "Each day, tick the opening and closing checks, write down anything that went wrong or changed and what you did about it, and have the manager sign. Note extra checks on the day you do them. Every fourth week, do the 4-weekly review. The FSA puts the daily part at about a minute."),
        ("Can I keep the SFBB diary on a phone instead of paper?",
         'Yes. The FSA gives two options: keep an electronic diary, filling in the diary pages on your device and storing them electronically, or print the diary and fill it in. What matters is that each day is recorded, by whom and when. See <a href="sfbb-app.html">the SFBB app</a>.'),
        ("Where do I get SFBB diary refills?",
         "The FSA's diary refill pages are free to download and print from its Safer Food, Better Business page, separately from the rest of the pack. This one is the same daily record with the 2027 dates filled in and a 4-weekly review after every fourth week."),
        ("When does the 2027 diary start and end?",
         "It starts on Monday 28 December 2026, so the first week of January is complete, and ends on Sunday 2 January 2028: 53 weeks and 13 reviews. The bank holidays marked are those of England and Wales."),
        ("What if the manager is not in?",
         "The manager can hand the diary to a member of staff they have trained to do the checks and sign for the day. That is covered by the training and supervision safe method in the pack."),
        ("Is this template really free?",
         "Yes. No charge, no account and no watermark. Enter your email, the PDF downloads, and you can print it as many times as you need."),
    ],
    "end_h2": "Get the free SFBB diary for 2027",
    "sources": [
        ("Safer food, better business (SFBB)", "https://www.gov.uk/government/publications/safer-food-better-business-sfbb/safer-food-better-business-sfbb", "Food Standards Agency"),
        ("Safer food, better business for caterers", "https://www.gov.uk/government/publications/safer-food-better-business-for-caterers", "Food Standards Agency, GOV.UK"),
        ("SFBB diary: introduction", "https://assets.publishing.service.gov.uk/media/69c53d69b66ff902f454429b/sfbb-diary-02-introduction_4.pdf", "Food Standards Agency (PDF)"),
        ("SFBB diary and 4-weekly review", "https://assets.publishing.service.gov.uk/media/69c53f704a06660f085442ab/sfbb-diary-07-diary-and-4-weekly-review-fixed_0.pdf", "Food Standards Agency (PDF)"),
        ("Regulation (EC) No 852/2004 on the hygiene of foodstuffs, Article 5 (HACCP)", "https://www.legislation.gov.uk/eur/2004/852/article/5", "legislation.gov.uk"),
        ("Food hygiene rating scheme: guidance for businesses", "https://www.gov.uk/government/publications/food-hygiene-rating-scheme-fhrs-guidance-for-businesses/food-hygiene-rating-scheme-fhrs-guidance-for-businesses", "Food Standards Agency, GOV.UK"),
    ],
    "exit_h2": "Take the diary with you",
    "exit_p": "Every week of 2027 on its own page, with the 4-weekly reviews, straight to your Downloads.",
}


def main():
    if "--page-only" not in sys.argv:
        build_pdf()
    W.build([CFG])


if __name__ == "__main__":
    main()
