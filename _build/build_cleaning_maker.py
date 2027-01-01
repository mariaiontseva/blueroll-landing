#!/usr/bin/env python3
"""The "cleaning schedule for your kitchen" band on kitchen-cleaning-schedule-template.html.

The page itself is edited by hand. This writes only what stands between <!-- maker --> and <!-- /maker -->: the jobs to
tick come from assets/cleaning-sheet.js (so the buttons and the sheet never differ), the email gate from
build_cleaning_pages.py. Safe to run again. Needs node. Run from the repo root:

    python3 _build/build_cleaning_maker.py
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cleaning_pages as P  # noqa: E402
from office_pages import row  # noqa: E402

ROOT = P.ROOT
PAGE = ROOT / "kitchen-cleaning-schedule-template.html"
NOTE = ("The PDF downloads straight away, with Excel and Word next to it. We also email you our full 22-page HACCP pack, "
        "then two short follow-ups. Unsubscribe anytime.")
V = "20261214a"

CSS = """<style>
.cs { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 460px); grid-template-areas: "form view" "get view"; grid-template-rows: auto 1fr; column-gap: 72px; }
.cs-form { grid-area: form; }
.cs-side { grid-area: view; align-self: start; position: sticky; top: 88px; }
.cs-get { grid-area: get; max-width: 560px; margin-top: 28px; }
.cs-view { margin: 0; }
.cs-view svg { display: block; width: 100%; height: auto; border: 1px solid #e7e9ec; border-radius: 4px; box-shadow: 0 24px 48px -28px rgba(16,24,40,.35); }
.cs-view svg + svg { margin-top: 20px; }
.tp-band p.cs-pages { font-size: 15px; margin: 14px 0 0; }
.tp-band p.cs-pages:empty { display: none; }
.tp-band .cs-group h3 { font-size: 16px; margin: 24px 0 10px; }
.cs-chips { display: flex; flex-wrap: wrap; gap: 8px; }
.cs-chip { position: relative; cursor: pointer; }
.cs-chip input { position: absolute; inset: 0; margin: 0; opacity: 0; cursor: pointer; }
.cs-chip span { display: flex; align-items: center; min-height: 40px; padding: 0 14px; border: 1px solid #d3d8dc; border-radius: 10px; background: #fff; font-size: 15px; font-weight: 500; line-height: 1.25; color: #41464d; overflow-wrap: anywhere; }
.cs-chip:hover span { border-color: #9fb3a9; }
.cs-chip input:checked + span { background: #e2f1e8; border-color: #a9d3bb; color: #14532d; font-weight: 600; }
.cs-chip input:focus-visible + span { outline: 2px solid #1f9d63; outline-offset: 1px; }
.cs-add { min-height: 40px; padding: 0 4px 0 0; border: 0; background: none; font-family: 'Geist', sans-serif; font-size: 15px; font-weight: 600; color: #1f7a52; cursor: pointer; }
.cs-add:hover { text-decoration: underline; }
.cs input[type="text"] { width: 100%; min-height: 46px; padding: 0 14px; font-family: 'Geist', sans-serif; font-size: 16px; color: #16181d; background: #fff; border: 1px solid #d3d8dc; border-radius: 10px; }
.cs input[type="text"].cs-new { width: 190px; min-height: 40px; font-size: 15px; }
.cs input[type="text"]:focus-visible { outline: 2px solid #1f9d63; outline-offset: 0; border-color: transparent; }
.cs-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px 12px; margin-top: 30px; max-width: 560px; }
.cs-fields label { display: block; margin: 0 0 8px; font-size: 16px; font-weight: 600; color: #16181d; }
.cs-fields > :first-child { grid-column: 1 / -1; }
.cs-pills { display: inline-flex; padding: 4px; margin: 0 0 18px; background: #eef1f0; border-radius: 12px; }
.cs-pills label { position: relative; cursor: pointer; }
.cs-pills input { position: absolute; opacity: 0; inset: 0; margin: 0; cursor: pointer; }
.cs-pills span { display: flex; align-items: center; min-height: 40px; padding: 0 16px; border-radius: 9px; font-size: 15px; font-weight: 600; color: #41464d; white-space: nowrap; }
.cs-pills input:checked + span { background: #fff; color: #16181d; box-shadow: 0 1px 3px rgba(16,24,40,.16); }
.cs-pills input:focus-visible + span { outline: 2px solid #1f9d63; outline-offset: 1px; }
@media (max-width: 960px) {
  .cs { grid-template-columns: minmax(0, 1fr); grid-template-areas: "form" "view" "get"; grid-template-rows: none; }
  .cs-side { position: static; max-width: 520px; margin-top: 32px; }
  .cs-chip span, .cs-add, .cs-pills span { min-height: 44px; }
  .cs input[type="text"].cs-new { min-height: 44px; font-size: 16px; }
}
@media (max-width: 600px) {
  .cs-chip span { padding: 0 12px; }
  .cs-fields { grid-template-columns: minmax(0, 1fr); }
  .cs-pills { display: flex; }
  .cs-pills label { flex: 1; }
  .cs-pills span { justify-content: center; padding: 0 8px; }
}
</style>"""


def jobs():
    js = f"const s=require({json.dumps(str(ROOT / 'assets' / 'cleaning-sheet.js'))});process.stdout.write(JSON.stringify([s.groups,s.jobs]))"
    return json.loads(subprocess.run(["node", "-e", js], check=True, capture_output=True, text=True).stdout)


def chips():
    groups, all_jobs = jobs()
    out = []
    for key, title, _ in groups:
        items = "".join(
            f'\n            <label class="cs-chip"><input type="checkbox" value="{html.escape(j[0])}" autocomplete="off"{" checked" if j[1] else ""}><span>{html.escape(j[0])}</span></label>'
            for j in all_jobs[key])
        out.append(f"""
        <div class="cs-group" data-group="{key}">
          <h3>{title}</h3>
          <div class="cs-chips">{items}
            <button type="button" class="cs-add" aria-label="Add your own job, {title.lower()}">Add your own</button>
          </div>
        </div>""")
    return "".join(out)


def gate():
    g = P.gate("maker", "Get my schedule", NOTE, offer=True)
    g, n = re.subn(r'(<div style="[^"]*">&#10003; Your PDF is downloading\.</div>)',
                   lambda m: m.group(1) + "\n            " + row("blueroll-kitchen-cleaning-schedule", "blueroll-kitchen-cleaning-schedule.pdf"), g)
    assert n == 1
    return g.replace(">Send me the PDF<", ">Send me the files<")


def band():
    return f"""<!-- maker -->
<section class="tp-band tp-white" id="your-kitchen">
  <div class="tp-wrap">
    {CSS}
    <div class="cs" id="cs">
      <div class="cs-form">
        <h2>Make a cleaning schedule for your kitchen</h2>
        <p>Tap what you have and the sheet changes as you go. The second page says how to clean each thing and what to watch out for.</p>{chips()}
        <div class="cs-fields">
          <div><label for="cs-business">Business name</label><input type="text" id="cs-business" maxlength="60" autocomplete="organization"></div>
          <div><label for="cs-detergent">Your detergent</label><input type="text" id="cs-detergent" maxlength="60" autocomplete="off"></div>
          <div><label for="cs-sanitiser">Sanitiser, contact time</label><input type="text" id="cs-sanitiser" maxlength="60" autocomplete="off"></div>
        </div>
      </div>
      <div class="cs-side">
        <div class="cs-pills"><label><input type="radio" name="cs-side" value="week" autocomplete="off" checked><span>Weekly sheet</span></label><label><input type="radio" name="cs-side" value="how" autocomplete="off"><span>How to clean</span></label></div>
        <div class="cs-view tp-sheet"><img src="/uploads/cleaning-uk-page-1.png?v={P.IMG_V}" width="1240" height="1755" alt="Blank weekly kitchen cleaning schedule" loading="lazy"></div>
        <p class="cs-pages" aria-live="polite"></p>
      </div>
      <div class="cs-get">
      {gate()}
      </div>
    </div>
    <script src="/assets/sheet-core.js?v={V}" defer></script>
    <script src="/assets/cleaning-sheet.js?v={V}" defer></script>
  </div>
</section>
<!-- /maker -->"""


def main():
    page = PAGE.read_text()
    page, n = re.subn(r"<!-- maker -->.*?<!-- /maker -->", lambda m: band(), page, flags=re.S)
    assert n == 1, "no <!-- maker --> marks on the page"
    assert "—" not in band()
    PAGE.write_text(page)
    print("wrote the maker on", PAGE.name)


if __name__ == "__main__":
    main()
