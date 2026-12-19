#!/usr/bin/env python3
"""SFBB diary for a whole year, dated: a cover, 53 weeks and a 4-weekly review after every fourth week.

The questions and the daily record are the FSA's own (see build_sfbb_diary.py). The header is light, not the green
band of the single sheets: a cafe prints 67 pages of this. Bank holidays: gov.uk/bank-holidays.json, England and
Wales, read 19.12.2026. Run from the repo root:

    python3 _build/build_sfbb_diary_2027.py OUT.pdf ["Business name" ["Address"]]
    python3 _build/build_sfbb_diary_2027.py --pictures      uploads/sfbb-diary-2027-*.webp for sfbb-diary-template.html
"""
import base64
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cleaning_pdfs as P  # noqa: E402
import build_sfbb_diary as S  # noqa: E402

E = P.E
WM = P.WORDMARK.replace('fill="#fff"', 'fill="#17704b"')
DRAWING = Path(__file__).resolve().parent / "data" / "cafe-front.webp"  # blueroll-engravings, out/places
YEAR = 2027
HOLIDAYS = {
    "2026-12-28": "Bank holiday", "2027-01-01": "New Year&rsquo;s Day", "2027-03-26": "Good Friday",
    "2027-03-29": "Easter Monday", "2027-05-03": "Bank holiday", "2027-05-31": "Bank holiday",
    "2027-08-30": "Bank holiday", "2027-12-25": "Christmas Day", "2027-12-26": "Boxing Day",
    "2027-12-27": "Bank holiday", "2027-12-28": "Bank holiday", "2028-01-01": "New Year&rsquo;s Day",
}

CSS = S.SHEET_CSS + """
.top { display: flex; justify-content: space-between; align-items: center; flex: none; }
.top .wm svg { height: 4.6mm; width: auto; display: block; }
.top .biz { font-size: 10pt; font-weight: 600; color: #16181d; }
.top .biz.blank { width: 78mm; display: flex; align-items: flex-end; gap: 3mm; font-size: 8.5pt; }
.top .biz.blank i { flex: 1; border-bottom: 1px solid #6b727b; height: 5mm; }
h1.week { font-size: 25pt; line-height: 1.1; letter-spacing: -.02em; font-weight: 700; color: #16181d; margin: 5mm 0 4.5mm; flex: none; }
h1.week small { display: block; font-size: 12pt; font-weight: 400; letter-spacing: 0; color: #454b53; margin-top: 1.5mm; }
td.day b { display: block; font-size: 10pt; }
td.day span { display: block; font-weight: 400; font-size: 8.4pt; color: #454b53; margin-top: .4mm; }
tr.w td.day { padding-top: 0; padding-bottom: 0; }
td.day em { display: block; font-style: normal; font-weight: 600; font-size: 7.6pt; color: #17704b; margin-top: 1mm; }
.foot { display: flex; justify-content: space-between; }
.cover { justify-content: space-between; }
.cover img { display: block; width: 92mm; margin: 0 0 9mm -5mm; }
.cover .title h1 { font-size: 64pt; line-height: .98; letter-spacing: -.035em; font-weight: 700; color: #16181d; margin: 0; }
.cover .title h1 span { display: block; color: #17704b; }
.cover .title p { font-size: 12pt; color: #454b53; margin: 7mm 0 0; max-width: 120mm; line-height: 1.45; }
.cover .who { border-top: 1.2pt solid #16181d; padding-top: 5mm; }
.cover .who .n { font-size: 24pt; font-weight: 700; letter-spacing: -.02em; line-height: 1.15; }
.cover .who .a { font-size: 11pt; color: #454b53; margin-top: 1.5mm; }
.cover .who .fields { margin-top: 9mm; }
"""


def d(x, year=False):
    return f"{x.day} {x:%B}" + (f" {x.year}" if year else "")


def span(a, b):
    """4 to 10 January 2027; 29 March to 4 April 2027; 28 December 2026 to 3 January 2027."""
    if a.year != b.year:
        return f"{d(a, True)} to {d(b, True)}"
    return f"{a.day} to {d(b, True)}" if a.month == b.month else f"{d(a)} to {d(b, True)}"


def top(biz):
    who = f'<div class="biz">{E(biz)}</div>' if biz else '<div class="biz blank">Business <i></i></div>'
    return f'<div class="top"><div class="wm">{WM}</div>{who}</div>'


def foot(right):
    return f'<div class="foot"><span>blueroll.app</span><span>{right}</span></div>'


def cover(biz, address):
    who = (f'<div class="n">{E(biz)}</div><div class="a">{E(address)}</div>' if biz
           else P.fields(("Business", "")) + P.fields(("Address", "")))
    return ('<section class="page cover">' f'<div class="top"><div class="wm">{WM}</div></div>'
            f'<div class="title"><img alt="" src="data:image/webp;base64,{base64.b64encode(DRAWING.read_bytes()).decode()}"><h1>SFBB diary<span>{YEAR}</span></h1>'
            '<p>A page for every week, with the opening and closing checks, and a review after every fourth week.</p></div>'
            f'<div class="who">{who}{P.fields(("Manager", ""), ("Phone", ""))}</div></section>')


# The second filled-in week, for the pictures on the page only; the first one is S.FILLED.
NEXT = [
    (S.TICK, S.TICK, "New door seal fitted on fridge 2. It held 3&deg;C all day.", "Priya K", "S Reid"),
    (S.TICK, S.TICK, "No problems.", "Sam R", "S Reid"),
    (S.TICK, S.TICK, "Soup at 58&deg;C at 1pm. Reheated to 78&deg;C, hot hold turned up, 66&deg;C at 2pm.", "Tom A", "S Reid"),
    (S.TICK, S.TICK, "Sesame added to the salad dressing. Allergen chart updated and the team told.", "Priya K", "S Reid"),
    (S.TICK, S.TICK, "No problems.", "Sam R", "S Reid"),
    (S.TICK, S.TICK, "Delivery 40 minutes late. Milk at 4&deg;C, accepted.", "Sam R", "S Reid"),
    ("", "", "Closed.", "", ""),
]


def week(n, total, monday, biz, filled=None, extra=""):
    th = ('<tr><th style="width:17%">Day</th><th class="c v" style="width:9%">Opening checks</th>'
          '<th class="c v" style="width:9%">Closing checks</th><th class="v">Any problems or changes: what did you do?</th>'
          '<th class="v" style="width:12.5%">Name</th><th class="v" style="width:13%">Signed (manager)</th></tr>')
    rows = ""
    for i, name in enumerate(S.DAYS):
        day = monday + dt.timedelta(i)
        hol = HOLIDAYS.get(day.isoformat())
        rows += (f'<tr class="w"><td class="day"><b>{name}</b><span>{d(day)}</span><em>{hol or "&nbsp;"}</em></td>'
                 '<td class="cell v">{}</td><td class="cell v">{}</td><td class="say v">{}</td><td class="hand v">{}</td><td class="hand v">{}</td></tr>'
                 .format(*(filled[i] if filled else [""] * 5)))
    statement = ('<p class="statement"><b>By signing each day the manager confirms:</b> our safe methods were followed '
                 'and effectively supervised today.</p>')
    return P.page(top(biz), f'<h1 class="week">{span(monday, monday + dt.timedelta(6))}</h1>',
                  P.grow(f'<table><thead>{th}</thead><tbody>{rows}</tbody></table>'), statement,
                  P.write("Extra checks this week", 2, *([extra] if extra else [])), foot(f"Week {n} of {total}"))


def review(n, a, b, biz):
    html = S.review()
    problems = html[html.index('<div class="write"><span>Did you see'):html.index('<div class="write"><span>Additional')]
    return P.page(top(biz), f'<h1 class="week">4-weekly review<small>{span(a, b)}</small></h1>', problems,
                  P.write("Additional details", 2), P.fields(("Review date", ""), ("Name", ""), ("Signed", "")), foot(f"Review {n} of 13"))


def build(out, biz="", address=""):
    monday = dt.date(YEAR, 1, 1) - dt.timedelta(dt.date(YEAR, 1, 1).weekday())
    weeks = []
    while monday.year <= YEAR:
        weeks.append(monday)
        monday += dt.timedelta(7)
    pages = [cover(biz, address)]
    for i, m in enumerate(weeks, 1):
        pages.append(week(i, len(weeks), m, biz))
        if i % 4 == 0:
            pages.append(review(i // 4, weeks[i - 4], m + dt.timedelta(6), biz))
    P.render(pages, "A4", "210mm", "297mm", Path(out).resolve(), f"SFBB diary {YEAR}" + (f", {biz}" if biz else ""),
             extra_css=CSS)
    return len(pages)


def pictures():
    """Two weeks in pen over their empty pages (the ink is a layer of its own, the page writes it in), and the review."""
    import tempfile
    from pdf2image import convert_from_path
    from PIL import Image, ImageChops
    biz, mondays = "St James's Cafe", (dt.date(2027, 1, 4), dt.date(2027, 1, 11))
    inks = ((S.FILLED, "Deep clean behind the fryer and hood filters, Fri - Priya K. Pest check inside and out, no signs, Sat - Sam R."),
            (NEXT, "Ice machine emptied and cleaned, Tue - Tom A. Probe in boiling water: 99.6&deg;C, Thu - Priya K."))
    pages = [cover("", "")]
    for i, (m, (rows, extra)) in enumerate(zip(mondays, inks), 2):
        pen = week(i, 53, m, biz, rows, extra)
        pages += [pen.replace('class="page', 'class="noink page', 1), pen]  # the same page without the ink: rows stay put
    pages.append(review(1, dt.date(2026, 12, 28), dt.date(2027, 1, 24), ""))
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "p.pdf"
        P.render(pages, "A4", "210mm", "297mm", pdf, "pictures",
                 extra_css=CSS + ".noink .hand, .noink .say, .noink .cell { color: transparent !important; }")
        im = [x.convert("RGB").resize((1240, 1754), Image.LANCZOS) for x in convert_from_path(str(pdf), 200)]
    up = Path(__file__).resolve().parent.parent / "uploads"
    save = lambda x, name: x.save(up / f"sfbb-diary-2027-{name}.webp", quality=84, method=6)  # noqa: E731
    save(im[0], "cover"), save(im[5], "review"), save(im[2], "filled")
    for k, name in ((1, "week-a"), (3, "week-b")):
        save(im[k], name)
        gap = ImageChops.difference(im[k], im[k + 1]).getchannel("R").point(lambda v: 0 if v < 12 else min(255, int(v * 1.13)))
        ink = Image.new("RGBA", im[k].size, (29, 58, 138, 0))
        ink.putalpha(gap)
        save(ink, name + "-ink")


if __name__ == "__main__":
    if sys.argv[1:] == ["--pictures"]:
        sys.exit(pictures())
    print(build(*sys.argv[1:4]), "pages")
