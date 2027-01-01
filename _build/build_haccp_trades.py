#!/usr/bin/env python3
"""HACCP plans for butchers and for catering: an A4 PDF (the plan, a blank plan, the daily record, a filled record),
Word, Excel and the landing page. The texts are in haccp_trades.py, the record sheets work as in build_log_templates.py.
Run from the repo root:

    python3 _build/build_haccp_trades.py            everything
    python3 _build/build_haccp_trades.py --pdf | --office | --shots | --pages   one part
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cleaning_pages as W  # noqa: E402
import build_cleaning_pdfs as P  # noqa: E402
import build_log_templates as T  # noqa: E402
import office_files as X  # noqa: E402
import office_pages as O  # noqa: E402
from haccp_trades import TRADES  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.formatting.rule import FormulaRule  # noqa: E402

E = P.E
HEADS = X.PLAN_HEADS
META = ("Business", "Written by", "Date")
BLANK_LEAD = "One row for every step. Write what could go wrong, the safe limit, how you check it and what you do."
CSS = T.CSS + """
table.plan th { font-size: 8pt; } table.plan td { height: 17mm; font-size: 8pt; line-height: 1.32; padding: 1mm 1.5mm; }
table.plan td.item { font-size: 8.3pt; } table.plan td:last-child { color: #454b53; }
table.dense td.say { font-size: 12pt; }
"""


def steps(t):
    return [[f"{i}. {r[0]}"] + list(r[1:]) for i, r in enumerate(t["plan"], start=1)]


def pdf_plan(t, blank):
    grp = "<colgroup>" + "".join(f'<col style="width:{w}%">' for w in (13.5, 18, 19.5, 19.5, 18.5, 11)) + "</colgroup>"
    th = "".join(f'<th class="{"v" if i else ""}">{E(h)}</th>' for i, h in enumerate(HEADS))
    rows = "".join('<tr class="w">' + "".join(f'<td class="{"v" if i else "item"}">{"" if blank and i else E(v)}</td>' for i, v in enumerate(r)) + "</tr>"
                   for r in steps(t))
    table = f'<table class="plan">{grp}<thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table>'
    return P.page(P.head(E(t["plan_title"]), E(BLANK_LEAD if blank else t["plan_lead"])), P.fields(*((m, "") for m in META)), P.grow(table),
                  P.foot(t["page"]["crumb"]))


def build_pdf(t):
    day = t["sheets"][0]
    out = W.ROOT / f'{t["stem"]}.pdf'
    P.render([pdf_plan(t, False), pdf_plan(t, True), T.pdf_page(t, day, False), T.pdf_page(t, day, True)], "A4", "210mm", "297mm", out,
             f'{t["page"]["crumb"]} (UK) | Blueroll', extra_css=CSS)
    P.previews(out, t["img"])


def xl_plan(wb, t, blank):
    ws = wb.create_sheet("Blank plan" if blank else "HACCP plan")
    row = X.xl_head(ws, t["plan_title"] + (": blank" if blank else ""), BLANK_LEAD if blank else t["plan_lead"], 6, [(m, "") for m in META])
    rows = [r[:1] + [""] * 5 for r in steps(t)] if blank else steps(t)
    X.xl_table(ws, row, HEADS, [24, 36, 38, 38, 38, 18], rows + [[""] * 6] * 2, hand_from=2 if blank else None, height=44 if blank else 20)
    ws.page_setup.fitToHeight = 1


def build_xlsx(t):
    day = t["sheets"][0]
    wb = Workbook()
    wb.remove(wb.active)
    xl_plan(wb, t, False)
    for tab, example in ((day["tab"], False), ("Filled example", True)):
        ws, first, last = T.xl_sheet(t, wb, day, tab, example)
        rule = lambda rng, f, fill: ws.conditional_formatting.add(rng, FormulaRule(formula=[f], fill=fill))  # noqa: E731,B023
        if t["key"] == "butcher":
            r0 = first + 1  # the first row is the "Temperatures" heading
            rule(f"B{r0}:H{r0 + 6}", f'AND(ISNUMBER(B{r0}),B{r0}>IF(LEFT($A{r0},7)="Freezer",-18,8))', X.RED)
            rule(f"B{r0}:H{r0 + 6}", f"ISNUMBER(B{r0})", X.OK)
            rule(f"B{r0 + 7}:H{last}", f'B{r0 + 7}="✗"', X.RED)
            for r in range(r0, r0 + 7):
                for c in range(2, 9):
                    ws.cell(row=r, column=c).number_format = "0.0" if "Freezer" not in ws.cell(row=r, column=1).value else "0"
        else:
            for c in "DF":
                rule(f"{c}{first}:{c}{last}", f'AND(ISNUMBER({c}{first}),$B{first}="Cold",{c}{first}>8)', X.RED)
                rule(f"{c}{first}:{c}{last}", f'AND(ISNUMBER({c}{first}),$B{first}="Hot",{c}{first}<63)', X.RED)
                rule(f"{c}{first}:{c}{last}", f'AND(ISNUMBER({c}{first}),$B{first}<>"")', X.OK)
        label, n = day["write"]
        at = ws.max_row + 2
        X.xl_notes(ws, at, [(label, day["ex_write"].replace("<br>", " ") if example else "")], len(day["cols"]))
        ws.row_dimensions[at].height = 34 if example else 18
        if not example:
            for r in range(at + 1, at + 1 + n):
                ws.row_dimensions[r].height = 22
                for c in range(1, len(day["cols"]) + 1):
                    ws.cell(row=r, column=c).border = X.Border(bottom=X.Side(style="thin", color="9AA19D"))
    xl_plan(wb, t, True)
    X.xl_howto(wb, t["xl_steps"], [(n, u) for n, u, _ in t["page"]["sources"]], T.SITE + t["page"]["file"])
    X.xl_save(wb, t["stem"], t["page"]["crumb"])


def build_docx(t):
    day, p = t["sheets"][0], t["page"]
    d = X.dx_new(p["crumb"], margin=13)
    X.dx_title(d, t["plan_title"], t["plan_lead"], [(m, "") for m in META])
    widths = [26, 34, 36, 36, 35, 20]
    X.dx_table(d, HEADS, widths, steps(t), size=8, height=22, head_height=8)
    T.docx_sheets(d, ((day, False), (day, True)), new_page=True)
    X.dx_title(d, t["plan_title"] + ": blank", BLANK_LEAD, [(m, "") for m in META], new_page=True)
    X.dx_table(d, HEADS, widths, [r[:1] for r in steps(t)], size=8, height=20, head_height=8)
    X.dx_sources(d, [(n, u) for n, u, _ in p["sources"]], T.SITE + p["file"])
    X.dx_save(d, t["stem"])


def config(t):
    cfg = T.config(t)
    p, (use, scale, law, excel, app) = t["page"], cfg["sections"]
    use["sheet"], law["sheet"] = 4, 3
    table = {"type": "plan", "id": "plan", "h2": p["table_h2"], "intro": [("p", p["table_p"])], "heads": HEADS[:5],
             "rows": [[E(v) for v in r[:5]] for r in steps(t)]}
    cfg["bridge"] = "These same checks save themselves in Blueroll"
    cfg["sections"] = [table, use, scale, law, excel, app]
    return cfg


def main():
    want = set(sys.argv[1:])
    for t in TRADES:
        O.SHOTS[t["stem"]] = ("HACCP plan", t["xl_alt"])
        if not want or "--pdf" in want:
            build_pdf(t)
        if not want or "--office" in want:
            build_xlsx(t)
            build_docx(t)
        if not want or "--shots" in want:
            O.shot(t["stem"], "HACCP plan")
    if not want or "--pages" in want:
        W.build([config(t) for t in TRADES])


if __name__ == "__main__":
    main()
