"""More sheets for the two cleaning PDFs and the opening and closing PDF: one sheet for each job people look for.

    UK, A4:      daily, weekly, deep clean, toilets, how each job is cleaned; closing checklist
    US, Letter:  daily, weekly, monthly, deep cleaning, restrooms

build_cleaning_pdfs.py and build_opening_closing.py add these pages after their own, so the first three pages and their
image addresses never move. The look and the table helpers are shared.
The sheets were added to the three template pages by hand: the page builders' main() would drop them.
"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cleaning_pdfs as P  # noqa: E402
import build_ops_sheets as O  # noqa: E402

CSS = O.CSS + """
td.tick { padding: 0; }
"""
DAYS = P.DAYS
WEEKS = [f"Week {n}" for n in range(1, 6)]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def grid(groups, cols, first, label="Task", last=()):
    """Tasks down the side, one box per day, week or month. `last` are closing rows such as Checked by."""
    each = (100 - first) / len(cols)
    th = f'<th style="width:{first}%">{label}</th>' + "".join(f'<th class="c v" style="width:{each:.3f}%">{c}</th>' for c in cols)
    blank = '<td class="v tick"></td>' * len(cols)
    body = "".join(
        f'<tr class="sec"><td colspan="{len(cols) + 1}">{title}</td></tr>'
        + "".join(f'<tr class="w"><td class="item wrap">{t}</td>{blank}</tr>' for t in tasks)
        for title, tasks in groups)
    body += "".join(f'<tr class="w"><td class="item wrap">{t}</td>{blank}</tr>' for t in last)
    return P.grow(f'<table class="grid"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>')


def duo(groups, split, widths=(64, 14, 22)):
    """Two tables side by side: task, done, note."""
    t = [P.grow(O.sections(g, ["Task", "Done", "Note"], widths)) for g in (groups[:split], groups[split:])]
    return f'<div class="duo">{t[0]}{t[1]}</div>'


def visits(cols, widths):
    """A log with one row per visit, as many rows as fit."""
    th = "".join(f'<th{" class=v" if i else ""} style="width:{w}%">{c}</th>' for i, (c, w) in enumerate(zip(cols, widths)))
    row = '<tr class="w" style="height:8.4mm">' + "".join(f'<td{" class=v" if i else ""}></td>' for i in range(len(cols))) + '</tr>'
    return P.grow(f'<table><thead><tr>{th}</tr></thead><tbody>{row}</tbody></table>', extend=True)


# ---------------------------------------------------------------- US

US_DAILY = [
    ("During service", ["Prep surfaces: wash, rinse, sanitize (every 4 hours in use)", "Sanitizer buckets: fresh, tested",
                        "Handwashing sinks stocked with soap and towels", "Spills wiped up right away"]),
    ("Cooking line, at close", ["Flat-top and grill scraped and degreased", "Fryer wiped down, oil filtered or covered",
                                "Burners and drip trays", "Microwave: inside and door seals", "Steam table drained and cleaned",
                                "Slicer, mixer and can opener taken apart, sanitized"]),
    ("Cold storage, at close", ["Handles and door gaskets", "Spills in reach-ins and walk-in"]),
    ("Dish area and floors, at close", ["Dish machine drained, screens cleaned", "Three-compartment sink scrubbed", "Floor mats washed",
                                        "Floors swept and mopped, under the line too", "Floor drains cleared", "Trash out, cans washed"]),
]
US_WEEKLY = [
    ("Cooking line", ["Ovens: racks, walls, door", "Hood filters", "Fryer boiled out", "Walls behind the line"]),
    ("Cold storage", ["Walk-in: shelves and floor", "Reach-ins emptied and washed", "Door gaskets scrubbed"]),
    ("Dish area and storage", ["Dish machine delimed", "Floor drains scrubbed", "Dry storage shelves, pest signs checked",
                               "Food containers and bins washed"]),
    ("Front of house", ["Coffee and beverage equipment", "Soda nozzles and drain", "Booths, chair legs, baseboards", "Windows and doors"]),
]
US_MONTHLY = [
    ("Every month", ["Ice machine cleaned and sanitized", "Freezers defrosted and cleaned", "Behind and under equipment",
                     "Walk-in walls, ceiling, fan covers", "Refrigerator coils", "Walls, top to bottom", "Ceiling, vents, light covers",
                     "Dry storage emptied and washed", "Dumpster area washed"]),
    ("On their own schedule", ["Grease trap (your hauler)", "Hood and ducts (NFPA 96)", "Pest control visit"]),
]
US_DEEP = [
    ("1. Cooking line", ["Equipment pulled out, wall and floor behind it degreased", "Ovens: racks, walls, door glass",
                         "Fryer drained, boiled out, rinsed", "Grill and flat-top: grates, drip trays, grease box", "Hood filters and canopy"]),
    ("2. Cold storage", ["Walk-in shelves, walls and floor", "Walk-in fan covers", "Reach-ins: shelves, gaskets, drain pans",
                         "Freezers defrosted", "Coils brushed or vacuumed"]),
    ("3. Ice and drinks", ["Ice machine cleaned and sanitized", "Soda nozzles", "Coffee equipment delimed"]),
    ("4. Dish and prep", ["Dish machine delimed, spray arms clear", "Sinks and faucets", "Slicer, mixer, can opener taken apart",
                          "Worn cutting boards replaced", "Shelves and undersides of tables"]),
    ("5. Floors, walls, ceiling", ["Floors scrubbed, corners and grout", "Floor drains opened and scrubbed", "Walls, top to bottom",
                                   "Ceiling, vents, light covers"]),
    ("6. Storage and outside", ["Dry storage emptied, shelves washed", "All food at least 6 inches off the floor",
                                "Pest signs checked, gaps sealed", "Dumpster area washed"]),
]


def us():
    name = P.US_NAME
    return [
        P.page(P.head("Daily kitchen cleaning checklist", "Initial each box when the job is done. One sheet lasts a week."),
               P.fields(("Week of", ""), ("Restaurant", "")), grid(US_DAILY, DAYS, 51, last=["Checked by"]),
               P.foot(name)),
        P.page(P.head("Weekly cleaning checklist", "The jobs too big for every night. One sheet lasts a month; initial the box for that week."),
               P.fields(("Month", ""), ("Restaurant", "")), grid(US_WEEKLY, WEEKS, 46, last=["Checked by"]), P.foot(name)),
        P.page(P.head("Monthly cleaning checklist", "One sheet lasts a year. Write the day and your initials in the box."),
               P.fields(("Year", ""), ("Restaurant", "")), grid(US_MONTHLY, MONTHS, 34, last=["Checked by"]), P.foot(name)),
        P.page(P.head("Kitchen deep cleaning checklist", "The whole kitchen, station by station, on a day you are closed."),
               P.fields(("Date", ""), ("Restaurant", "")), duo(US_DEEP, 3),
               P.fields(("Cleaned by", ""), ("Checked by", "")), P.foot(name)),
        P.page(P.head("Restroom cleaning checklist", "Post it inside the door. Fill in one row at every check."),
               P.fields(("Date", ""), ("Restroom", "")),
               visits(["Time", "Toilets and urinals", "Sinks and mirrors", "Soap, towels, tissue", "Floor", "Trash", "Initials"],
                      (12, 17, 16, 18, 11, 11, 15)),
               P.write("Anything broken or out of stock", 2), P.foot(name)),
    ]


# ---------------------------------------------------------------- UK

UK_DAILY = [
    ("During service", ["Prep surfaces: clean, then disinfect between raw and ready-to-eat food", "Boards and knives washed after each job",
                        "Handwash basins: soap and paper towels", "Spills cleaned up straight away"]),
    ("Cooking equipment, at close", ["Hob, grill and griddle degreased", "Fryer wiped down, oil filtered or covered", "Ovens: spills wiped out",
                                     "Microwave, inside and out", "Slicer, mixer and tin opener taken apart, disinfected"]),
    ("Fridges, at close", ["Handles and door seals", "Spills in fridges and cold room"]),
    ("Washing up and floors, at close", ["Dishwasher drained, filters cleaned", "Sinks and draining boards", "Cloths to the wash or the bin",
                                         "Handles, taps, switches", "Floors swept and mopped, under equipment too", "Bins out, lids washed"]),
]
UK_WEEKLY = [
    ("Cooking equipment", ["Ovens: racks, walls, door", "Extractor filters", "Fryer boiled out", "Walls and splashbacks"]),
    ("Fridges", ["Fridges emptied, shelves washed", "Cold room shelves and floor", "Door seals scrubbed"]),
    ("Washing up and stores", ["Dishwasher descaled", "Drains and gullies", "Dry store shelves, pest signs checked", "Food containers and bins washed"]),
    ("Front of house", ["Coffee machine and grinder", "Display fridge, inside and glass", "Chair legs and skirting", "Windows and doors"]),
]
UK_DEEP = [
    ("1. Cooking equipment", ["Equipment pulled out, wall and floor behind it degreased", "Ovens: racks, walls, door glass",
                              "Fryer drained, boiled out, rinsed", "Grill and griddle: trays and fat drawer", "Extractor filters and canopy"]),
    ("2. Fridges and freezers", ["Cold room shelves, walls and floor", "Fan covers", "Fridges: shelves, seals, drip trays",
                                 "Freezers defrosted", "Coils brushed or vacuumed"]),
    ("3. Ice and drinks", ["Ice machine cleaned and disinfected", "Coffee machine descaled", "Drinks fridges"]),
    ("4. Washing up and prep", ["Dishwasher descaled, spray arms clear", "Sinks and taps", "Slicer, mixer, tin opener taken apart",
                                "Worn chopping boards replaced", "Shelves and undersides of tables"]),
    ("5. Floors, walls, ceiling", ["Floors scrubbed, corners and grout", "Drains and gullies", "Walls, top to bottom",
                                   "Ceiling, vents, light fittings"]),
    ("6. Stores and outside", ["Dry store emptied, shelves washed", "All food off the floor", "Pest signs checked, gaps sealed",
                               "Outside bin area washed"]),
]


def uk_how():
    """What to clean, how often, precautions and method: the second sheet of assets/cleaning-sheet.js, as it stands before a visitor changes it."""
    js = (f"const s=require({json.dumps(str(P.ROOT / 'assets' / 'cleaning-sheet.js'))}),c={{}},p=s.pages(c).slice(s.weeks(c));"
          "if(p.length!==1)throw p.length;p[0].ops=p[0].ops.filter(o=>!/^Page \\d/.test(o[3]));process.stdout.write(s.svg(p[0]))")
    svg = subprocess.run(["node", "-e", js], check=True, capture_output=True, text=True).stdout
    return f'<section class="page" style="padding:0">{svg.replace("<svg ", "<svg style=display:block;width:210mm;height:297mm ", 1)}</section>'


def uk():
    name = P.UK_NAME
    return [
        P.page(P.head("Daily kitchen cleaning checklist", "Initial each box when the job is done. One sheet lasts a week."),
               P.fields(("Week starting", ""), ("Business", "")), grid(UK_DAILY, DAYS, 51, last=["Checked by"]), P.foot(name)),
        P.page(P.head("Weekly cleaning checklist", "The jobs too big for every night. One sheet lasts a month; initial the box for that week."),
               P.fields(("Month", ""), ("Business", "")), grid(UK_WEEKLY, WEEKS, 46, last=["Checked by"]), P.foot(name)),
        P.page(P.head("Kitchen deep clean checklist", "The whole kitchen, area by area, on a day you are closed."),
               P.fields(("Date", ""), ("Business", "")), duo(UK_DEEP, 3),
               P.fields(("Cleaned by", ""), ("Checked by", "")), P.foot(name)),
        P.page(P.head("Toilet cleaning checklist", "Put it up inside the door. Fill in one row at every check."),
               P.fields(("Date", ""), ("Toilet", "")),
               visits(["Time", "Toilets and urinals", "Basins and mirrors", "Soap, towels, toilet roll", "Floor", "Bins", "Initials"],
                      (12, 17, 17, 19, 10, 10, 15)),
               P.write("Anything broken or out of stock", 2), P.foot(name)),
        uk_how(),
    ]


CLOSING = [
    ("1. Food", ["All food covered, labelled and dated", "Hot food chilled and in the fridge", "Today&rsquo;s use-by food thrown away",
                 "Food for tomorrow moved to the fridge to defrost", "Fridges at 8&deg;C or below, doors shut", "Freezers at &minus;18&deg;C or below"]),
    ("2. Equipment off", ["Ovens, hobs, grills", "Fryer off, covered once cool", "Gas off at the valve", "Extraction off", "Dishwasher drained"]),
    ("3. Front of house", ["Tables, chairs and bar clean", "Display fridge cleared", "Toilets clean and stocked", "Till cashed up"]),
    ("4. Cleaning", ["Prep surfaces clean and disinfected", "All washing up finished", "Sinks and handwash basins clean",
                     "Handles, taps and switches wiped", "Dirty cloths washed or thrown away", "Floors swept and mopped"]),
    ("5. Waste", ["Waste out, new bags in the bins", "Outside bins shut", "Used oil stored for collection"]),
    ("6. Lock up", ["Problems written down, with what you did", "Diary signed", "Windows and back door locked", "Lights off, alarm set"]),
]


def closing():
    return P.page(P.head("Restaurant closing checklist", "Every night, before the last person leaves. Tick when it is done; write any problem in the note."),
                  P.fields(("Date", ""), ("Closed by", ""), ("Time", "")), duo(CLOSING, 3),
                  P.write("For tomorrow morning", 2), P.foot("opening and closing checks template"))
