#!/usr/bin/env python3
"""Blueroll HACCP plan template (the free PDF behind /free-haccp-template.html).

Writes _build/haccp_pack/pack.html, prints it to blueroll-haccp-template.pdf with headless Chrome and renders
page previews for the landing page into uploads/haccp/.

  python3 _build/build_haccp_pack.py            # html + pdf + previews
  python3 _build/build_haccp_pack.py --html     # html only

Temperatures and rules follow the FSA's Safer Food, Better Business and gov.uk food hygiene guidance
(England, Wales and Northern Ireland), with the Scottish reheating figure noted. Example data is invented
for a demo café and says so on every filled page.
"""
import html, os, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_build" / "haccp_pack"
IMG = OUT / "img"
ENGRAVINGS = Path(os.environ.get("HACCP_ENGRAVINGS") or Path.home() / "Projects" / "blueroll-engravings" / "out" / "haccp")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
EDITION = "December 2026 edition"
CAFE = "St James’s Café"
E = html.escape

STEPS = [  # id, engraving, name, short
    ("delivery", "delivery", "Delivery", "Food arrives"),
    ("storage", "fridge", "Chilled storage", "Fridge and freezer"),
    ("prep", "prep", "Preparation", "Raw and ready-to-eat"),
    ("cooking", "cooking", "Cooking", "Cooked through"),
    ("cooling", "cooling", "Cooling", "Cooled fast"),
    ("hot", "hot-holding", "Hot holding and reheating", "Kept hot"),
    ("cleaning", "cleaning", "Cleaning", "Every surface, every day"),
]

# The filled plan for the example café: limit, what the limit means, what could go wrong, check, if it goes wrong, record.
PLAN = {
    "delivery": ("8°C or below", "For chilled food. We aim for 5°C. Frozen food at −18°C or below. Packaging intact, in date.",
                 "Food arrives warm, damaged or out of date.",
                 "Probe one chilled item from every delivery. Check packaging and dates.",
                 "Refuse it. Write down what and why. Tell the supplier the same day.", "Delivery checks", "delivery"),
    "storage": ("8°C or below", "The legal limit for fridges. We keep ours at 5°C. Freezers at −18°C. Raw meat covered, on the bottom shelf.",
                "A fridge fails or is left open. Raw meat drips onto ready-to-eat food.",
                "Read every fridge and freezer at opening and at closing.",
                "Move food to a working fridge. Over 8°C for more than four hours: bin it.", "Temperature log", "temp"),
    "prep": ("Raw kept apart", "Separate boards and knives for raw meat. Surfaces disinfected between tasks. Every tub labelled with a use-by date.",
             "Bacteria spread from raw meat. An allergen gets into the wrong dish.",
             "Opening checks every morning. The shift lead watches prep.",
             "Bin ready-to-eat food that touched raw meat. Clean and disinfect again.", "Opening checks", "opening"),
    "cooking": ("75°C for 30 seconds", "Core temperature, in the thickest part. 70°C for 2 minutes also works.",
                "Food is not cooked through, so bacteria survive.",
                "Probe every batch of chicken, burgers and rolled meat.",
                "Keep cooking, then probe again.", "Temperature log", "temp"),
    "cooling": ("Below 8°C in 90 minutes", "Shallow trays, lids off, then straight into the fridge.",
                "Food cools slowly and bacteria grow while it is warm.",
                "Write the time it comes off the heat. Probe it at 90 minutes.",
                "Still above 8°C at 90 minutes: bin it. Use smaller trays next time.", "Temperature log", "temp"),
    "hot": ("63°C or above", "Reheat to 75°C, once only. 82°C in Scotland.",
            "Hot food cools on the counter and bacteria grow.",
            "Probe when it goes out and every two hours during service.",
            "Under two hours below 63°C: reheat once. Longer, or unsure: bin it.", "Temperature log", "temp"),
    "cleaning": ("Disinfectant to BS EN 1276", "Or BS EN 13697, used at its contact time. Chemicals stored away from food.",
                 "Dirty surfaces spread bacteria. Chemicals get into food.",
                 "The cleaning schedule is signed for every task, every day.",
                 "Clean it again before anyone uses it. Tell the shift lead.", "Cleaning schedule", "clean"),
}

ALLERGENS = ["Celery", "Cereals with gluten", "Crustaceans", "Eggs", "Fish", "Lupin", "Milk", "Molluscs", "Mustard",
             "Tree nuts", "Peanuts", "Sesame", "Soya", "Sulphites"]

PAGES = []  # filled as pages are built: (title, number)


def img(name, cls="", alt=""):
    p = IMG / f"{name}.png"
    return f'<img class="{cls}" src="img/{E(name)}.png" alt="{E(alt)}">' if p.exists() else f'<span class="{cls} ph"></span>'


def page(title, body, lead="", filled=False, cls=""):
    n = len(PAGES) + 1
    PAGES.append((title, n))
    pill = '<span class="pill">Filled example</span>' if filled else ""
    head = f"""<header class="ph-head"><div class="ph-title"><h1>{E(title)}</h1>{pill}</div>
      <img class="wm" src="../../assets/blueroll-wordmark.svg" alt="Blueroll"></header>"""
    lead = f'<p class="lead">{lead}</p>' if lead else ""
    note = f'<p class="example">Example: {E(CAFE)}, a demo café. Use it to see how a filled sheet looks, then keep your own.</p>' if filled else ""
    return f"""<section class="page {cls}">{head}{lead}{note}<div class="body">{body}</div>
      <footer class="pf"><span>HACCP plan template, {EDITION}</span><span>blueroll.app</span><span>Page {n}</span></footer></section>"""


def pad(rows, n, width):
    return list(rows) + [("",) * width] * max(0, n - len(rows))


def hand(s):
    return f'<span class="hand">{s}</span>'


def lines(n, cls="wl"):
    return "".join(f'<div class="{cls}"></div>' for _ in range(n))


UNIT = re.compile(r"(\d) (?=(°C|s\b|min\b|seconds?\b|minutes?\b|hours?\b|days?\b|weeks?\b|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec))")
KEEP = ["use-by", "Use-by", "ready-to-eat", "Ready-to-eat", "out-of-date", "Out-of-date", "bain-marie", "Four-weekly", "four-weekly",
        "one-minute", "BS EN 1276", "BS EN 13697", "St James’s"]


def typo(doc):
    """Number and unit never split, hyphenated words never broken, in every text node of the body."""
    def fix(m):
        t = UNIT.sub("\\1\u00a0", m.group(1))
        for w in KEEP:
            t = t.replace(w, f'<span class="nw">{w}</span>')
        return ">" + t + "<"
    i = doc.index("<body>")
    return doc[:i] + re.sub(r">([^<>]+)<", fix, doc[i:])


# ---------------------------------------------------------------------------------------------------------- pages
def cover():
    flow = "".join(f"""<li><div class="cv-pic">{img(eng, alt=name)}</div><span class="cv-n">{i}</span><span class="cv-name">{E(name if i != 6 else 'Hot holding')}</span></li>"""
                   for i, (_, eng, name, _) in enumerate(STEPS, 1))
    PAGES.append(("Cover", 1))
    return f"""<section class="page cover">
      <img class="cv-wm" src="../../assets/blueroll-wordmark.svg" alt="Blueroll">
      <h1 class="cv-title">HACCP plan<br>template</h1>
      <p class="cv-sub">For UK cafés, restaurants and takeaways. Your plan, the daily records behind it, and a filled example of every page.</p>
      <ol class="cv-flow">{flow}</ol>
      <div class="cv-foot">
        <div><b>Inside</b><p>Your HACCP plan in seven steps<br>A filled plan for a café<br>Quick reference temperatures<br>What the EHO will ask</p></div>
        <div><b>Daily records</b><p>Opening and closing checks<br>Temperature log<br>Cleaning schedule<br>Delivery checks<br>Corrective actions<br>Allergen matrix</p></div>
        <div><b>{EDITION}</b><p>Temperatures from the Food Standards Agency’s Safer Food, Better Business guidance.</p></div>
      </div></section>"""


def how_to(toc):
    rows = "".join(f'<li><span>{E(t)}</span><span class="dots"></span><span>{n}</span></li>' for t, n in toc)
    when = "".join(f'<tr><td class="u"><b>{a}</b></td><td class="u">{b}</td><td>{REF[k]}</td></tr>' for a, b, k in [
        ("Every day, at opening and closing", "Opening and closing checks, fridge and freezer temperatures", "opening"),
        ("Every day, during service", "Cooking, cooling and hot holding temperatures, cleaning schedule", "temp"),
        ("Every delivery", "Delivery checks", "delivery"),
        ("Whenever a check fails", "Corrective actions", "fix"),
        ("When a dish, recipe or supplier changes", "Allergen matrix", "allergen"),
        ("Every four weeks", "Four-weekly review", "review")])
    body = f"""<div class="two">
      <ol class="steps3">
        <li><b>Write your plan.</b> Pages 4 and 6. Go through the seven steps of your kitchen and say, for each one, what could go wrong, how you stop it and how you check. Pages 5 and 7 are the same sheets filled in for a café, at the level of detail an inspector expects.</li>
        <li><b>Keep the daily records.</b> Each record comes as a blank sheet and a filled one. Print the blank, fill it in on shift, file it by week.</li>
        <li><b>Review it.</b> Every four weeks, and whenever the menu, a supplier or a piece of equipment changes. Page 21 is the review sheet.</li>
      </ol>
      <div class="toc"><h2>In this pack</h2><ol>{rows}</ol></div></div>
      <h2 class="sec">When to fill in what</h2><table class="grid when"><tr><th>When</th><th>What you fill in</th><th>Page</th></tr>{when}</table>
      <div class="note"><b>Where you are.</b> In England, Wales and Northern Ireland this pack works alongside the FSA’s Safer Food, Better Business. In Scotland the matching guide is CookSafe, and reheated food must reach 82°C.</div>"""
    return page("How to use this pack", body, "Every UK food business needs a written food safety system based on HACCP and records that show it works. This pack is both.")


def quick_ref():
    cards = [
        ("Fridge", "8°C or below", "The legal limit. Aim for 5°C or below. Check at opening and closing.", "fridge"),
        ("Freezer", "−18°C or below", "Check at opening and closing.", "fridge"),
        ("Cooking", "75°C for 30 s", "Core temperature, thickest part. Or 70°C for 2 minutes, 80°C for 6 seconds.", "cooking"),
        ("Hot holding", "63°C or above", "Out for display up to 2 hours, once. Then reheat or throw away.", "hot-holding"),
        ("Reheating", "75°C", "82°C in Scotland. Reheat once only.", "hot-holding"),
        ("Cooling", "8°C within 90 min", "Below 8°C within 90 minutes. Shallow trays, then into the fridge.", "cooling"),
    ]
    c = "".join(f"""<div class="tcard"><span class="tc-k">{k}</span><div class="tc-v">{v}</div><p>{d}</p></div>""" for k, v, d, e in cards)
    who = ["Manager", "Fridge and freezer engineer", "Pest control", "Council food safety team"]
    nums = "".join(f'<tr><td class="u">{w}</td><td></td><td></td></tr>' for w in who)
    al = "".join(f"<li>{a}</li>" for a in ALLERGENS)
    body = f"""<div class="tgrid">{c}</div>
      <div class="two tight"><div class="note"><b>Cold food on display.</b> It can be out of the fridge for up to four hours, once. After that it goes back below 8°C or in the bin.</div>
      <div class="note"><b>Probe check.</b> In iced water it should read −1°C to 1°C, in boiling water 99°C to 101°C. If it does not, replace it.</div></div>
      <h2 class="sec">The 14 allergens you must declare</h2><ul class="algrid">{al}</ul>
      <h2 class="sec">Useful numbers</h2><table class="grid nums"><tr><th>Who</th><th>Name</th><th>Phone</th></tr>{nums}</table>
      <p class="small">Keep this page on the kitchen wall. Figures for England, Wales and Northern Ireland from the FSA’s Safer Food, Better Business.</p>"""
    return page("Quick reference", body)


def plan_about(filled=False):
    h = lambda v: hand(v) if filled else ""
    fields = [("Business name", 1, CAFE), ("Address", 2, "14 Orchard Row, London"), ("Person responsible for food safety", 1, "S. Mehta, owner"),
              ("Written by and date", 1, "S. Mehta, 2 Dec 2026")]
    f = "".join(f'<div class="field"><label>{l}</label><div class="fv">{h(v)}</div>{lines(n)}</div>' for l, n, v in fields)
    kinds = [("Hot meals cooked to order", True), ("Food cooked ahead and cooled", True), ("Sandwiches, salads, cold food", True),
             ("Cakes and desserts", True), ("Takeaway or delivery", True), ("Food served to children or care homes", False)]
    mark = '<svg class="tk" viewBox="0 0 10 10" aria-hidden="true"><path d="M1.8 5.6 4.2 8.1 8.9 1.4"/></svg>'
    tick = lambda on: f'<span class="box">{mark if filled and on else ""}</span>'
    k = "".join(f"<li>{tick(on)}{x}</li>" for x, on in kinds)
    team = [("S. Mehta", "Owner", "Level 3, March 2025", "March 2025"), ("A. Kowalska", "Cook", "Level 2, January 2026", "January 2026"),
            ("J. Lewis", "Shift lead", "Level 2, September 2025", "September 2025")] if filled else []
    team = "".join(f"<tr><td>{hand(a)}</td><td>{hand(b)}</td><td>{hand(c)}</td><td>{hand(d)}</td></tr>" for a, b, c, d in pad(team, 5, 4))
    flow = "".join(f"""<li>{img(eng, 'fl-img', name)}<div><b>{i}. {E(name)}</b>{tick(True)} We do this</div></li>"""
                   for i, (_, eng, name, _) in enumerate(STEPS, 1))
    extra = hand("Milk for coffee: Fridge 1, same checks as step 2.") if filled else ""
    body = f"""<div class="two"><div>{f}</div><div><div class="field"><label>What you make and serve</label><ul class="ticks">{k}</ul></div>
      <div class="field"><label>Steps your kitchen has that are not listed</label><div class="fv">{extra}</div>{lines(3)}</div></div></div>
      <h2 class="sec">Your food flow</h2><ol class="flow">{flow}</ol>
      <h2 class="sec">Your team and their training</h2><table class="grid team"><tr><th>Name</th><th>Role</th><th>Food hygiene training, level and date</th><th>Allergen training, date</th></tr>{team}</table>"""
    lead = "" if filled else "Start with what you make, who makes it, and the route food takes through your kitchen. Tick every step you have."
    return page("Your HACCP plan: your business", body, lead, filled=filled)


def plan_chart(filled=False):
    """The seven-step chart. Blank and filled are the same sheet; the filled one is written in by hand."""
    head = ("<colgroup><col class='c-st'><col class='c-w'><col class='c-l'><col class='c-c'><col class='c-f'><col class='c-r'></colgroup>"
            "<tr><th>Step</th><th>What could go wrong</th><th>How you control it, with the limit</th><th>How you check, how often</th><th>If it goes wrong</th><th>Record</th></tr>")
    rows = ""
    for i, (sid, eng, name, _) in enumerate(STEPS, 1):
        cells = "<td></td>" * 5
        if filled:
            limit, detail, risk, chk, fix, rec, ref = PLAN[sid]
            cells = (f"<td>{hand(risk)}</td><td>{hand(f'<span class=lim>{limit}</span>{detail}')}</td><td>{hand(chk)}</td>"
                     f"<td>{hand(fix)}</td><td>{hand(f'{rec}, p. {REF[ref]}')}</td>")
        rows += f'<tr><td class="st">{img(eng, "st-img")}<b>{i}. {E(name)}</b></td>{cells}</tr>'
    v = (lambda x: hand(x)) if filled else (lambda x: "")
    sign = f"""<div class="sign"><div><label>Plan written by</label>{v('S. Mehta, owner')}</div><div><label>Date</label>{v('2 Dec 2026')}</div>
      <div><label>Next review</label>{v('30 Dec 2026')}</div></div>"""
    body = f'<table class="chart{" filled" if filled else ""}">{head}{rows}</table>{sign}'
    lead = "" if filled else "One row for each step. The limit is the number that decides safe or not safe: a temperature, a time, a date."
    return page("Your HACCP plan: the seven steps", body, lead, filled=filled)


def eho():
    qs = [
        ("Show me today’s opening checks.", "Opening and closing checks", "opening"),
        ("What were last week’s fridge temperatures?", "Temperature log", "temp"),
        ("Who fills these in, and when?", "Initials and times on every record", None),
        ("How do you know the probe is accurate?", "Temperature log, probe check", "temp"),
        ("Who cleaned the extractor this week?", "Cleaning schedule", "clean"),
        ("Show me your last delivery check.", "Delivery check form", "delivery"),
        ("What did you do when a fridge went over 8°C?", "Corrective action log", "fix"),
        ("Which allergens are in this dish?", "Allergen matrix", "allergen"),
        ("How do you cook chicken through?", "Your HACCP plan, step 4", "plan"),
        ("When did you last review your plan?", "Four-weekly review", "review"),
    ]
    rows = "".join(f'<li><span class="q-n">{i}</span><span class="q">“{E(q)}”</span><span class="q-a">{E(a)}{" &rarr; page " + str(REF[k]) if k else ""}</span></li>'
                   for i, (q, a, k) in enumerate(qs, 1))
    body = f"""<ol class="qlist">{rows}</ol>
      <div class="note"><b>The one-minute test.</b> If anyone on shift can point to each answer within a minute, the inspection holds no surprises.</div>
      <h2 class="sec">Your last inspection</h2><div class="meta"><div><label>Date</label></div><div><label>Food hygiene rating</label></div><div><label>Inspector</label></div></div>
      <div class="field"><label>What they asked you to change, and the date you did it</label>{lines(4)}</div>"""
    return page("What the EHO will ask", body, "Ten questions inspectors open with, and where in this pack each answer lives. Pin it where the team can see it.")


def checks(filled):
    open_items = [
        ("Temperatures", ["Fridge 1 at 8°C or below (aim 5°C)", "Fridge 2 at 8°C or below (aim 5°C)", "Freezer at −18°C or below", "Probe clean, working and in the kitchen"], True),
        ("Food", ["Everything in date and labelled", "Raw meat covered, on the bottom shelf", "Food covered in the fridge", "Out-of-date food thrown away and noted"], False),
        ("Hygiene", ["Handwash basin: hot water, soap, paper towels", "Surfaces cleaned and disinfected", "Separate boards and knives for raw meat", "No signs of pests"], False),
    ]
    close_items = ["Food covered, labelled and in the fridge", "Hot food cooled or thrown away", "Surfaces and equipment cleaned", "Bins emptied", "Fridge and freezer read and written down"]
    temps = {"Fridge 1": "4.0", "Fridge 2": "9.1", "Freezer at": "−19"}

    def row(t, temp_box):
        key = next((k for k in temps if t.startswith(k)), None)
        reading, cls, tick = "", "", ""
        if filled:
            tick = hand("✓")
            if temp_box and key:
                reading = hand(temps[key] + "°C")
                if temps[key] == "9.1": cls, tick = ' class="tv warn"', hand("✗")
        ini = hand("AK") if filled else ""
        return f'<tr><td class="ck">{tick}</td><td>{t}</td><td{cls or " class=tv"}>{reading}</td><td class="in">{ini}</td></tr>'

    groups = "".join(f'<tr class="grp"><td colspan="4">{g}</td></tr>' + "".join(row(t, tb) for t in items) for g, items, tb in open_items)
    closing = "".join(f'<tr><td class="ck">{hand("✓") if filled else ""}</td><td>{t}</td><td></td><td class="in">{hand("JL") if filled else ""}</td></tr>' for t in close_items)
    top = f"""<div class="meta"><div><label>Date</label>{hand('Wed 2 Dec 2026') if filled else ''}</div><div><label>Opened by</label>{hand('A. Kowalska') if filled else ''}</div><div><label>Time</label>{hand('07:10') if filled else ''}</div></div>"""
    issues = hand("Fridge 2 at 9.1°C, door had not shut overnight. Milk and cheese moved to Fridge 1, engineer called. See corrective actions.") if filled else ""
    body = f"""{top}<table class="list"><tr><th></th><th>At opening</th><th>Reading</th><th>Initials</th></tr>{groups}
      <tr class="grp"><td colspan="4">At closing</td></tr>{closing}</table>
      <div class="field box-area"><label>Problems found and what you did</label>{issues}{lines(2)}</div>"""
    return page("Opening and closing checks", body, filled=filled)


def temp_log(filled):
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    units = ["Fridge 1", "Fridge 2", "Freezer"]
    data = {"Fridge 1": ["3.8/4.1", "3.6/4.0", "4.0/4.4", "3.9/4.2", "4.1/4.5", "3.7/4.0", "3.5/3.9"],
            "Fridge 2": ["4.2/4.6", "4.0/4.3", "9.1/4.4", "4.1/4.3", "4.3/4.7", "4.0/4.2", "3.9/4.1"],
            "Freezer": ["−19/−18", "−20/−19", "−19/−19", "−20/−18", "−19/−18", "−19/−19", "−20/−19"]}
    head = "<tr><th>Unit</th>" + "".join(f'<th colspan="2">{d}</th>' for d in days) + "</tr>"
    sub = "<tr class='sub'><th></th>" + "<th>AM</th><th>PM</th>" * 7 + "</tr>"
    rows = ""
    for u in units:
        cells = ""
        for i in range(7):
            am, pm = data[u][i].split("/") if filled else ("", "")
            warn = ' class="warn"' if filled and am.startswith("9") else ""
            cells += f"<td{warn}>{hand(am) if am else ''}</td><td>{hand(pm) if pm else ''}</td>"
        rows += f"<tr><td class='u'>{u}</td>{cells}</tr>"
    cook_rows = [("Mon", "Chicken thighs", "11:20", "79", "AK"), ("Mon", "Beef chilli", "11:45", "82", "AK"), ("Tue", "Chicken thighs", "11:15", "77", "JL"),
                 ("Wed", "Burgers", "12:05", "76", "JL"), ("Thu", "Chicken thighs", "11:30", "78", "AK")] if filled else []
    cook_rows = pad(cook_rows, 7, 5)
    cook = "".join(f"<tr><td>{hand(a)}</td><td>{hand(b)}</td><td>{hand(c)}</td><td>{hand(d + ('°C' if d else ''))}</td><td>{hand(e)}</td></tr>" for a, b, c, d, e in cook_rows)
    hold_rows = [("Mon", "Soup of the day", "12:00", "71", "14:00", "68", "AK"), ("Tue", "Beef chilli", "12:00", "74", "14:00", "66", "JL"),
                 ("Wed", "Soup of the day", "12:00", "70", "14:00", "61", "JL")] if filled else []
    hold_rows = pad(hold_rows, 6, 7)
    hold = "".join(f"<tr><td>{hand(a)}</td><td>{hand(b)}</td><td>{hand(c)}</td><td>{hand(d + ('°C' if d else ''))}</td><td>{hand(e)}</td><td{' class=warn' if f=='61' else ''}>{hand(f + ('°C' if f else ''))}</td><td>{hand(g)}</td></tr>" for a, b, c, d, e, f, g in hold_rows)
    cool_rows = pad([("Mon", "Beef chilli", "15:00", "16:20", "6", "AK")] if filled else [], 4, 6)
    cool = "".join(f"<tr><td>{hand(a)}</td><td>{hand(b)}</td><td>{hand(c)}</td><td>{hand(d)}</td><td>{hand(e + ('°C' if e else ''))}</td><td>{hand(f)}</td></tr>" for a, b, c, d, e, f in cool_rows)
    probe = hand("Mon 30 Nov: boiling water 99.6°C, iced water 0.3°C. OK. AK") if filled else ""
    top = f"""<div class="meta"><div><label>Week starting</label>{hand('Mon 30 Nov 2026') if filled else ''}</div><div><label>Business</label>{hand(CAFE) if filled else ''}</div></div>"""
    body = f"""{top}<h2 class="sec">Fridges and freezer, at opening and at closing</h2><table class="grid">{head}{sub}{rows}</table>
      <div class="three">
      <div><h2 class="sec">Cooking: 75°C for 30 s</h2><table class="grid small"><tr><th>Day</th><th>Food</th><th>Time</th><th>Core</th><th>By</th></tr>{cook}</table></div>
      <div><h2 class="sec">Hot holding: 63°C or above</h2><table class="grid small"><tr><th>Day</th><th>Food</th><th>Out</th><th>°C</th><th>Check</th><th>°C</th><th>By</th></tr>{hold}</table>
      <p class="small">{hand('Wed soup at 61°C at 14:00: reheated to 78°C, back out. JL') if filled else ''}</p></div></div>
      <div class="two"><div><h2 class="sec">Cooling: below 8°C within 90 minutes</h2><table class="grid small"><tr><th>Day</th><th>Food</th><th>Off heat</th><th>Probed</th><th>°C</th><th>By</th></tr>{cool}</table></div>
      <div class="field box-area"><label>Probe check (boiling water 99 to 101°C, iced water −1 to 1°C)</label>{probe}{lines(1)}</div></div>"""
    return page("Temperature log", body, filled=filled)


def cleaning(filled):
    tasks = [("Work surfaces", "After each task", "Clean, then disinfect"), ("Chopping boards and knives", "After each use", "Dishwasher, hot cycle"),
             ("Handwash basin", "Daily", "Clean, refill soap and towels"), ("Fridge handles and seals", "Daily", "Disinfect"),
             ("Floors", "Daily", "Sweep and mop"), ("Bins", "Daily", "Empty, wipe lids"), ("Fridges inside", "Weekly", "Empty, clean, disinfect"),
             ("Microwave and oven", "Weekly", "Degreaser"), ("Extractor filters", "Weekly", "Soak in degreaser"), ("Freezer", "Monthly", "Defrost and clean"),
             ("", "", ""), ("", "", ""), ("", "", "")]
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    weekly_done = {"Fridges inside": "Thu", "Microwave and oven": "Fri", "Extractor filters": "Fri"}
    rows = ""
    for t, freq, how in tasks:
        cells = ""
        for d in days:
            v = ""
            if filled:
                if not t: pass
                elif freq in ("After each task", "After each use", "Daily"): v = "AK" if d in ("Mon", "Wed", "Fri", "Sun") else "JL"
                elif weekly_done.get(t) == d: v = "JL"
            cells += f"<td>{hand(v) if v else ''}</td>"
        rows += f"<tr><td class='u'>{t}</td><td>{freq}</td><td>{how}</td>{cells}</tr>"
    head = "<tr><th>What</th><th>How often</th><th>How</th>" + "".join(f"<th>{d}</th>" for d in days) + "</tr>"
    top = f"""<div class="meta"><div><label>Week starting</label>{hand('Mon 30 Nov 2026') if filled else ''}</div><div><label>Business</label>{hand(CAFE) if filled else ''}</div></div>"""
    notes = hand("Freezer defrost booked for Mon 4 Jan. New degreaser from Fri, same contact time (5 min).") if filled else ""
    body = f"""{top}<table class="grid clean">{head}{rows}</table>
      <p class="small">Initial each task when it is done. Disinfectants should meet BS EN 1276 or BS EN 13697: follow the contact time on the label.</p>
      <div class="field box-area"><label>Notes</label>{notes}{lines(2)}</div>"""
    return page("Cleaning schedule", body, filled=filled)


def delivery(filled):
    data = [("30 Nov", "Green Lane Foods", "07:40", "4.1", "✓", "✓", "", "AK"), ("30 Nov", "Meadow Dairy", "08:05", "3.6", "✓", "✓", "", "AK"),
            ("2 Dec", "Green Lane Foods", "07:35", "9.4", "✓", "✓", "Rejected: chicken at 9.4°C. Driver took it back, credit note asked for.", "JL"),
            ("3 Dec", "Harbour Fish", "09:10", "2.2", "✓", "✓", "", "JL"), ("3 Dec", "Meadow Dairy", "08:00", "3.9", "✓", "✓", "", "AK")] if filled else []
    data = pad(data, 15, 8)
    rows = "".join(f"<tr><td>{hand(a)}</td><td>{hand(b)}</td><td>{hand(c)}</td><td{' class=warn' if d.startswith('9') else ''}>{hand(d + ('°C' if d else ''))}</td><td>{hand(e)}</td><td>{hand(f)}</td><td class='wide'>{hand(g)}</td><td>{hand(h)}</td></tr>" for a, b, c, d, e, f, g, h in data)
    head = "<tr><th>Date</th><th>Supplier</th><th>Time</th><th>Chilled °C</th><th>Packaging</th><th>In date</th><th>Refused, and why</th><th>By</th></tr>"
    sup = pad([("Green Lane Foods", "Orders line", "Mon, Wed, Fri", "Meat, veg"), ("Meadow Dairy", "Orders line", "Mon, Thu", "Milk, cheese, eggs"), ("Harbour Fish", "Orders line", "Thu", "Fresh fish")] if filled else [], 5, 4)
    srows = "".join(f"<tr><td>{hand(a)}</td><td>{hand(b)}</td><td>{hand(c)}</td><td>{hand(d)}</td></tr>" for a, b, c, d in sup)
    body = f"""<table class="grid">{head}{rows}</table>
      <div class="note"><b>Refuse a delivery when</b> chilled food is above 8°C, frozen food is above −18°C or has thawed, packaging is torn or the date has passed. Write it down and tell the supplier.</div>
      <h2 class="sec">Your suppliers</h2><table class="grid small"><tr><th>Supplier</th><th>Contact</th><th>Delivers</th><th>What</th></tr>{srows}</table>"""
    return page("Delivery checks", body, filled=filled)


def fixes(filled):
    data = [("Wed 2 Dec", "Fridge 2 at 9.1°C at opening, door had not shut overnight.", "Milk and cheese moved to Fridge 1. Seal checked, engineer called, door shut. 4.4°C by 08:00.", "Engineer replaced seal Thu 3 Dec.", "AK", "SM"),
            ("Wed 2 Dec", "Chicken delivered at 9.4°C.", "Refused at the door, driver took it back.", "Rang Green Lane Foods, credit note received.", "JL", "SM"),
            ("Wed 2 Dec", "Soup in the bain-marie at 61°C at 14:00.", "Reheated to 78°C and put back out.", "Lid kept on between servings.", "JL", "SM")] if filled else []
    data = pad(data, 11, 6)
    rows = "".join(f"<tr><td>{hand(a)}</td><td>{hand(b)}</td><td>{hand(c)}</td><td>{hand(d)}</td><td>{hand(e)}</td><td>{hand(f)}</td></tr>" for a, b, c, d, e, f in data)
    head = "<tr><th>Date</th><th>What went wrong</th><th>What we did straight away</th><th>What stops it happening again</th><th>By</th><th>Checked</th></tr>"
    body = f'<table class="grid tall">{head}{rows}</table>'
    return page("Corrective actions", body, "Every time a check fails, write it here: what happened, what you did, and what changes.", filled=filled)


def allergens(filled):
    dishes = [("Full English breakfast", ["Cereals with gluten", "Eggs", "Milk", "Sulphites"]),
              ("Avocado on sourdough", ["Cereals with gluten", "Sesame"]),
              ("Chicken Caesar salad", ["Cereals with gluten", "Eggs", "Fish", "Milk", "Mustard"]),
              ("Tomato soup and roll", ["Celery", "Cereals with gluten", "Milk"]),
              ("Fish finger sandwich", ["Cereals with gluten", "Eggs", "Fish", "Mustard"]),
              ("Carrot cake", ["Cereals with gluten", "Eggs", "Milk", "Tree nuts"]),
              ("Flat white", ["Milk"]), ("Beef chilli and rice", ["Celery"])] if filled else []
    dishes = list(dishes) + [("", [])] * max(0, 14 - len(dishes))
    head = '<tr><th class="dish">Dish</th>' + "".join(f'<th class="rot"><span>{a}</span></th>' for a in ALLERGENS) + "</tr>"
    rows = "".join(f'<tr><td class="dish">{hand(d)}</td>' + "".join(f"<td>{hand('✓') if a in al else ''}</td>" for a in ALLERGENS) + "</tr>" for d, al in dishes)
    top = f"""<div class="meta"><div><label>Business</label>{hand(CAFE) if filled else ''}</div><div><label>Checked against recipes and labels on</label>{hand('1 Dec 2026, S. Mehta') if filled else ''}</div></div>"""
    body = f"""{top}<table class="grid matrix">{head}{rows}</table>
      <p class="small">Tick every allergen in the dish, including sauces, dressings and garnishes. Check it again whenever a recipe or a supplier changes.{' This example is invented: work from your own recipes and the labels of what you buy.' if filled else ''}</p>"""
    return page("Allergen matrix", body, filled=filled)


def review():
    qs = ["Has the menu changed? Is every new dish in the plan and the allergen matrix?", "New supplier, new equipment or a new member of staff?",
          "Did any check fail more than once? What changed because of it?", "Are all the records for the last four weeks filled in and signed?",
          "Has the probe been checked?", "Does everyone on the team know what to do when a fridge is too warm?"]
    rows = "".join(f'<tr><td>{q}</td><td class="yn"><span class="box"></span> Yes <span class="box"></span> No</td><td></td></tr>' for q in qs)
    body = f"""<table class="grid tall review"><tr><th>Question</th><th>Answer</th><th>What we changed</th></tr>{rows}</table>
      <div class="sign"><div><label>Reviewed by</label></div><div><label>Date</label></div><div><label>Next review</label></div></div>"""
    return page("Four-weekly review", body, "Sit down for ten minutes every four weeks. If the answer to any question means a change, change the plan first.")


def closing():
    PAGES.append(("Closing", len(PAGES) + 1))
    return f"""<section class="page closing"><img class="cv-wm" src="../../assets/blueroll-wordmark.svg" alt="Blueroll">
      <div class="cl-mid">{img('fridge', 'cl-img')}{img('cooking', 'cl-img')}{img('cleaning', 'cl-img')}</div>
      <h1 class="cl-title">The same records,<br>on your team’s phones.</h1>
      <p class="cv-sub">Blueroll turns this pack into checks your team ticks off on their phones. Temperatures, cleaning, deliveries and allergens, with the report an EHO asks for ready in one tap.</p>
      <p class="cl-cta"><b>14 days free.</b> Send us photos of your paper sheets and we set it up for you.<br>blueroll.app</p></section>"""


# ---------------------------------------------------------------------------------------------------------- build
REF = {"opening": 9, "temp": 11, "clean": 13, "delivery": 15, "fix": 17, "allergen": 19, "plan": 6, "review": 21}

CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&family=Caveat:wght@500;600&display=block');
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body { font-family: 'Geist', -apple-system, 'Segoe UI', Roboto, Arial, sans-serif; color: #16181d; font-size: 8.6pt; line-height: 1.42; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 210mm; height: 297mm; padding: 15mm 15mm 16mm; position: relative; overflow: hidden; page-break-after: always; break-after: page; background: #fff; display: flex; flex-direction: column; }
.ph-head { display: flex; justify-content: space-between; align-items: flex-end; border-bottom: .5mm solid #16181d; padding-bottom: 3mm; }
.ph-title { display: flex; align-items: center; gap: 3mm; }
.ph-head h1 { font-size: 21pt; font-weight: 800; letter-spacing: -.035em; margin: 0; line-height: 1; }
.wm { height: 4.4mm; }
.pill { background: #e6f4ec; color: #1f7a52; font-weight: 700; font-size: 7.5pt; border-radius: 99px; padding: 1mm 2.6mm; }
.lead { font-size: 9.6pt; color: #41464d; margin: 3.5mm 0 0; max-width: 150mm; }
.example { font-size: 8pt; color: #6a716b; margin: 2mm 0 0; }
.body { flex: 1; padding-top: 5mm; display: flex; flex-direction: column; gap: 4.5mm; }
.pf { position: absolute; left: 15mm; right: 15mm; bottom: 8mm; display: flex; justify-content: space-between; font-size: 7pt; color: #8a908c; border-top: .25mm solid #e3e6e4; padding-top: 2mm; }
.hand { font-family: 'Caveat', cursive; font-size: 12.5pt; font-weight: 600; color: #23439b; line-height: 1; }
.nw { white-space: nowrap; }
p, dd, li, td, .note { text-wrap: pretty; }
h1, h2, h3, .tc-v { text-wrap: balance; }
table, .tc-v, .hand, .q-n { font-variant-numeric: tabular-nums; }
.ph { display: inline-block; background: repeating-linear-gradient(45deg, #eef3ef 0 2mm, #fff 2mm 4mm); border-radius: 2mm; }
.sec { font-size: 10pt; font-weight: 700; color: #1f7a52; margin: 0 0 2mm; letter-spacing: -.01em; }
.small { font-size: 7.6pt; color: #6a716b; margin: 0; }
.note { background: #eef6f1; border-radius: 2.5mm; padding: 3mm 4mm; font-size: 8.4pt; }
.note b { color: #1f7a52; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 7mm; }
.three { display: grid; grid-template-columns: 1fr 1.25fr; gap: 6mm; }
.field label, .meta label, .sign label { display: block; font-size: 7.4pt; font-weight: 600; color: #6a716b; margin-bottom: 1mm; }
.wl { border-bottom: .25mm solid #c9cfcb; height: 7mm; }
.box { display: inline-block; width: 3.4mm; height: 3.4mm; border: .3mm solid #16181d; border-radius: .7mm; vertical-align: -0.6mm; margin-right: 1.6mm; }
.box-area { border: .25mm solid #d5dbd7; border-radius: 2.5mm; padding: 3mm 4mm; }
.meta { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6mm; }
.meta > div { border-bottom: .25mm solid #c9cfcb; padding-bottom: 1.4mm; min-height: 9mm; }
/* cover */
.cover, .closing { background: #f6f5f0; padding: 17mm 17mm 15mm; }
.cv-wm { height: 6mm; align-self: flex-start; }
.cv-title { font-size: 64pt; font-weight: 800; letter-spacing: -.05em; line-height: .92; margin: 34mm 0 0; }
.cv-sub { font-size: 13.5pt; color: #41464d; max-width: 135mm; margin: 8mm 0 0; line-height: 1.38; }
.cv-flow { list-style: none; margin: auto 0 0; padding: 0; display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); column-gap: 2mm; position: relative; }
.cv-flow::after { content: ''; position: absolute; left: 11mm; right: 11mm; top: 41mm; border-top: .35mm solid #11523a; opacity: .35; }
.cv-flow li { display: flex; flex-direction: column; align-items: center; text-align: center; }
.cv-pic { height: 33mm; width: 100%; display: flex; align-items: flex-end; justify-content: center; }
.cv-pic img, .cv-pic .ph { width: 100%; height: auto; aspect-ratio: 4 / 3; object-fit: contain; }
.cv-n { margin-top: 5mm; width: 6mm; height: 6mm; border-radius: 50%; background: #11523a; color: #fff; font-weight: 700; font-size: 7.5pt; display: flex; align-items: center; justify-content: center; position: relative; z-index: 1; }
.cv-name { margin-top: 2mm; font-size: 7.8pt; font-weight: 600; line-height: 1.2; }
.cv-foot { margin-top: 26mm; display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8mm; border-top: .35mm solid #16181d; padding-top: 4mm; font-size: 8.4pt; color: #41464d; }
.cv-foot b { color: #16181d; font-size: 8.6pt; }
.cv-foot p { margin: 1.5mm 0 0; line-height: 1.55; }
/* how to */
.steps3 { margin: 0; padding-left: 5mm; display: flex; flex-direction: column; gap: 4mm; font-size: 9.4pt; }
.steps3 b { display: block; font-size: 10pt; }
.toc h2 { font-size: 10pt; margin: 0 0 2mm; }
.toc ol { list-style: none; margin: 0; padding: 0; }
.toc li { display: flex; gap: 2mm; font-size: 8.8pt; padding: 1.15mm 0; }
.toc .dots { flex: 1; border-bottom: .3mm dotted #b9c0bb; margin-bottom: 1mm; }
/* quick ref */
.tgrid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 3.5mm; }
.tcard { border: .25mm solid #d5dbd7; border-radius: 3mm; padding: 4mm 5mm 4.5mm; }
.two.tight { gap: 3.5mm; }
.nums td { height: 9mm; } .nums th:first-child { width: 58mm; }
.when td { height: 8mm; } .when th:last-child, .when td:last-child { width: 14mm; }
.team td { height: 8.5mm; text-align: left; }
table.when th, table.nums th, table.team th, table.review th { text-align: left; } table.when th:last-child { text-align: center; }
table.review th:nth-child(1) { width: 50%; } table.review th:nth-child(2) { width: 19mm; }
.team th:nth-child(1) { width: 42mm; } .team th:nth-child(2) { width: 32mm; }
.field + .field { margin-top: 5mm; }
.tc-top { display: flex; justify-content: space-between; align-items: flex-start; height: 13mm; }
.tc-k { font-weight: 700; font-size: 9pt; }
.tc-img { width: 17mm; height: 12.75mm; object-fit: contain; }
.tc-v { font-size: 27pt; font-weight: 800; letter-spacing: -.045em; line-height: 1.05; color: #1f7a52; margin-top: 1.5mm; }
.tcard p { margin: 1.5mm 0 0; font-size: 8.6pt; color: #41464d; }
.algrid { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(7, 1fr); gap: 2mm; }
.algrid li { border: .25mm solid #d5dbd7; border-radius: 2mm; padding: 2.2mm 1mm; text-align: center; font-size: 7.6pt; font-weight: 600; }
/* plan */
.ticks { list-style: none; margin: 0; padding: 0; display: grid; gap: 2mm; }
.flow { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(4, 1fr); gap: 3mm; }
.flow li { border: .25mm solid #d5dbd7; border-radius: 3mm; padding: 2.5mm; display: flex; flex-direction: column; gap: 1.5mm; }
.fl-img { width: 100%; height: 18mm; object-fit: contain; }
.flow b { display: block; font-size: 8.6pt; margin-bottom: 1.2mm; }
table { border-collapse: collapse; width: 100%; }
th { background: #eef3ef; font-size: 7.2pt; font-weight: 700; text-align: left; padding: 1.6mm 1.8mm; border: .25mm solid #cfd6d1; vertical-align: bottom; }
td { border: .25mm solid #cfd6d1; padding: 1.2mm 1.8mm; vertical-align: middle; }
.chart { table-layout: fixed; }
.chart .c-st { width: 27mm; } .chart .c-w { width: 30mm; } .chart .c-l { width: 40mm; } .chart .c-c { width: 32mm; } .chart .c-f { width: 32mm; } .chart .c-r { width: 19mm; }
.chart td { height: 29.5mm; vertical-align: top; padding: 1.6mm 1.8mm; }
.chart td.st { vertical-align: middle; text-align: center; font-size: 8pt; line-height: 1.25; }
.st-img { display: block; width: 22mm; height: 16mm; object-fit: contain; object-position: center; margin: 0 auto 1.6mm; }
.chart.filled .hand { font-size: 10.6pt; line-height: 1.08; display: block; }
.chart .lim { display: block; margin-bottom: 1.2mm; text-decoration: underline; text-decoration-thickness: .25mm; text-underline-offset: .45mm; }
.fv { min-height: 0; } .fv .hand { display: block; margin-bottom: -5.6mm; position: relative; top: 1.4mm; }
.box { position: relative; } .box .tk { position: absolute; left: -.3mm; top: -1.5mm; width: 4.6mm; height: 4.6mm; overflow: visible; fill: none; stroke: #23439b; stroke-width: 1.25; stroke-linecap: round; stroke-linejoin: round; }
.sign { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6mm; margin-top: auto; }
.sign > div { border-bottom: .25mm solid #16181d; min-height: 12mm; padding-bottom: 1.5mm; }
/* eho */
.qlist { list-style: none; margin: 0; padding: 0; }
.qlist li { display: grid; grid-template-columns: 9mm 1fr 62mm; gap: 3mm; padding: 3.6mm 0; border-bottom: .25mm solid #e3e6e4; align-items: baseline; }
.q-n { font-weight: 800; color: #1f7a52; font-size: 11pt; }
.q { font-weight: 600; font-size: 9.6pt; }
.q-a { font-size: 8pt; color: #1f7a52; font-weight: 600; text-align: right; }
/* records */
.list .grp td { background: #f6f7f6; font-weight: 700; color: #1f7a52; font-size: 8pt; }
.list td { height: 7.4mm; }
.list .ck { width: 9mm; text-align: center; }
.list .tv { width: 26mm; }
.list .in { width: 20mm; }
.grid td { height: 7.5mm; text-align: center; }
.grid td.u, .grid td.dish, .grid td.wide { text-align: left; }
.grid .sub th { text-align: center; font-weight: 600; color: #6a716b; }
.grid th { text-align: center; }
.grid.small td { height: 7mm; }
.grid.tall td { height: 19mm; text-align: left; vertical-align: top; }
.grid.review td { height: 29mm; }
.yn { white-space: nowrap; font-size: 8pt; }
.warn { background: #fdecea; }
.clean td { height: 8.6mm; }
.clean td:nth-child(2), .clean td:nth-child(3) { text-align: left; font-size: 7.6pt; color: #41464d; }
.matrix th.rot { height: 34mm; vertical-align: bottom; padding: 1mm 0; width: 8.6mm; }
.matrix th.rot span { display: inline-block; writing-mode: vertical-rl; transform: rotate(180deg); white-space: nowrap; font-size: 7.4pt; }
.matrix td { height: 10mm; }
.matrix th.dish { width: 48mm; text-align: left; }
/* closing */
.cl-mid { display: flex; justify-content: space-between; gap: 6mm; margin-top: 30mm; }
.cl-img { width: 54mm; height: 44mm; object-fit: contain; }
.cl-title { font-size: 38pt; font-weight: 800; letter-spacing: -.045em; line-height: 1.02; margin: 26mm 0 0; }
.cl-cta { margin-top: auto; font-size: 11pt; border-top: .35mm solid #16181d; padding-top: 4mm; }
"""


TOC = [("Quick reference", 3), ("Your HACCP plan: your business", 4), ("Your HACCP plan: the seven steps", 6),
       ("What the EHO will ask", 8), ("Opening and closing checks", 9), ("Temperature log", 11),
       ("Cleaning schedule", 13), ("Delivery checks", 15), ("Corrective actions", 17), ("Allergen matrix", 19), ("Four-weekly review", 21)]


def build_html():
    PAGES.clear()
    parts = [cover(), how_to(TOC), quick_ref(), plan_about(), plan_about(True), plan_chart(), plan_chart(True),
             eho(), checks(False), checks(True), temp_log(False), temp_log(True), cleaning(False), cleaning(True),
             delivery(False), delivery(True), fixes(False), fixes(True), allergens(False), allergens(True), review(), closing()]
    got = {t: n for t, n in PAGES}
    for t, n in TOC:
        assert t in got and min(m for s, m in PAGES if s == t) == n, (t, n, got.get(t))
    doc = typo(f"""<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><title>HACCP plan template | Blueroll</title>
      <meta name="author" content="Blueroll"><style>{CSS}</style></head><body>{''.join(parts)}</body></html>""")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "pack.html").write_text(doc, encoding="utf-8")
    return len(parts)


def copy_engravings():
    IMG.mkdir(parents=True, exist_ok=True)
    web = ROOT / "uploads" / "haccp"
    web.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    def trim(im):
        """Cut the empty margin around the drawing so every scene fills its slot, keep a little air."""
        box = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
        if not box: return im
        l, t, r, b = box; pad = int(.04 * max(r - l, b - t))
        return im.crop((max(0, l - pad), max(0, t - pad), min(im.width, r + pad), min(im.height, b + pad)))
    for _, eng, _, _ in STEPS:
        p = ENGRAVINGS / "print" / f"{eng}.png"
        if not p.exists(): continue
        im = trim(Image.open(p).convert("RGBA"))
        pr = im.copy(); pr.thumbnail((1000, 1000), Image.LANCZOS)  # about 300 dpi at the largest slot, keeps the PDF small
        pr.save(IMG / f"{eng}.png", optimize=True)
        w = im.copy(); w.thumbnail((600, 450), Image.LANCZOS)
        w.save(web / f"{eng}.webp", "WEBP", quality=78, method=6)


def print_pdf():
    pdf = ROOT / "blueroll-haccp-template.pdf"
    tmp = OUT / "pack.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=15000",
                    "--run-all-compositor-stages-before-draw", f"--print-to-pdf={tmp}", (OUT / "pack.html").as_uri()],
                   check=True, capture_output=True)
    # smaller file, our own metadata (no personal names), then into place
    gs = shutil.which("gs")
    if gs:
        subprocess.run([gs, "-q", "-o", str(pdf), "-sDEVICE=pdfwrite", "-dPDFSETTINGS=/printer", "-dDetectDuplicateImages=true", "-sColorConversionStrategy=RGB",
                        "-c", "[ /Title (HACCP plan template) /Author (Blueroll) /Subject (Free HACCP plan template for UK kitchens) /Creator (blueroll.app) /DOCINFO pdfmark",
                        "-f", str(tmp)], check=True)
    else:
        shutil.copy2(tmp, pdf)
    return pdf


def previews(pdf):
    out = ROOT / "uploads" / "haccp"
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("page-*"): f.unlink()
    subprocess.run(["pdftoppm", "-r", "110", "-png", str(pdf), str(out / "page")], check=True)
    from PIL import Image
    for p in sorted(out.glob("page-*.png")):
        Image.open(p).convert("RGB").save(p.with_suffix(".webp"), "WEBP", quality=82, method=6)
        p.unlink()


if __name__ == "__main__":
    copy_engravings()
    n = build_html()
    print("pages:", n)
    if "--html" not in sys.argv:
        pdf = print_pdf()
        previews(pdf)
        print("pdf:", pdf, os.path.getsize(pdf) // 1024, "KB")
