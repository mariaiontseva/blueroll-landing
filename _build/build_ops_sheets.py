#!/usr/bin/env python3
"""The six printable sheets behind the operations articles, UK, A4, and their previews.

    blueroll-restaurant-opening-checklist.pdf   30 opening checks; what to do when one fails
    blueroll-staff-onboarding-checklist.pdf     kitchen; front of house
    blueroll-chef-onboarding-plan.pdf           14 days; the day 14 sign-off
    blueroll-foh-kitchen-briefing-sheet.pdf     one page
    blueroll-menu-launch-checklist.pdf          one page
    blueroll-menu-refresh-tracker.pdf           tag every dish; specials and review
    uploads/<stem>-N.png                        previews, shown on the articles

No price in the files: a saved PDF outlives a price. The limits are the Food Standards Agency's (Safer Food, Better
Business). The look comes from build_cleaning_pdfs.py. Run from the repo root:

    python3 _build/build_ops_sheets.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cleaning_pdfs as P  # noqa: E402

CSS = """
.duo { flex: 1 1 auto; min-height: 0; display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; margin-top: 4.2mm; }
.duo .grow { margin-top: 0; height: 100%; }
td.wrap { line-height: 1.3; padding-top: 1mm; padding-bottom: 1mm; }
td.do { font-size: 8.8pt; line-height: 1.3; padding-top: 1mm; padding-bottom: 1mm; }
.box { display: inline-block; width: 3.6mm; height: 3.6mm; border: 1px solid #5d6a64; border-radius: .7mm; vertical-align: -.5mm; margin-right: 1.4mm; }
.line1 { font-size: 9pt; margin: 4mm 0 0; flex: none; }
.say { border-left: 1mm solid #11523a; background: #eff6f2; padding: 2mm 3mm; font-size: 9.4pt; line-height: 1.4; margin-top: 2mm; }
.rules { flex: none; display: flex; flex-direction: column; gap: 5.5mm; margin-top: 6mm; }
.rules h2 { margin: 0; font-size: 12pt; color: #11523a; }
.rules p { margin: 1mm 0 0; font-size: 9.4pt; line-height: 1.42; color: #2e333a; }
.opts { display: flex; gap: 8mm; margin-top: 2.2mm; font-size: 9.2pt; }
.ask { display: flex; flex-direction: column; flex: 1 1 auto; justify-content: space-between; margin-top: 5mm; }
.cards { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; margin-top: 5mm; flex: none; }
.card { border: 1.2px solid #11523a; }
.card > b { display: block; background: #d9e9e0; color: #0a3d2c; padding: 2mm 3mm; border-bottom: 1.2px solid #11523a; font-size: 10pt; }
.card .f { display: flex; justify-content: space-between; align-items: flex-end; height: 10mm; margin: 0 3mm; border-bottom: 1px solid #b5c3bb; padding-bottom: 1mm; font-size: 8.6pt; color: #454b53; }
.card .o { display: flex; gap: 6mm; padding: 3.4mm 3mm; font-size: 8.8pt; }
"""


def sections(groups, cols, widths, size=""):
    """One table: groups = [(heading, [row, ...])], a row is the list of its cells' HTML (short rows end in blank cells)."""
    n = len(cols)
    heads = "".join(f'<th{" class=v" if i else ""} style="width:{w}%">{c}</th>' for i, (c, w) in enumerate(zip(cols, widths)))
    body = ""
    for title, rows in groups:
        if title:
            body += f'<tr class="sec"><td colspan="{n}">{title}</td></tr>'
        for row in rows:
            row = [row] if isinstance(row, str) else list(row)
            row += [""] * (n - len(row))
            body += ('<tr class="w">' + f'<td class="item wrap">{row[0]}</td>'
                     + "".join(f'<td class="do v">{c}</td>' for c in row[1:]) + '</tr>')
    return f'<table{size}><thead><tr>{heads}</tr></thead><tbody>{body}</tbody></table>'


def build(pages, pdf, stem, title):
    out = P.ROOT / pdf
    P.render(pages, "A4", "210mm", "297mm", out, title, extra_css=CSS)
    P.previews(out, stem)


# ------------------------------------------------------------ opening checklist

OPENING = [
    ("1. Temperatures", ["Fridges and chilled displays at 8&deg;C or below (aim for 5&deg;C)", "Freezers at &minus;18&deg;C or below",
                         "Hot holding on and reaching 63&deg;C before food goes in", "Dishwasher hot and rinsing properly",
                         "Hot water at every sink and handwash basin"]),
    ("2. Cleanliness", ["Floors clear, no spills", "Work surfaces clean and disinfected", "Bins emptied, new bags, lids on",
                        "No sign of pests in any area", "Customer toilets: soap, towels, bin", "Tables and bar wiped"]),
    ("3. Deliveries", ["Nothing left outside overnight", "Chilled at 8&deg;C or below, frozen hard", "Packaging whole, no leaks",
                       "Use-by dates checked, short dates first", "Delivery notes filed"]),
    ("4. Allergens and menu", ["Any dish, recipe or supplier change noted", "Allergen matrix matches today&rsquo;s menu",
                               "Front of house know where to find it", "Printed and delivery menus match the kitchen",
                               "Labels right on food packed for sale"]),
    ("5. Staff", ["Clean work clothes, hair tied back, no jewellery", "Cuts covered with a blue waterproof plaster",
                  "No vomiting or diarrhoea in the last 48 hours", "New starters have had their food safety induction",
                  "Everyone signed in"]),
    ("6. Sign-off", ["Diary signed: checks done", "Anything that failed is written down, with the time",
                     "Dishes you cannot serve safely are off the menu", "Doors open"]),
]

FAILS = [
    ("Temperatures", [
        ("Fridge", "8&deg;C or below", "Move the food to a fridge that works. If you do not know how long it was warm, throw it away."),
        ("Freezer", "&minus;18&deg;C or below", "Frozen hard: move it to another freezer. Started to thaw: defrost in the fridge and cook it, or throw it away."),
        ("Hot holding", "63&deg;C or above", "Reheat until steaming hot and put it back, once only. If you cannot, chill it safely or throw it away."),
        ("Probe", "&minus;1 to 1&deg;C in iced water, 99 to 101&deg;C in boiling water", "Do not use it. Replace it or have it repaired.")]),
    ("Deliveries", [
        ("Chilled food", "8&deg;C or below", "Refuse it and tell the supplier."),
        ("Frozen food", "Frozen hard", "Refuse it if it has started to thaw."),
        ("Packaging and dates", "Whole, in date", "Refuse anything torn, leaking or past its use-by date.")]),
    ("Kitchen", [
        ("Pests", "No droppings, marks or damage", "Throw away any food they touched, clean and disinfect, call pest control."),
        ("Hot water", "Runs at every basin", "Fix it before food prep starts.")]),
    ("Staff and allergens", [
        ("Vomiting or diarrhoea", "None for 48 hours", "Send them home. They come back 48 hours after it stops."),
        ("Cuts and sores", "Covered", "Blue waterproof plaster. If it cannot be covered, no food handling."),
        ("Labels on packed food", "Full ingredients, allergens in bold", "Take it off sale until the label is right.")]),
]


def opening():
    half = lambda g: '<div class="grow">' + sections(g, ["Check", "Done", "Note"], (64, 14, 22)) + '</div>'  # noqa: E731
    first = P.page(
        P.head("Restaurant opening checklist", "Every day, before food prep starts. Tick when it is done; write the reading or the problem in the note."),
        P.fields(("Date", ""), ("Opened by", ""), ("Time", "")),
        f'<div class="duo">{half(OPENING[:3])}{half(OPENING[3:])}</div>',
        P.write("Problems and what you did", 2), P.fields(("Manager", ""), ("Signed", "")), P.foot("restaurant opening checklist"))
    second = P.page(
        P.head("When a check fails", "Put it right before you open, or take that food or area out of service. Write down what you did and when."),
        P.grow(sections(FAILS, ["Check", "What it should be", "If it is not"], (23, 27, 50))),
        '<p class="note">Limits from the Food Standards Agency&rsquo;s Safer Food, Better Business, for England, Wales and Northern Ireland. '
        'In Scotland use CookSafe; reheated food there must reach 82&deg;C.</p>', P.foot("restaurant opening checklist"))
    build([first, second], "blueroll-restaurant-opening-checklist.pdf", "opening-checklist-uk-page", "Restaurant opening checklist")


# ------------------------------------------------------------ staff onboarding

DAY1 = ["Right to work checked, contract signed, payroll details taken", "Uniform and locker; tour of the site, fire exits and first aid"]
KITCHEN = [
    ("Day 1", DAY1 + ["Handwashing, illness rules and cleaning shown", "Allergen rules: what they are, where the matrix is", "Mentor named for the first 14 days",
                      "3 hours watching the busiest section", "10 minutes at the end: questions, next shift"]),
    ("Day 3", ["A full service next to the mentor", "Top 5 dishes: method and allergens", "Chilling, reheating and hot holding shown", "Manager check-in mid-shift"]),
    ("End of week 1", ["Explains one recipe a day before service", "Finds recipes and allergens without asking", "Owns one daily checklist from start to finish", "30-minute review: what clicked, what has not"]),
    ("Day 14", ["3 shifts worked solo", "Temperature logs and cleaning done without reminders", "Review meeting: confirmed, or a plan for the next 2 weeks"]),
]
FOH = [
    ("Day 1", DAY1 + ["Handwashing, illness rules and cleaning shown", "Allergen question: &ldquo;Let me check with the kitchen&rdquo;", "Mentor named for the first 14 days",
                      "3 hours watching the mentor on the floor", "10 minutes at the end: questions, next shift"]),
    ("Day 3", ["A full service next to the mentor", "Top 10 dishes: what they are, what is in them", "Till training in a quiet hour", "Manager check-in mid-shift"]),
    ("End of week 1", ["One allergen question a day before service", "Finds allergens for any dish without asking", "A small section with the mentor on the floor", "30-minute review: what clicked, what has not"]),
    ("Day 14", ["Runs a full section", "Handles allergen questions and a complaint correctly", "Review meeting: confirmed, or a plan for the next 2 weeks"]),
]


def onboarding():
    def one(title, rows, lead):
        return P.page(P.head(title, lead), P.fields(("Name", ""), ("Start date", "")), P.fields(("Mentor", ""), ("Manager", "")),
                      P.grow(sections(rows, ["Step", "Done", "Date", "Initials"], (64, 10, 14, 12))),
                      P.write("What to work on next", 2), P.foot("staff onboarding checklist"))
    build([one("Kitchen staff onboarding", KITCHEN, "The first 14 days for a new chef or kitchen porter. One sheet per person; keep it with their training record."),
           one("Front of house onboarding", FOH, "The first 14 days for a new server. One sheet per person; keep it with their training record.")],
          "blueroll-staff-onboarding-checklist.pdf", "staff-onboarding-uk-page", "Restaurant staff onboarding checklist")


# ------------------------------------------------------------ chef onboarding plan

CHEF = [
    ("Days 1 to 3: the kitchen, safety and your top dishes", [
        "Walk every station, fridge and shelf: where things live, how they are labelled and rotated",
        "Hand over the recipe book: written, with weights, photos and allergens",
        "Food safety: cleaning schedule, temperature log, allergen matrix, chemicals",
        "Cook the top 3 dishes together: they cook, you correct", "Meet the team: names, sections, suppliers"]),
    ("Days 4 to 7: watch a service, then run prep", [
        "Days 4 and 5: two full services at the pass, no cooking, notes after",
        "Day 6: prep alone, checked at 9, at 11 and before service",
        "Day 7: one section in service with a senior chef on the pass"]),
    ("Days 8 to 10: solo on a section", [
        "Runs a full section; the senior chef stays on the pass and does not cook",
        "10 minutes every night: slow tickets, plates sent back, dishes they hesitated on"]),
    ("Days 11 to 14: their own special", [
        "Designs a special within your food cost, allergens and suppliers",
        "Costs it, writes the recipe, briefs the team, runs it", "Day 14: the sign-off talk on the next page"]),
]


def chef():
    first = P.page(P.head("14-day chef onboarding plan", "From the first shift to running a section alone. One sheet per new chef."),
                   P.fields(("Chef", ""), ("Start date", "")), P.grow(sections(CHEF, ["Step", "Done", "Date", "Initials"], (66, 9, 13, 12))),
                   '<p class="note"><b>Never fix it silently.</b> If a senior chef redoes a plate and says nothing, the same mistake comes back. '
                   'Show it, explain it, let them redo it.</p>', P.foot("chef onboarding plan"))
    ready = [("", ["Cooks every main-menu dish to your standard from the written recipe", "Runs prep for a full day: what, how much, in what order",
                   "Works the pass in a busy service without slowing tickets", "Knows the allergens in every dish and keeps the safety logs without reminders"])]
    second = P.page(P.head("Day 14 sign-off", "15 minutes, both ways. It is not a performance review: three honest answers each."),
                    P.fields(("Chef", ""), ("Date", "")),
                    '<div class="ask">' + "".join(P.write(q, 2) for q in (
                        "Ask: what is the hardest thing you have learned so far?", "Ask: what is still confusing, or where do you feel slow?",
                        "Ask: what do you want to own in the next 30 days?", "Tell: what gets handed over to you next",
                        "Tell: one strength, and one habit to change")) + '</div>',
                    '<h2>Ready to work without supervision?</h2>',
                    '<div style="flex:none;margin-top:2.5mm">' + sections(ready, ["By day 14", "Yes", "Not yet"], (76, 12, 12)) + '</div>',
                    P.fields(("Head chef", ""), ("Next review", "")), P.foot("chef onboarding plan"))
    build([first, second], "blueroll-chef-onboarding-plan.pdf", "chef-onboarding-uk-page", "14-day chef onboarding plan")


# ------------------------------------------------------------ front of house and kitchen

def briefing():
    dishes = [("", [("Lamb", "Pink", "&ldquo;We serve it pink. Is that all right for you?&rdquo;"), ("Steak, rare", "Cool in the middle", "Say it when they order"),
                    ("Tuna", "Pink in the middle", "It is not undercooked: check with the guest"), ("", "", ""), ("", "", ""), ("", "", "")])]
    box = '<span class="box"></span>'
    rules = [
        ("Allergens go on the ticket, always", "If it is not written on the ticket, the dish does not go out. No exceptions for regulars or a busy night.", ""),
        ("A dish runs out", "The kitchen tells the floor at once, not at the next ticket.",
         "&ldquo;The [dish] has sold out tonight. The kitchen recommends the [dish] instead.&rdquo;"),
        ("The kitchen is behind", "Pick one signal, so nobody has to shout across the pass.", "opts"),
        ("A guest wants a change", "Ask before you promise. A quick no is better than a yes the kitchen cannot keep.",
         "&ldquo;Let me check with the chef. I will be back in two minutes.&rdquo;")]
    html = ""
    for title, text, say in rules:
        more = (f'<div class="opts"><span>{box}Flag on the ticket rail</span><span>{box}Number on the pass</span><span>{box}Other: ____________________</span></div>'
                if say == "opts" else f'<div class="say">{say}</div>' if say else "")
        html += f'<div><h2>{title}</h2><p>{text}</p>{more}</div>'
    build([P.page(P.head("Front of house and kitchen", "One briefing sheet for both sides of the pass. New chefs and new servers read it on day one."),
                  P.fields(("Restaurant", ""), ("Updated", "")),
                  '<h2 style="font-size:12pt;color:#11523a;margin-top:5mm">Dishes to mention when the guest orders</h2>',
                  P.grow(sections(dishes, ["Dish", "How the kitchen serves it", "What the server says"], (22, 30, 48)), extend=True),
                  f'<div class="rules">{html}</div>', P.foot("front of house and kitchen briefing sheet"))],
          "blueroll-foh-kitchen-briefing-sheet.pdf", "foh-kitchen-briefing-uk-page", "Front of house and kitchen briefing sheet")


# ------------------------------------------------------------ menu launch

LAUNCH = [
    ("1. Write the recipe", ["Ingredients with weights, method, portion size", "Photo of the finished plate", "Cost per portion and price"]),
    ("2. Check the allergens", ["Every ingredient checked against its label", "Compound ingredients opened up: stocks, sauces, bread", "Shared fryers and boards thought through",
                                "Allergen matrix updated", "Vegetarian, vegan and gluten-free claims checked"]),
    ("3. Change the menu", ["Printed menu", "Website and delivery apps", "Till", "Old dish taken off everywhere"]),
    ("4. Brief the team", ["Kitchen cooked it once and tasted it", "Servers know what is in it and how to describe it", "Servers know which allergens it contains"]),
    ("5. After the first week", ["Sales, and plates that came back", "Keep it, change it or drop it"]),
]


def launch():
    build([P.page(P.head("Menu launch checklist", "One sheet per new dish, from the recipe to the first service."),
                  P.fields(("Dish", ""), ("On the menu from", "")), P.grow(sections(LAUNCH, ["Step", "Done", "Who", "Note"], (52, 9, 12, 27))),
                  P.write("Allergens in this dish", 1), P.fields(("Checked by", ""), ("Date", "")), P.foot("menu launch checklist"))],
          "blueroll-menu-launch-checklist.pdf", "menu-launch-uk-page", "Menu launch checklist")


# ------------------------------------------------------------ menu refresh

def refresh():
    blank = [("", [("", "", "", "", "")] * 12)]
    first = P.page(P.head("Menu refresh tracker", "Tag every dish: hit, workhorse or dud. Duds leave the menu; hits stay."),
                   P.fields(("Restaurant", ""), ("Cycle starts", ""), ("Cycle ends", "")),
                   P.grow(sections(blank, ["Dish", "Hit, workhorse or dud", "Sold a week", "Food cost", "Why"], (34, 18, 12, 11, 25)), extend=True),
                   '<p class="note"><b>Hit:</b> top 3 in its category. <b>Workhorse:</b> sells steadily. <b>Dud:</b> under 5% of orders in its category, or loses money.</p>',
                   P.foot("menu refresh tracker"))
    card = lambda n: (f'<div class="card"><b>Special {n}</b>' + "".join(f'<div class="f">{x}</div>' for x in ("Dish", "Runs from and to", "Cost and price", "Target and sold"))  # noqa: E731
                      + '<div class="o">' + "".join(f'<span><span class="box"></span>{x}</span>' for x in ("Onto the menu", "Run again", "Drop")) + '</div></div>')
    change = [("", [("", "", "", "")] * 6)]
    second = P.page(P.head("Specials and review", "Try a new dish as a special for 2 weeks before it goes on the printed menu."),
                    P.fields(("Cycle starts", ""), ("Reviewed by", "")), f'<div class="cards">{card(1)}{card(2)}{card(3)}{card(4)}</div>',
                    '<h2>At the end of the cycle, every 6 to 8 weeks</h2>',
                    P.grow(sections(change, ["Comes off the menu", "Why", "Goes on the menu", "From"], (32, 22, 32, 14)), extend=True), P.foot("menu refresh tracker"))
    build([first, second], "blueroll-menu-refresh-tracker.pdf", "menu-refresh-uk-page", "Menu refresh tracker")


if __name__ == "__main__":
    for job in (opening, onboarding, chef, briefing, launch, refresh):
        job()
