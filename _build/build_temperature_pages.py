#!/usr/bin/env python3
"""Build the two temperature-log landing pages (UK and US).

    fridge-temperature-log.html   UK, degrees C, source haccp-template:temperature:<placement> (gets the drip)
    food-temperature-log.html     US, degrees F, source us-template:temperature:<placement> (no British drip)

Same skeleton, layout and gate as the cleaning pages (_build/build_cleaning_pages.py).
PDFs and the preview images in uploads/ come from _build/build_temperature_pdfs.py.
Run from the repo root:

    python3 _build/build_temperature_pages.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_cleaning_pages as P  # noqa: E402
from office_pages import section as office  # noqa: E402

UK_URL = "https://blueroll.app/fridge-temperature-log.html"
US_URL = "https://blueroll.app/food-temperature-log.html"
M = "&minus;"
NOTE = "The PDF downloads straight away. We also email you our full 22-page HACCP pack, then two short follow-ups. Unsubscribe anytime."

# The sheet with the visitor's own fridges. assets/fridge-sheet.js draws it and makes the PDF in the browser; until
# something is typed the picture is page 4 of the pack, the same month sheet with empty names.
UNITS = [("Walk-in fridge", "fridge"), ("Prep fridge", "fridge"), ("Display chiller", "fridge"), ("Chest freezer", "freezer")]


def own_row(example, kind):
    pick = "".join(f'<option value="{v}"{" selected" if v == kind else ""}>{t}</option>' for v, t in (("fridge", "Fridge"), ("freezer", "Freezer")))
    return (f'\n          <div class="fs-row"><input type="text" maxlength="40" placeholder="{example}" autocomplete="off" aria-label="Name of the unit">'
            f'<select aria-label="Fridge or freezer">{pick}</select><button type="button" aria-label="Remove">&#10005;</button></div>')


def pills(name, options):
    return '<div class="fs-pills">' + "".join(
        f'<label><input type="radio" name="{name}" value="{v}"{" checked" if i == 0 else ""}><span>{t}</span></label>'
        for i, (v, t) in enumerate(options)) + "</div>"


OWN = f"""<style>
.fs {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 460px); grid-template-areas: "form view" "get view"; grid-template-rows: auto 1fr; column-gap: 80px; }}
.fs-form {{ grid-area: form; max-width: 560px; }}
.fs-side {{ grid-area: view; }}
.fs-get {{ grid-area: get; max-width: 560px; margin-top: 28px; }}
.fs-view {{ margin: 0; }}
.fs-view svg {{ display: block; width: 100%; height: auto; border: 1px solid #e7e9ec; border-radius: 4px; box-shadow: 0 24px 48px -28px rgba(16,24,40,.35); }}
.tp-band p.fs-pages {{ font-size: 15px; margin: 14px 0 0; }}
.tp-band p.fs-pages:empty {{ display: none; }}
.fs-picks {{ display: flex; flex-wrap: wrap; gap: 12px; margin: 28px 0 18px; }}
.fs-pills {{ display: inline-flex; padding: 4px; background: #eef1f0; border-radius: 12px; }}
.fs-pills label {{ position: relative; cursor: pointer; }}
.fs-pills input {{ position: absolute; opacity: 0; inset: 0; margin: 0; cursor: pointer; }}
.fs-pills span {{ display: flex; align-items: center; min-height: 44px; padding: 0 16px; border-radius: 9px; font-size: 15px; font-weight: 600; color: #41464d; white-space: nowrap; }}
.fs-pills input:checked + span {{ background: #fff; color: #16181d; box-shadow: 0 1px 3px rgba(16,24,40,.16); }}
.fs-pills input:focus-visible + span {{ outline: 2px solid #1f9d63; outline-offset: 1px; }}
.fs-list {{ display: grid; gap: 8px; }}
.fs-row {{ display: grid; grid-template-columns: minmax(0, 1fr) 126px 44px; gap: 8px; }}
.fs input[type="text"], .fs select {{ width: 100%; min-height: 46px; padding: 0 14px; font-family: 'Geist', sans-serif; font-size: 16px; color: #16181d; background-color: #fff; border: 1px solid #d3d8dc; border-radius: 10px; }}
.fs input[type="text"]::placeholder {{ color: #8a9099; }}
.fs select {{ appearance: none; -webkit-appearance: none; padding-right: 30px; background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6' fill='none' stroke='%235c626b' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M1 1l4 4 4-4'/%3E%3C/svg%3E"); background-repeat: no-repeat; background-position: right 13px center; }}
.fs input[type="text"]:focus-visible, .fs select:focus-visible {{ outline: 2px solid #1f9d63; outline-offset: 0; border-color: transparent; }}
.fs-row button {{ min-height: 46px; border: 0; border-radius: 10px; background: transparent; color: #7c828b; font-size: 14px; cursor: pointer; }}
.fs-row button:hover {{ background: #f2f3f5; color: #16181d; }}
.fs-add {{ min-height: 44px; margin-top: 4px; padding: 0; border: 0; background: none; font-family: 'Geist', sans-serif; font-size: 16px; font-weight: 600; color: #1f7a52; cursor: pointer; }}
.fs-add:hover {{ text-decoration: underline; }}
.fs-name {{ display: block; margin: 14px 0 8px; font-size: 16px; font-weight: 600; color: #16181d; }}
@media (max-width: 960px) {{
  .fs {{ grid-template-columns: minmax(0, 1fr); grid-template-areas: "form" "view" "get"; grid-template-rows: none; }}
  .fs-side {{ max-width: 520px; margin-top: 32px; }}
}}
@media (max-width: 600px) {{
  .fs-row {{ grid-template-columns: minmax(0, 1fr) 116px 36px; gap: 6px; }}
  .fs-picks {{ gap: 8px; }}
  .fs-pills {{ display: flex; width: 100%; }}
  .fs-pills label {{ flex: 1; }}
  .fs-pills span {{ justify-content: center; padding: 0 8px; }}
  .fs input[type="text"], .fs select {{ padding-left: 12px; }}
}}
</style>
    <div class="fs" id="fs">
      <div class="fs-form">
        <h2>Make a fridge temperature check sheet with your own fridges</h2>
        <p>One page for the whole month, or one for each week. Type in your fridges and the sheet changes as you go.</p>
        <div class="fs-picks">
          {pills("fs-period", (("month", "One month"), ("week", "One week")))}
          {pills("fs-checks", (("2", "Twice a day"), ("1", "Once a day")))}
        </div>
        <div class="fs-list">{"".join(own_row(*u) for u in UNITS)}
        </div>
        <button type="button" class="fs-add">Add a fridge or freezer</button>
        <label class="fs-name" for="fs-business">Business name</label>
        <input type="text" id="fs-business" maxlength="60" autocomplete="organization">
      </div>
      <div class="fs-side">
        <div class="fs-view tp-sheet"><img src="/uploads/temperature-uk-page-4.png?v={P.IMG_V}" width="1240" height="1755" alt="Blank monthly fridge and freezer temperature record sheet in &deg;C: 31 days, morning and evening, with initials and what you did" loading="lazy"></div>
        <p class="fs-pages" aria-live="polite"></p>
      </div>
      <div class="fs-get">
      {P.gate("maker", "Get my sheet", NOTE, offer=True)}
      </div>
    </div>
    <script src="/assets/sheet-core.js?v=20261214a" defer></script>
    <script src="/assets/fridge-sheet.js?v=20261214b" defer></script>"""

UK = {
    "file": "fridge-temperature-log.html", "url": UK_URL, "uk_url": UK_URL, "us_url": US_URL, "lang": "en-GB",
    "slug": "temperature", "source": "haccp-template:temperature", "subject": "New fridge temperature log download (UK)",
    "pdf": "blueroll-fridge-temperature-log.pdf", "img": "temperature-uk-page",
    "files": "blueroll-fridge-temperature-log",
    "date": "2026-12-14",
    "title": "Fridge Temperature Log Sheet: Free UK PDF, Excel | Blueroll",
    "desc": "Free weekly and monthly fridge and freezer temperature sheets for UK kitchens in PDF, Excel and Word. Or type in your own fridges and print a check sheet.",
    "doc_name": "Fridge temperature log sheet (UK)",
    "crumb": "Fridge temperature log sheet",
    "h1": "Free fridge temperature log sheet",
    "lede": "Weekly and monthly sheets for fridges, freezers, display chillers and the cold room, in printable A4 PDF, Excel and Word. Or make one with your own fridges on it.",
    "button": "Get the free log",
    "note": NOTE,
    "offer": True,
    "gates": 4,
    # The gate under the visitor's own sheet gives that sheet, and does not ask twice for the email address.
    "script_edits": [
        ("  function download() {\n", "  function download(loc) {\n    if (loc === 'maker' && window.brFridgeSheet) { window.brFridgeSheet.download(); return; }\n"),
        ("    download();\n  }\n\n  document", "    download(placement);\n  }\n\n  document"),
        ("    function showForm() {\n", "    function showForm() {\n      if (loc === 'maker' && downloaded) { idle.style.display = 'none'; sent.style.display = 'block'; download(loc); return; }\n"),
    ],
    "chip": ("Fridge 2 &middot; PK", "3.9&deg;C"),
    "bridge": "This same log fills itself in Blueroll",
    "alts": ["Blank weekly fridge and freezer temperature log in &deg;C, with the target temperature for each unit and a column for each day",
             "Filled-in fridge temperature log, with an out-of-range reading circled and what was done written below",
             "Blank cooking, cooling and hot-holding log with the UK safe temperatures"],
    "sections": [
        {"type": "raw", "id": "your-fridges", "html": OWN},
        {"type": "split", "sheet": 2, "h2": "How to use the log", "blocks": [
            ("ol", ["Tape the sheet to the fridge door.",
                    'Read every unit when you open and before you close, from the display or with a clean probe between packs of chilled food. See <a href="https://help.blueroll.app/food-safety-law/temperature-checks/">when to check during a shift</a>.',
                    "Write the number, the time and your initials, not a tick.",
                    'Circle a reading out of range, write down what you did, and recheck. Here is <a href="https://help.blueroll.app/temperatures/fridge-above-8-degrees/">what to do when a fridge is above 8&deg;C</a>.',
                    "Check your probe thermometer in iced water and write down the result."]),
            ("p", 'The <a href="free-haccp-template.html">22-page HACCP pack</a>, the <a href="kitchen-cleaning-schedule-template.html">kitchen cleaning schedule</a>, the <a href="opening-closing-checks-template.html">opening and closing checks</a> and our <a href="sfbb-guide.html">SFBB guide</a> cover the rest of the paperwork. Kitchens in Scotland can use the <a href="haccp-template-scotland.html">CookSafe HACCP template</a>.')]},
        {"type": "cards", "h2": "Safe temperatures in the UK", "intro": [
            ("p", "The numbers an inspector expects to see on your log and your probe.")],
         "cards": [("5&deg;C", "Fridges", "Set fridges and chilled display to 5&deg;C or below."),
                   ("8&deg;C", "Chilled food, at most", "The law in England, Wales and Northern Ireland, and the recommendation in Scotland."),
                   (f"{M}18&deg;C", "Freezers", "Keep frozen food at &minus;18&deg;C or below."),
                   ("70&deg;C", "Cooking", "A core temperature of 70&deg;C for 2 minutes, or 75&deg;C for 30 seconds."),
                   ("63&deg;C", "Hot holding", "Keep hot food at 63&deg;C or above."),
                   ("82&deg;C", "Reheating in Scotland", "Elsewhere, reheat until steaming hot all the way through, and only once.")],
         "after": [("p", f"A probe should read between {M}1&deg;C and 1&deg;C in iced water, and between 99&deg;C and 101&deg;C in boiling water.")]},
        {"type": "split", "sheet": 3, "h2": "What the law expects", "blocks": [
            ("p", "Chilled food must be kept at 8&deg;C or below in England, Wales and Northern Ireland. The Food Standards Agency recommends setting fridges to 5&deg;C or below to keep that margin through door openings and deliveries."),
            ("p", "Safer Food, Better Business asks you to check fridges and chilled display at least once a day, starting with your opening checks. In England, holding food above 8&deg;C, or hot food below 63&deg;C, is an offence, with time-limited exceptions for service and display."),
            ("p", "The third sheet records core temperatures for cooking, cooling, reheating and hot holding.")]},
        {"type": "split", "shot": "checklists", "h2": "How Blueroll does it", "blocks": [
            ("p", 'In Blueroll the same checks are on your team&rsquo;s phones. Every check has a safe range, so a reading outside it is flagged the moment it is logged, the manager is notified, and the corrective action is recorded on the same entry. See <a href="haccp-checklists.html">how the checklists work</a>. Between checks, <a href="wifi-temperature-logger.html">a Wi-Fi temperature logger</a> can watch the fridge and alert your phone.'),
            ("p", 'It costs &pound;24.99 per site per month after a 14-day free trial, with no card needed, and we set it up for you, free. <a href="https://app.blueroll.app/onboarding">Start the free trial</a>.')]},
        office("blueroll-fridge-temperature-log", "The temperature log in Excel and Word", [
            ("p", "Rename the fridges to match your kitchen, then print it or fill it in on a computer."),
            ("ul", ["In Excel, type the number you read. The cell turns amber above 5&deg;C and red above 8&deg;C, and the highest reading of the week fills in by itself.",
                    "In Word, the same log opens as a page you can edit: add your name, delete rows, print.",
                    "Both have the weekly and the monthly log, a cooking, cooling and hot-holding log and a filled-in example."])]),
    ],
    "faq": [
        ("How often should I record fridge temperatures?",
         "At least once a day, starting with your opening checks: that is what Safer Food, Better Business asks for. Twice is better, when you open and before you close, because a fridge that fails at noon is found the same evening. Write the actual number each time, not a tick."),
        ("What temperature should a commercial fridge be in the UK?",
         f"5&deg;C or below. The legal maximum for chilled food in England, Wales and Northern Ireland is 8&deg;C, so 5&deg;C leaves a margin for door openings and deliveries. Freezers should be at {M}18&deg;C or below."),
        ("What should I do when a fridge reading is too high?",
         "Check again with a probe, in the food or in water kept in the unit, and look for the cause: a door left open, a delivery just loaded, a blocked fan. If the unit stays above 5&deg;C, move the food to another fridge and call an engineer. Throw away food that has not been kept chilled for more than four hours. If you do not know how long the fridge was down, ask your council&rsquo;s environmental health team. Write down the reading, the time, what you did and the recheck."),
        ("Should I record freezer temperatures too?",
         f"The daily check in Safer Food, Better Business is for fridges and chilled display. A freezer is worth a line on the same sheet: {M}18&deg;C or below shows it is working, and a number that climbs from day to day warns you before the food thaws."),
        ("Is a fridge temperature log a legal requirement?",
         "The law does not name a fridge log. It says a food business must keep records that fit its size, to show that its food safety checks work, and that chilled food must stay at 8&deg;C or below in England, Wales and Northern Ireland. A daily sheet is a simple way to show an officer both."),
        ("How long should I keep fridge temperature records?",
         "The law says for an appropriate period and gives no number of months. Keep the sheets at least until your next inspection, so the officer can look back through them. With the monthly sheet, a year is twelve pages."),
        ("Is this template really free?",
         "Yes. No charge, no account and no watermark. Enter your email, the PDF downloads, and you can print it for as long as paper works for you."),
    ],
    "end_h2": "Get the free fridge temperature log",
    "sources": [
        ("Food hygiene for businesses: chilling and freezing", "https://www.gov.uk/food-hygiene-businesses/chilling-and-freezing", "Food Standards Agency, GOV.UK"),
        ("Food hygiene for businesses: cooking food safely", "https://www.gov.uk/food-hygiene-businesses/cooking", "Food Standards Agency, GOV.UK"),
        ("Safer food, better business for caterers: chilled storage and displaying chilled food", "https://www.gov.uk/government/publications/safer-food-better-business-for-caterers", "Food Standards Agency, GOV.UK"),
        ("Regulation (EC) No 852/2004, Article 5: records", "https://www.legislation.gov.uk/eur/2004/852/article/5", "legislation.gov.uk"),
        ("The Food Safety and Hygiene (England) Regulations 2013, Schedule 4", "https://www.legislation.gov.uk/uksi/2013/2996/schedule/4", "legislation.gov.uk"),
        ("The Food Hygiene (Scotland) Regulations 2006, Schedule 4", "https://www.legislation.gov.uk/ssi/2006/3/schedule/4", "legislation.gov.uk"),
    ],
    "exit_h2": "Take the log with you",
    "exit_p": "Four printable sheets: the weekly log, a filled-in example, the cooking and cooling log, and the monthly sheet, straight to your Downloads.",
}

US = {
    "file": "food-temperature-log.html", "url": US_URL, "uk_url": UK_URL, "us_url": US_URL, "lang": "en-US",
    "slug": "us-temperature", "source": "us-template:temperature", "subject": "New food temperature log download (US)",
    "pdf": "blueroll-food-temperature-log.pdf", "img": "temperature-us-page",
    "files": "blueroll-food-temperature-log",
    "title": "Food Temperature Log Sheet: PDF, Excel, Word | Blueroll",
    "desc": "Free food temperature log sheets in &deg;F, in PDF, Excel and Word: a cooler and freezer log, a filled-in example, and a cooking log based on the FDA Food Code.",
    "doc_name": "Food temperature log sheet (US)",
    "crumb": "Food temperature log sheet",
    "h1": "Free food temperature log sheet",
    "lede": "A weekly log in printable PDF, Excel and Word, in &deg;F, for the walk-in, reach-ins, prep-line cooler and freezers, plus a filled-in example and a cooking, hot-holding and cooling log with Food Code temperatures.",
    "button": "Get the free log",
    "note": "The PDF downloads right away. We also email you a copy, once. Unsubscribe anytime.",
    "chip": ("Walk-in cooler &middot; DL", "37&deg;F"),
    "bridge": "This same log fills itself in Blueroll",
    "alts": ["Blank weekly cooler and freezer temperature log in &deg;F, with the target temperature for each unit and a column for each day",
             "Filled-in cooler and freezer temperature log, with an out-of-range reading circled and what was done written below",
             "Food temperature log for cooking, hot holding and cooling, with FDA Food Code temperatures"],
    "sections": [
        {"type": "split", "sheet": 2, "h2": "How to use the log", "blocks": [
            ("ol", ["Tape the sheet to the walk-in door.",
                    "Read every cooler and freezer at opening and before close.",
                    "Write the number, the time and your initials, not a check mark.",
                    "Circle a reading out of range, write down what you did, and recheck.",
                    "Use the third sheet for final cooking temperatures, hot holding and cooling."]),
            ("p", 'The <a href="restaurant-cleaning-checklist.html">restaurant cleaning checklist</a> and the <a href="restaurant-health-inspection-checklist.html">restaurant health inspection checklist</a> are free too.')]},
        {"type": "cards", "h2": "FDA Food Code temperatures", "intro": [
            ("p", "Your state or county may have adopted a different edition of the Food Code, and its rules come first.")],
         "cards": [("41&deg;F", "Cold holding", "Coolers, reach-ins and the prep line. Freezers are usually kept at 0&deg;F or below."),
                   ("135&deg;F", "Hot holding", "Hot-held food stays at 135&deg;F or above."),
                   ("165&deg;F", "Poultry and reheating", "Poultry and stuffed foods for under a second. Food reheated for hot holding for 15 seconds, within 2 hours."),
                   ("155&deg;F", "Ground beef and pork", "For 17 seconds."),
                   ("145&deg;F", "Steaks, fish and eggs", "Steaks, chops, fish and eggs for immediate service, for 15 seconds."),
                   ("6 hours", "Cooling", "From 135&deg;F to 70&deg;F within 2 hours, then to 41&deg;F within 6 hours in total.")]},
        {"type": "split", "sheet": 3, "h2": "What the Food Code expects", "blocks": [
            ("p", "Inspectors check cold holding, hot holding and cooling early: improper holding temperatures are one of the five foodborne illness risk factors the FDA Food Code is built to control."),
            ("p", f"Your log should show a real reading for every unit, who took it, and what you did when a reading was out of range. How inspections are scored in {P.CITY_LINKS}.")]},
        {"type": "split", "shot": "checklists", "h2": "How Blueroll does it", "blocks": [
            ("p", 'In Blueroll the same checks are on your team&rsquo;s phones. Every check has a safe range, so a reading outside it is flagged the moment it is logged, the manager is notified, and the corrective action is recorded on the same entry. See <a href="haccp-checklists.html">how the checklists work</a>.'),
            ("p", 'Try it free for 14 days, no card needed. <a href="https://app.blueroll.app/onboarding">Start the free trial</a>.')]},
        office("blueroll-food-temperature-log", "The temperature log in Excel and Word", [
            ("p", "Rename the coolers to match your kitchen, then print it or fill it in on a computer."),
            ("ul", ["In Excel, type the number you read. The cell turns amber above 39&deg;F and red above 41&deg;F, and the highest reading of the week fills in by itself.",
                    "In Word, the same log opens as a page you can edit: add your name, delete rows, print.",
                    "Both have a cooking, cooling and hot-holding log and a filled-in example."])]),
    ],
    "faq": [
        ("What temperature should a walk-in cooler be?",
         "41&deg;F or below for cold holding under the FDA Food Code. Many kitchens set the walk-in at 36-38&deg;F to leave a margin for door openings and deliveries. A walk-in freezer is usually kept at 0&deg;F or below."),
        ("How often should I check and log food temperatures?",
         "Coolers and freezers at least at opening and before close; hot-held food every 2 to 4 hours; cooling food at the 2-hour and 6-hour marks. Write the actual number each time, not a check mark."),
        ("What should I do when a cooler reading is too high?",
         "Check again with a calibrated probe thermometer in the food itself, and find the cause: a door left open, lids off the prep-line cooler, a delivery just loaded, a blocked condenser. Move the food to a unit that is holding temperature and call for service if the unit does not recover. Decide what happens to the food using your local code&rsquo;s time limits; when in doubt, throw it out. Write down the reading, the time, what you did and the recheck."),
        ("Is this log free?",
         "Yes. No charge, no account and no watermark. Enter your email, the PDF downloads, and you can print as many copies as you need."),
    ],
    "end_h2": "Get the free food temperature log",
    "sources": [P.FOOD_CODE],
    "exit_h2": "Take the log with you",
    "exit_p": "Three printable sheets: the cooler and freezer log, a filled-in example, and the cooking, hot-holding and cooling log.",
}


def main():
    P.build((UK, US))


if __name__ == "__main__":
    main()
