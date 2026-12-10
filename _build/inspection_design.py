"""Page design for restaurant-health-inspection-checklist.html (December 2026).

build_inspection_page.py builds the page with the shared template skeleton (head, nav, gates, footer, scripts),
then calls apply() to replace everything between <!-- hero --> and the footer with this design. The download
forms are taken from the built page, so their wiring stays the shared one.

Drawings come from ~/Projects/blueroll-engravings/out/inspection/print/<name>.png (set INSPECTION_ENGRAVINGS to
use another folder). When that folder is missing, the copies already in uploads/inspection/ are used.
"""
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UP = ROOT / "uploads" / "inspection"
ENGRAVINGS = Path(os.environ.get("INSPECTION_ENGRAVINGS") or Path.home() / "Projects" / "blueroll-engravings" / "out" / "inspection")
DRAWINGS = ["clipboard", "unsafe-sources", "undercooking", "holding", "equipment", "handwashing"]

RISKS = [
    ("unsafe-sources", "Food from unsafe sources", "90 days",
     "Invoices from approved suppliers. Shellfish tags kept 90 days after the container is emptied."),
    ("undercooking", "Inadequate cooking", "165&deg;F",
     "Poultry cooked to 165&deg;F, probed in the thickest part and written down."),
    ("holding", "Improper holding temperatures", "41&deg;F and 135&deg;F",
     "Cold food at 41&deg;F or below, hot food at 135&deg;F or above. Cooled from 135&deg;F to 70&deg;F in 2 hours, and to 41&deg;F within 6."),
    ("equipment", "Contaminated equipment", "Every 4 hours",
     "Food-contact surfaces cleaned and sanitized at least every 4 hours in use, sanitizer checked with test strips."),
    ("handwashing", "Poor personal hygiene", "20 seconds",
     "Hands washed for 20 seconds at a stocked hand sink. No bare-hand contact with ready-to-eat food."),
]

ROUTE = ["Handwashing sink", "Coolers", "Hot line", "Prep", "Dish area", "Storage", "Restrooms"]

STEPS = [
    "Pick a busy time. Problems show up during service.",
    "Walk the kitchen in the inspector&rsquo;s order, from the handwashing sink to the restrooms.",
    "Probe three items in every cooler and on the hot line, and write the numbers down.",
    "Mark each line yes or no. For every no, write the fix, who owns it and by when.",
    "Repeat weekly and keep the sheets with your corrective action log.",
]

CITIES = [
    ("New York City", [("A", "0&ndash;13"), ("B", "14&ndash;27"), ("C", "28+")], "Violation points. Fewer is better.",
     "nyc-restaurant-grade.html", "How to get an A in NYC"),
    ("Los Angeles", [("A", "90&ndash;100"), ("B", "80&ndash;89"), ("C", "70&ndash;79")], "A score out of 100.",
     "la-restaurant-grade.html", "How to get an A in LA"),
    ("San Francisco", [("90+", "out of 100")], "A score out of 100, published online.",
     "sf-restaurant-inspection.html", "How to score 90 or above"),
    ("Chicago", [("Pass", ""), ("Pass with Conditions", ""), ("Fail", "")], "One of three results.",
     "chicago-restaurant-inspection.html", "How to pass in Chicago"),
    ("Seattle", [("Excellent", ""), ("Good", ""), ("Okay", ""), ("Needs to Improve", "")], "A placard at the door.",
     "seattle-restaurant-inspection.html", "How to pass in Seattle"),
]


INK = "#141414"

ART_DEFS = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
            '<pattern id="ip-hatch" width="3.4" height="3.4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<line x1="0" y1="0" x2="0" y2="3.4" stroke="{INK}" stroke-width=".9" stroke-opacity=".55"/></pattern>'
            '<filter id="ip-ink" x="-5%" y="-5%" width="110%" height="110%">'
            '<feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="7"/>'
            '<feDisplacementMap in="SourceGraphic" scale=".7"/></filter></defs></svg>')


def _card(x, y, w, h, rot, top, sub, best, top_size=30):
    """One printed grade card: hatched shadow, ink frame, big grade and its range."""
    cx, cy = x + w / 2, y + h / 2
    fill, txt, subc = (INK, "#fff", "rgba(255,255,255,.78)") if best else ("#fff", INK, "#3d3d3d")
    return (f'<g transform="rotate({rot} {cx} {cy})">'
            f'<rect x="{x+3}" y="{y+4}" width="{w}" height="{h}" rx="5" fill="url(#ip-hatch)"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{INK}" stroke-width="1.8" filter="url(#ip-ink)"/>'
            f'<text x="{cx}" y="{y+h*.56}" text-anchor="middle" font-size="{top_size}" font-weight="800" fill="{txt}" letter-spacing="-1">{top}</text>'
            f'<text x="{cx}" y="{y+h-9}" text-anchor="middle" font-size="11.5" font-weight="600" fill="{subc}">{sub}</text></g>')


def _stamp(x, y, w, rot, label, best):
    h = 26
    cx, cy = x + w / 2, y + h / 2
    fill, txt = (INK, "#fff") if best else ("#fff", INK)
    return (f'<g transform="rotate({rot} {cx} {cy})">'
            f'<rect x="{x+3}" y="{y+4}" width="{w}" height="{h}" rx="4" fill="url(#ip-hatch)"/>'
            f'<g filter="url(#ip-ink)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{INK}" stroke-width="2"/>'
            f'<rect x="{x+3}" y="{y+3}" width="{w-6}" height="{h-6}" rx="2.5" fill="none" stroke="{txt}" stroke-width=".8" stroke-opacity=".9"/></g>'
            f'<text x="{cx}" y="{y+17.4}" text-anchor="middle" font-size="12" font-weight="800" fill="{txt}">{label}</text></g>')


def _face(cx, cy, mouth, label, best):
    r = 17
    fill, line = (INK, "#fff") if best else ("#fff", INK)
    m = {
        "grin": f'<path d="M{cx-9} {cy+2} Q{cx} {cy+13} {cx+9} {cy+2} Z" fill="{line}"/>',
        "smile": f'<path d="M{cx-7.5} {cy+4} Q{cx} {cy+10} {cx+7.5} {cy+4}" fill="none" stroke="{line}" stroke-width="2" stroke-linecap="round"/>',
        "flat": f'<path d="M{cx-7} {cy+6} L{cx+7} {cy+6}" stroke="{line}" stroke-width="2" stroke-linecap="round"/>',
        "grimace": (f'<rect x="{cx-8}" y="{cy+3}" width="16" height="7" rx="2" fill="#fff" stroke="{line}" stroke-width="1.7"/>'
                    f'<path d="M{cx-8} {cy+6.5} H{cx+8} M{cx-3} {cy+3} V{cy+10} M{cx+3} {cy+3} V{cy+10}" stroke="{line}" stroke-width="1"/>'),
    }[mouth]
    eyes = (f'<circle cx="{cx-5.5}" cy="{cy-4}" r="1.9" fill="{line}"/>'
            f'<circle cx="{cx+5.5}" cy="{cy-4}" r="1.9" fill="{line}"/>')
    return (f'<circle cx="{cx+2.5}" cy="{cy+3.5}" r="{r}" fill="url(#ip-hatch)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="1.8" filter="url(#ip-ink)"/>'
            f'{eyes}{m}'
            f'<text x="{cx}" y="{cy+r+15}" text-anchor="middle" font-size="12" font-weight="700" fill="{INK}">{label}</text>')


def city_art(city):
    """Black-and-white drawing of how the city shows its result: grade cards, a circled score, stamps or faces."""
    if city in ("New York City", "Los Angeles"):
        ranges = {"New York City": ["0&ndash;13", "14&ndash;27", "28+"],
                  "Los Angeles": ["90&ndash;100", "80&ndash;89", "70&ndash;79"]}[city]
        label = {"New York City": "Grade A for 0 to 13 violation points, B for 14 to 27, C for 28 or more",
                 "Los Angeles": "Grade A for a score of 90 to 100, B for 80 to 89, C for 70 to 79"}[city]
        body = "".join(_card(4 + i * 61, 18 + (0, 6, 3)[i], 52, 70, (-4, 2, -1.5)[i], g, ranges[i], i == 0)
                       for i, g in enumerate("ABC"))
    elif city == "San Francisco":
        label = "A score of 90 or above out of 100 on the inspection report"
        lines = "".join(f'<path d="M40 {28 + i * 11} H{78 if i % 2 else 88}" stroke="{INK}" stroke-width="1.6" stroke-opacity=".35"/>'
                        for i in range(7))
        body = (f'<g transform="rotate(-3 94 62)">'
                f'<rect x="33" y="14" width="126" height="100" rx="3" fill="url(#ip-hatch)" transform="translate(3 4)"/>'
                f'<rect x="30" y="12" width="126" height="100" rx="3" fill="#fff" stroke="{INK}" stroke-width="1.8" filter="url(#ip-ink)"/>'
                f'{lines}'
                f'<text x="124" y="65" text-anchor="middle" font-size="22" font-weight="800" fill="{INK}" letter-spacing="-.5">90+</text>'
                f'<path d="M96 50 C100 33 152 33 154 55 C156 76 103 82 95 63 C92 55 100 41 121 38" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round" filter="url(#ip-ink)"/>'
                f'<text x="124" y="94" text-anchor="middle" font-size="11.5" font-weight="600" fill="#3d3d3d">out of 100</text></g>')
    elif city == "Chicago":
        label = "One of three results: Pass, Pass with Conditions, or Fail"
        body = (_stamp(10, 14, 62, -5, "Pass", True)
                + _stamp(18, 52, 152, 2, "Pass with Conditions", False)
                + _stamp(96, 90, 58, -3, "Fail", False))
    else:
        label = "A placard with a face: Excellent, Good, Okay or Needs to Improve"
        body = (_face(46, 22, "grin", "Excellent", True) + _face(137, 22, "smile", "Good", False)
                + _face(46, 84, "flat", "Okay", False) + _face(137, 84, "grimace", "Needs to Improve", False))
    return f'<svg class="ip-art" viewBox="0 0 188 128" role="img" aria-label="{label}">{body}</svg>'

CSS = """
<style>
.ip { --ink: #16181d; --mut: #5c626b; --grn: #1f9d63; --deep: #1f7a52; --line: #e7e9ec; --leaf: #11523a; }
.ip-hero { max-width: 1160px; margin: 0 auto; padding: 40px 24px 0; display: grid; grid-template-columns: 1.05fr .95fr; gap: 56px; align-items: center; }
.ip-kicker { font-size: 14px; color: var(--mut); font-weight: 500; }
.ip-hero h1 { font-size: 56px; line-height: 1.02; letter-spacing: -0.045em; font-weight: 800; margin: 14px 0 0; color: var(--ink); text-wrap: balance; }
.ip-sub { font-size: 18.5px; line-height: 1.5; color: #41464d; margin: 18px 0 28px; max-width: 520px; text-wrap: pretty; }
.ip-hero .tp-cta { max-width: 460px; margin: 0; }
.ip-hero .g-idle { justify-content: flex-start !important; }
.ip-desk { position: relative; height: 520px; }
.ip-desk img { position: absolute; width: 300px; height: auto; border-radius: 4px; background: #fff; box-shadow: 0 1px 2px rgba(16,24,40,.06), 0 30px 60px -30px rgba(16,24,40,.45); }
.ip-desk .d1 { left: 0; top: 0; transform: rotate(-4deg); z-index: 1; }
.ip-desk .d2 { right: 0; top: 76px; transform: rotate(2deg); z-index: 2; }
.ip-sec { max-width: 1160px; margin: 104px auto 0; padding: 0 24px; }
.ip-sec h2 { font-size: 38px; line-height: 1.1; letter-spacing: -0.035em; font-weight: 800; margin: 0; color: var(--ink); max-width: 720px; text-wrap: balance; }
.ip-intro { font-size: 17px; line-height: 1.6; color: var(--mut); margin: 14px 0 0; max-width: 680px; text-wrap: pretty; }
.ip-risks { list-style: none; margin: 40px 0 0; padding: 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; }
.ip-risk { min-width: 0; background: #fff; border: 1px solid var(--line); border-radius: 18px; padding: 18px 22px 24px; display: flex; flex-direction: column; }
.ip-risk img { width: 100%; height: 196px; object-fit: contain; margin: 0 0 14px; }
.ip-risk h3 { font-size: 16px; font-weight: 700; margin: 0; color: var(--ink); letter-spacing: -0.01em; }
.ip-key { font-size: 28px; font-weight: 800; letter-spacing: -0.035em; color: var(--deep); line-height: 1.1; margin: 8px 0 10px; font-variant-numeric: tabular-nums; }
.ip-risk p { font-size: 15px; line-height: 1.55; color: var(--mut); margin: 0; text-wrap: pretty; }
.ip-risk.ip-get { background: #0f3d2b; border-color: #0f3d2b; color: #fff; justify-content: space-between; gap: 24px; }
.ip-get h3 { color: #fff; font-size: 26px; line-height: 1.12; letter-spacing: -0.03em; font-weight: 800; }
.ip-get p { color: rgba(255,255,255,.78); margin-top: 10px; }
.ip-get .g-idle { justify-content: flex-start !important; }
.ip-get .g-open { box-shadow: none !important; }
.ip-get [data-gate] div[style*="color: #8a9099"] { color: rgba(255,255,255,.7) !important; }
.ip-walk { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, .9fr); gap: 64px; align-items: start; margin-top: 36px; }
.ip-route { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); position: relative; }
.ip-route::before { content: ''; position: absolute; left: 7%; right: 7%; top: 13px; height: 2px; background: #cfe6d9; }
.ip-route li { position: relative; text-align: center; font-size: 12.5px; font-weight: 600; color: var(--ink); line-height: 1.3; padding: 0 2px; }
.ip-route li span { display: flex; width: 28px; height: 28px; margin: 0 auto 8px; border-radius: 50%; background: var(--leaf); color: #fff; font-size: 12.5px; font-weight: 700; align-items: center; justify-content: center; position: relative; }
.ip-steps { list-style: none; margin: 40px 0 0; padding: 0; counter-reset: s; }
.ip-steps li { counter-increment: s; display: grid; grid-template-columns: 48px 1fr; gap: 14px; padding: 16px 0; border-top: 1px solid var(--line); font-size: 16.5px; line-height: 1.55; color: #2a2e34; text-wrap: pretty; }
.ip-steps li:last-child { border-bottom: 1px solid var(--line); }
.ip-steps li::before { content: counter(s); font-size: 30px; font-weight: 800; letter-spacing: -0.04em; color: var(--deep); line-height: 1; font-variant-numeric: tabular-nums; }
.ip-records { font-size: 15.5px; color: var(--mut); line-height: 1.65; margin: 22px 0 0; text-wrap: pretty; }
.ip-records a, .ip-src a, .ip-city a { color: var(--deep); }
.ip-sheet { margin: 0; }
.ip-sheet img { display: block; width: 100%; height: auto; background: #fff; border: 1px solid var(--line); border-radius: 4px; box-shadow: 0 30px 60px -32px rgba(16,24,40,.45); transform: rotate(1.5deg); }
.ip-sheet figcaption { font-size: 13.5px; color: var(--mut); margin-top: 18px; }
.ip-cities { list-style: none; margin: 40px 0 0; padding: 0; display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 14px; }
.ip-city { min-width: 0; background: #fff; border: 1px solid var(--line); border-radius: 16px; padding: 20px 16px; display: flex; flex-direction: column; }
.ip-city h3 { font-size: 17px; font-weight: 800; letter-spacing: -0.02em; margin: 0 0 6px; color: var(--ink); }
.ip-art { display: block; width: 100%; max-width: 188px; height: auto; margin: 2px auto 18px; overflow: visible; }
.ip-art text { font-family: inherit; font-variant-numeric: tabular-nums; }
.ip-city p { font-size: 14px; color: var(--mut); line-height: 1.5; margin: 0 0 14px; }
.ip-city a { margin-top: auto; font-size: 14px; font-weight: 700; text-decoration: none; }
.ip-city a:hover { text-decoration: underline; }
.ip-note { font-size: 14.5px; color: var(--mut); margin: 18px 0 0; }
.ip-faq > h2, .ip-faq details { max-width: 760px; }
.ip-faq details { border-bottom: 1px solid var(--line); }
.ip-faq details:first-of-type { margin-top: 24px; border-top: 1px solid var(--line); }
.ip-faq summary { list-style: none; cursor: pointer; display: flex; align-items: center; justify-content: space-between; gap: 20px; padding: 20px 0; }
.ip-faq summary::-webkit-details-marker { display: none; }
.ip-faq summary::after { content: '+'; flex: none; width: 28px; height: 28px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-size: 20px; color: var(--deep); background: #eef6f1; transition: transform .2s; }
.ip-faq details[open] summary::after { transform: rotate(45deg); }
.ip-faq summary:focus-visible { outline: 2px solid var(--grn); outline-offset: 4px; border-radius: 6px; }
.ip-faq h3 { font-size: 17px; font-weight: 700; margin: 0; color: var(--ink); }
.ip-faq summary:hover h3 { color: var(--deep); }
.ip-faq p { font-size: 15.5px; color: var(--mut); line-height: 1.65; margin: -6px 48px 22px 0; text-wrap: pretty; }
.ip-end { max-width: 1160px; margin: 104px auto 0; padding: 0 24px; display: grid; grid-template-columns: 220px minmax(0, 1fr) auto; gap: 40px; align-items: center; }
.ip-end img { width: 100%; height: auto; }
.ip-end h2 { font-size: 32px; line-height: 1.12; letter-spacing: -0.035em; font-weight: 800; margin: 0; color: var(--ink); text-wrap: balance; }
.ip-end [data-gate] { min-width: 320px; }
.ip-src { font-size: 13px; color: #8a9099; line-height: 1.6; margin: 40px 0 0; max-width: 760px; }
@media (prefers-reduced-motion: reduce) { .ip-faq summary::after { transition: none; } }
@media (max-width: 1020px) {
  .ip-hero { grid-template-columns: 1fr; gap: 28px; }
  .ip-desk { height: 440px; width: 100%; max-width: 460px; margin: 0 auto; }
  .ip-desk img { width: 250px; }
  .ip-desk .d2 { top: 64px; }
  .ip-risks { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .ip-walk { grid-template-columns: 1fr; gap: 40px; }
  .ip-sheet { max-width: 460px; }
  .ip-cities { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .ip-end { grid-template-columns: 160px minmax(0, 1fr); }
  .ip-end > div:last-child { grid-column: 1 / -1; }
}
@media (max-width: 600px) {
  .ip-hero { padding-top: 24px; }
  .ip-hero h1 { font-size: 38px; }
  .ip-sub { font-size: 16.5px; }
  .ip-desk { height: 330px; max-width: 340px; }
  .ip-desk img { width: 190px; }
  .ip-desk .d2 { top: 50px; }
  .ip-sec { margin-top: 72px; }
  .ip-sec h2 { font-size: 29px; }
  .ip-risks, .ip-cities { grid-template-columns: 1fr; }
  .ip-art { max-width: 224px; margin-bottom: 14px; }
  .ip-risk img { max-width: 260px; }
  .ip-route { grid-template-columns: repeat(4, minmax(0, 1fr)); row-gap: 18px; }
  .ip-route::before { display: none; }
  .ip-end { grid-template-columns: 1fr; gap: 20px; margin-top: 72px; }
  .ip-end img { max-width: 180px; }
  .ip-end h2 { font-size: 27px; }
  .ip-end [data-gate] { min-width: 0; }
}
</style>
"""

BRX = """<section class="brx" aria-labelledby="brx-h">
<style>
.brx { max-width: 1160px; margin: 160px auto 0; padding: 0 24px 110px; }
.brx-card { position: relative; background: #11523a; border-radius: 28px; color: #fff; display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr); gap: 40px; align-items: center; padding: 68px 56px 68px 64px; min-height: 360px; }
.brx h2 { font-size: 46px; line-height: 1.02; letter-spacing: -0.045em; font-weight: 800; margin: 0; max-width: 470px; text-wrap: balance; color: #fff; }
.brx p { font-size: 17px; line-height: 1.55; color: rgba(255,255,255,.74); margin: 18px 0 0; max-width: 420px; text-wrap: pretty; }
.brx p a { color: #fff; }
.brx-cta { display: inline-block; margin-top: 30px; background: #fff; color: #11523a; font-size: 15.5px; font-weight: 700; padding: 15px 28px; border-radius: 10px; text-decoration: none; box-shadow: 0 18px 40px -18px rgba(0,0,0,.55); transition: transform .15s ease; }
.brx-cta:hover { transform: translateY(-1px); }
.brx-cta:focus-visible { outline: 3px solid #9fe3bf; outline-offset: 3px; }
.brx-note { margin-top: 14px; font-size: 13px; color: rgba(255,255,255,.55); }
.brx-vis { position: relative; align-self: stretch; min-height: 300px; }
.brx-paper { position: absolute; left: 0; bottom: -72px; width: 262px; height: auto; transform: rotate(-7deg); border-radius: 3px; box-shadow: 0 30px 60px -28px rgba(0,0,0,.6); }
.brx-phone { position: absolute; right: 24px; top: -150px; width: 238px; border: 9px solid #0c0e10; border-radius: 42px; overflow: hidden; background: #0c0e10; transform: rotate(4deg); box-shadow: 0 44px 80px -30px rgba(0,0,0,.7); }
.brx-phone img { display: block; width: 100%; height: auto; }
@media (prefers-reduced-motion: reduce) { .brx-cta { transition: none; } }
@media (max-width: 860px) {
  .brx { margin-top: 96px; padding-bottom: 88px; }
  .brx-card { grid-template-columns: 1fr; gap: 0; padding: 44px 28px 0; min-height: 0; overflow: hidden; }
  .brx h2 { font-size: 36px; }
  .brx-vis { height: 330px; min-height: 0; margin: 28px -28px 0; }
  .brx-paper { left: 7%; bottom: -150px; width: 200px; }
  .brx-phone { right: 9%; top: 0; width: 192px; border-width: 8px; border-radius: 36px; }
}
</style>
<div class="brx-card">
  <div>
    <h2 id="brx-h">Or run the checklist on your team&rsquo;s phones.</h2>
    <p>Every check is ticked with a name and a time. A temperature outside its safe range is flagged the moment it is logged, and the record is ready to show your inspector. See <a href="/haccp-checklists.html">how the checklists work</a>.</p>
    <a class="brx-cta gh0" href="https://app.blueroll.app/onboarding">Start 14 days free</a>
    <div class="brx-note">No card needed.</div>
  </div>
  <div class="brx-vis" aria-hidden="true">
    <img class="brx-paper" src="/uploads/inspection/page-01.webp" alt="" width="909" height="1177" loading="lazy">
    <div class="brx-phone"><img src="/uploads/inspection/app-phone-us.webp" alt="" width="520" height="953" loading="lazy"></div>
  </div>
</div>
</section>
"""

UNIT = re.compile(r"(\d) (?=(hours?\b|days?\b|seconds?\b|inches\b|points\b|pages\b|items\b))")
KEEP = ["ready-to-eat", "Pass with Conditions", "Needs to Improve", "test strips"]


def typo(h):
    def fix(m):
        t = UNIT.sub("\\1\u00a0", m.group(1))
        for w in KEEP:
            t = t.replace(w, f'<span style="white-space: nowrap">{w}</span>')
        return ">" + t + "<"
    # SVG text can't hold HTML spans, so drawings are left as they are
    parts = re.split(r"(<svg\b.*?</svg>)", h, flags=re.S)
    return "".join(x if x.startswith("<svg") else re.sub(r">([^<>]+)<", fix, x) for x in parts)


def balanced_div(s, start):
    """The <div ...> element that starts at index start, through its matching </div>."""
    depth, i = 0, start
    tag = re.compile(r"<div\b|</div>")
    for m in tag.finditer(s, start):
        depth += 1 if m.group(0) == "<div" else -1
        if depth == 0:
            return s[start:m.end()]
    raise ValueError("unbalanced div")


def copy_assets():
    """Drawings and page previews into uploads/inspection/."""
    from PIL import Image
    UP.mkdir(parents=True, exist_ok=True)
    for name in DRAWINGS:
        src = ENGRAVINGS / "print" / f"{name}.png"
        dst = UP / f"{name}.webp"
        if not src.exists():
            if not dst.exists():
                print("drawing missing:", src)
            continue
        im = Image.open(src).convert("RGBA")
        bbox = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
        if bbox:
            pad = round(max(im.size) * 0.04)
            x0, y0, x1, y1 = bbox
            im = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))
        canvas = Image.new("RGBA", (max(im.width, round(im.height * 4 / 3)), max(im.height, round(im.width * 3 / 4))), (0, 0, 0, 0))
        canvas.paste(im, ((canvas.width - im.width) // 2, (canvas.height - im.height) // 2))
        canvas.thumbnail((600, 450), Image.LANCZOS)
        canvas.save(dst, "WEBP", quality=80, method=6)
    for n in (1, 2, 3):
        src = ROOT / "uploads" / f"inspection-us-page-{n}.png"
        im = Image.open(src).convert("RGB")
        im = im.resize((909, round(im.height * 909 / im.width)), Image.LANCZOS)
        im.save(UP / f"page-{n:02d}.webp", "WEBP", quality=82, method=6)


def apply(path, faq, sources, pages_n=3):
    s = path.read_text(encoding="utf-8")
    a = s.index("<!-- hero -->")
    b = s.index("<!-- ============ FOOTER ============ -->")
    old = s[a:b]
    hero_cta = balanced_div(old, old.index('<div class="tp-cta">'))
    bottom_gate = balanced_div(old, old.index('<div data-gate="bottom">'))
    hero_gate = balanced_div(hero_cta, hero_cta.index('<div data-gate="hero">'))
    mid_gate = hero_gate.replace('data-gate="hero"', 'data-gate="mid"', 1)

    risks = "".join(f"""
    <li class="ip-risk"><img src="/uploads/inspection/{img}.webp" alt="" width="600" height="450" loading="lazy" decoding="async">
      <h3>{name}</h3><div class="ip-key">{key}</div><p>{text}</p></li>"""
        for img, name, key, text in RISKS)
    route = "".join(f"<li><span>{i}</span>{stop}</li>" for i, stop in enumerate(ROUTE, 1))
    steps = "".join(f"<li>{t}</li>" for t in STEPS)

    cities = "".join(f"""
    <li class="ip-city">{city_art(city)}<h3>{city}</h3><p>{line}</p><a href="/{href}">{link}</a></li>"""
        for city, _chips, line, href, link in CITIES)
    faq_html = "".join(f"<details{' open' if i == 0 else ''}><summary><h3>{q}</h3></summary><p>{a_}</p></details>"
                       for i, (q, a_) in enumerate(faq))
    src_html = ", ".join(f'<a href="{u}">{t}</a> ({who})' for t, u, who in sources)

    body = f"""<div class="ip">
<div class="ip-hero">
  <div>
    <div class="ip-kicker">Free PDF, {pages_n} printable pages, FDA Food Code 2026</div>
    <h1>Free restaurant health inspection checklist</h1>
    <p class="ip-sub">Walk your kitchen the way an inspector does: 24 checks in their order, a filled-in example, and a corrective action log for every no.</p>
    {hero_cta}
  </div>
  <div class="ip-desk" aria-hidden="true">
    <img class="d1" src="/uploads/inspection/page-03.webp" alt="" width="909" height="1177" fetchpriority="high">
    <img class="d2" src="/uploads/inspection/page-02.webp" alt="" width="909" height="1177" fetchpriority="high">
  </div>
</div>

<section class="ip-sec" aria-labelledby="ip-risks">
  <h2 id="ip-risks">What an inspector checks first</h2>
  <p class="ip-intro">The FDA&rsquo;s five risk factors for foodborne illness. Inspectors start here, and violations here usually cost the most points. Each one has its own lines in the checklist.</p>
  <ul class="ip-risks">{risks}
    <li class="ip-risk ip-get"><div><h3>The whole checklist, ready to print</h3><p>24 checks in the inspector&rsquo;s order, a filled-in example and a corrective action log.</p></div>
      {mid_gate}</li>
  </ul>
</section>

<section class="ip-sec" aria-labelledby="ip-walk">
  <h2 id="ip-walk">How to run a self-inspection</h2>
  <div class="ip-walk">
    <div>
      <ol class="ip-route" aria-label="The inspector&rsquo;s route through the kitchen">{route}</ol>
      <ol class="ip-steps">{steps}</ol>
      <p class="ip-records">The <a href="/food-temperature-log.html">food temperature log</a> and the <a href="/restaurant-cleaning-checklist.html">restaurant cleaning checklist</a> are the daily records behind most of these checks.</p>
    </div>
    <figure class="ip-sheet"><img src="/uploads/inspection/page-01.webp" alt="Blank 24-point restaurant self-inspection checklist with yes and no columns and space for the fix" width="909" height="1177" loading="lazy" decoding="async"><figcaption>24 checks, grouped the way an inspector walks the kitchen.</figcaption></figure>
  </div>
</section>

<section class="ip-sec" aria-labelledby="ip-cities">
  <h2 id="ip-cities">How your city scores</h2>
  {ART_DEFS}<ul class="ip-cities">{cities}
  </ul>
  <p class="ip-note">Your state or county may have adopted a different edition of the Food Code, and its rules come first.</p>
</section>

<section class="ip-sec ip-faq" aria-labelledby="ip-faq">
  <h2 id="ip-faq">Frequently asked questions</h2>
  {faq_html}
</section>

<div class="ip-end">
  <img src="/uploads/inspection/clipboard.webp" alt="" width="600" height="450" loading="lazy" decoding="async">
  <h2>Print it tonight. Walk the kitchen before the inspector does.</h2>
  <div class="tp-cta">{bottom_gate}</div>
</div>
<div class="ip-sec" style="margin-top: 0;"><p class="ip-src">Sources: {src_html}. Checked December 2026.</p></div>
</div>

"""
    main = "<!-- hero -->\n" + CSS + "\n" + typo(body) + BRX + "\n"
    s = s[:a] + main + s[b:]
    # share image: uploads/inspection/og.png from _build/inspection_og.py
    s = re.sub(r"https://blueroll\.app/uploads/inspection-us-page-\d\.png", "https://blueroll.app/uploads/inspection/og.png", s)
    path.write_text(s, encoding="utf-8")
    return s
