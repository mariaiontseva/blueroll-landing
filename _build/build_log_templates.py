#!/usr/bin/env python3
"""UK record sheets. 13 December 2026: deliveries, food waste, probe calibration, pest control, staff training.
20 December 2026: dishwasher, grease trap, ice machine, prep list, food safety policy.

For each one: an A4 PDF (blank sheet, filled example, second sheet), its previews, an Excel file, a Word file and the
landing page. What is on them is in log_templates.py and log_templates_2.py. The look comes from build_cleaning_pdfs.py (PDF),
office_files.py (Excel, Word) and build_cleaning_pages.py (page). Run from the repo root:

    python3 _build/build_log_templates.py            everything
    python3 _build/build_log_templates.py --pdf      the PDFs and previews
    python3 _build/build_log_templates.py --office   the Excel and Word files (then recalculate the .xlsx)
    python3 _build/build_log_templates.py --shots    the pictures of the Excel sheets
    python3 _build/build_log_templates.py --pages    the pages

Add the keys of some sheets to build only those: python3 _build/build_log_templates.py dish ice --pages
"""
import datetime as dt
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cleaning_pages as W  # noqa: E402
import build_cleaning_pdfs as P  # noqa: E402
import office_files as X  # noqa: E402
import log_templates_2  # noqa: E402
import office_pages as O  # noqa: E402
from log_templates import MANAGER  # noqa: E402
from log_templates import TEMPLATES as FIRST_SET  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.chart import BarChart, Reference  # noqa: E402
from openpyxl.chart.label import DataLabelList  # noqa: E402
from openpyxl.formatting.rule import FormulaRule  # noqa: E402
from openpyxl.utils import get_column_letter as L  # noqa: E402
from openpyxl.worksheet.datavalidation import DataValidation  # noqa: E402

E = P.E
SITE = "https://blueroll.app/"
TEMPLATES = FIRST_SET + log_templates_2.TEMPLATES
FILLS = {"red": X.RED, "amber": X.AMBER, "ok": X.OK}


def centre(kind, width):
    return kind in ("c", "n", "n2", "g", "q") or (kind.startswith("pick") and width <= 12)


def is_sec(r):
    return isinstance(r, tuple) and r and r[0] == "sec"


def form(sheet):
    """A sheet whose first column is printed: topics, reasons or a week of checks."""
    return bool(sheet.get("fixed") or sheet.get("labels") or sheet.get("grid"))


def lock(sheet):
    """How many columns at the front are part of the form: not written by hand."""
    return sheet.get("lock", 1) if form(sheet) else 0


def form_rows(sheet, example):
    if sheet.get("fixed"):
        return sheet["fixed"](example)
    if sheet.get("grid"):
        return [r if example or is_sec(r) else (r[0],) for r in sheet["grid"]]
    return [(x,) for x in sheet["labels"]]


def neg(v):
    """A real minus sign in front of a printed number."""
    return re.sub(r"^-(?=\d)", "−", v)


def total(sheet):
    """The last line of the waste example: kilograms and pounds added up from the rows."""
    kg, cost = sum(float(r[2]) for r in sheet["rows"]), sum(float(r[4]) for r in sheet["rows"])
    return ("Total", "", f"{kg:.1f}", "", f"{cost:.2f}", "", "")


# ================================================================ PDF

CSS = """
th, td { padding-left: 1.6mm; padding-right: 1.6mm; }
th { font-size: 8.3pt; line-height: 1.2; }
td.say { font-family: 'Caveat', cursive; font-size: 12pt; line-height: 1.02; color: #1d3a8a; white-space: normal; padding-top: .8mm; padding-bottom: .8mm; }
td.say.c { text-align: center; padding-left: .5mm; padding-right: .5mm; }
td.low { color: #b42318; background: #fbe3df; }
table.dense td { height: 6.5mm; padding-top: .3mm; padding-bottom: .3mm; } table.dense tr.sec td { height: 5.7mm; }
td.tot { font-weight: 700; border-top: 1.4px solid #11523a; }
.rule { display: flex; flex-wrap: wrap; gap: 3mm; margin-top: 3mm; flex: none; }
.rule > div { flex: 1 1 30%; border: 1px solid #d9dedb; border-radius: 2mm; padding: 2mm 3mm; font-size: 8.2pt; line-height: 1.36; color: #2e333a; }
.rule b { display: block; font-size: 8.7pt; color: #16181d; margin-bottom: .5mm; }
.rule.one > div { flex-basis: 100%; }
.rule.one b { display: inline; margin-right: 1mm; }
"""


def pdf_table(sheet, rows, filled):
    cols = sheet["cols"]
    tot = sum(c[1] for c in cols)
    grp = "<colgroup>" + "".join(f'<col style="width:{w / tot * 100:.2f}%">' for _, w, _ in cols) + "</colgroup>"
    centred = [centre(k, w) for _, w, k in cols]
    th = "".join(f'<th class="{"v" if i else ""}{" c" if centred[i] else ""}">{E(h)}</th>' for i, (h, _, _) in enumerate(cols))
    printed = form(sheet)  # the first column is part of the form
    out = []
    for r in rows:
        if is_sec(r):
            out.append(f'<tr class="sec"><td colspan="{len(cols)}">{E(r[1])}</td></tr>')
            continue
        is_total = bool(r) and r[0] == "Total"
        bad = bool(r) and not is_total and not printed and sheet["bad"](r)
        tds = []
        for i in range(len(cols)):
            v = neg(r[i]) if i < len(r) and r[i] else ""
            if cols[i][2] == "n2" and v:
                v = "£" + v
            cls = ["v"] if i else []
            if i == 0 and printed or is_total and i == 0:
                cls.append("item")
            elif v and i >= lock(sheet):
                cls.append("say")
            if centred[i]:
                cls.append("c")
            if bad and i in sheet.get("red", ()) or filled and r and (r[0], i) in sheet.get("low", ()):
                cls.append("low")
            if is_total:
                cls.append("tot")
            tds.append(f'<td class="{" ".join(cls)}">{E(v)}</td>')
        out.append('<tr class="w">' + "".join(tds) + "</tr>")
    return f'<table{" class=dense" if sheet.get("dense") else ""}>{grp}<thead><tr>{th}</tr></thead><tbody>{"".join(out)}</tbody></table>'


def pdf_notes(notes):
    one = " one" if len(notes) == 1 else ""
    return f'<div class="rule{one}">' + "".join(f"<div><b>{E(a)}{':' if one else ''}</b>{E(b[:1].upper() + b[1:])}</div>" for a, b in notes) + "</div>"


def pdf_page(t, sheet, example):
    n = len(sheet["cols"])
    if form(sheet):
        rows = form_rows(sheet, example)
    else:
        rows = list(sheet["rows"]) if example else []
        rows += [()] * (sheet["blank"] - len(rows) - (1 if sheet.get("total") else 0))
        if sheet.get("total"):
            rows.append(total(sheet) if example else ("Total",) + ("",) * (n - 1))
    meta = list(zip(sheet["meta"], sheet["ex_meta"] if example else [""] * len(sheet["meta"])))
    parts = [P.head(E(sheet["title"]), E(sheet["ex_lead"] if example else sheet["lead"])), P.fields(*meta), P.grow(pdf_table(sheet, rows, example))] + ([P.write(*sheet["write"], sheet.get("ex_write", "") if example else "")] if sheet.get("write") else []) + [pdf_notes(sheet["notes"])]
    if sheet.get("sign"):
        signs = sheet.get("signs") or [("Checked by (manager)", MANAGER), ("Date", sheet.get("ex_signed", ""))]
        parts.append(P.fields(*[(a, b if example else "") for a, b in signs]))
    return P.page(*parts, P.foot(t["page"]["crumb"].lower().replace("haccp", "HACCP")))


def build_pdf(t):
    a, b = t["sheets"]
    out = W.ROOT / f'{t["stem"]}.pdf'
    P.render([pdf_page(t, a, False), pdf_page(t, a, True), pdf_page(t, b, False)], "A4", "210mm", "297mm", out,
             f'{t["page"]["crumb"]} (UK) | Blueroll', extra_css=CSS)
    P.previews(out, t["img"])


# ================================================================ Excel

def xl_value(v, kind, date=None):
    if v in ("", None):
        return None
    if kind == "g":  # a week grid: temperatures are numbers, ticks and initials are text
        return float(v) if re.fullmatch(r"-?[\d.]+", v) else v
    if kind == "d":  # a real date, so that Excel can tell when it has passed
        return dt.datetime.strptime(v, "%d %b %Y").date()
    if kind == "q":
        return float(v) if "." in v else int(v)
    return float(v) if kind in ("n", "n2") else v


def xl_rules(t, ws, first, last, ncols):
    """Drop-downs, number formats and the colours that warn."""
    sheet = next(s for s in t["sheets"] if s["tab"] == ws.title or ws.title == "Filled example" and s is t["sheets"][0])
    for i, (_, _, kind) in enumerate(sheet["cols"], start=1):
        rng = f"{L(i)}{first}:{L(i)}{last}"
        if kind.startswith("pick") and not (t["key"] == "probe" and i == 5):
            dv = DataValidation(type="list", formula1='"' + ",".join(kind[5:].split("|")) + '"', allow_blank=True, showErrorMessage=False)
            ws.add_data_validation(dv)
            dv.add(rng)
        for r in range(first, last + 1):
            if kind == "n":
                ws.cell(row=r, column=i).number_format = "0.0"
            elif kind == "n2":
                ws.cell(row=r, column=i).number_format = "0.00"
            elif kind == "d":
                ws.cell(row=r, column=i).number_format = "d mmm yyyy"
    for rule_ in sheet.get("colour", ()):
        if len(rule_) == 4 and ws.title == "Filled example":
            continue
        a, b = rule_[0].split(":")
        where = {"f": first, "l": last, "r": first}
        ws.conditional_formatting.add(f"{a}{first}:{b}{last}", FormulaRule(formula=[rule_[1].format(**where)], fill=FILLS[rule_[2]]))
    for col, f in sheet.get("formula", {}).items():
        for r in range(first, last + 1):
            ws.cell(row=r, column=col, value=f.format(r=r)).font = X.F(10, True)
    row = f"A{first}:{L(ncols)}{last}"
    rule = lambda rng, f, fill: ws.conditional_formatting.add(rng, FormulaRule(formula=[f], fill=fill))  # noqa: E731
    f = first
    if t["key"] == "delivery" and sheet is t["sheets"][0]:
        rule(f"E{f}:E{last}", f'AND(ISNUMBER($E{f}),$D{f}="Chilled",$E{f}>8)', X.RED)
        rule(f"E{f}:E{last}", f'AND(ISNUMBER($E{f}),$D{f}="Frozen",$E{f}>-18)', X.RED)
        rule(f"E{f}:E{last}", f'AND(ISNUMBER($E{f}),OR($D{f}="Chilled",$D{f}="Frozen"))', X.OK)
        rule(f"F{f}:G{last}", f'F{f}="✗"', X.RED)
        rule(f"H{f}:H{last}", f'OR($H{f}="No",$H{f}="Part")', X.AMBER)
    if t["key"] == "probe" and sheet is t["sheets"][0]:
        rule(f"C{f}:C{last}", f"AND(ISNUMBER($C{f}),OR($C{f}<-1,$C{f}>1))", X.RED)
        rule(f"D{f}:D{last}", f"AND(ISNUMBER($D{f}),OR($D{f}<99,$D{f}>101))", X.RED)
        rule(f"E{f}:E{last}", f'$E{f}="No"', X.RED)
        rule(f"E{f}:E{last}", f'$E{f}="Yes"', X.OK)
    if t["key"] == "pest" and sheet is t["sheets"][0]:
        rule(row, f'$C{f}="Yes"', X.AMBER)
    if t["key"] == "training":
        if sheet is t["sheets"][0]:
            rule(f"B{f}:D{last}", f'AND(B{f}<>"",$B{f}<>"")', X.OK)
        else:
            rule(f"H{f}:H{last}", f"AND(ISNUMBER($H{f}),$H{f}<TODAY())", X.RED)
            rule(f"H{f}:H{last}", f"AND(ISNUMBER($H{f}),$H{f}<=TODAY()+30)", X.AMBER)


def xl_totals(ws, row, sheet, log, first, last, widths_cols, dates=None, chart_at=None):
    """Kilograms and pounds for each reason, from the log, and a bar chart of the pounds."""
    cr, ck, cc, cd = (f"'{log}'!${c}${first}:${c}${last}" for c in ("D", "C", "E", "A"))
    lo, hi = dates or ("", "")
    when = f',{cd},">="&IF({lo}="",0,{lo}),{cd},"<="&IF({hi}="",99999,{hi})' if dates else ""

    def count(col, r):
        """Without dates at the top every line counts, also one with no date in it."""
        plain = f"SUMIFS({col},{cr},{L(label)}{r})"
        return f"=IF(COUNT({lo},{hi})=0,{plain},SUMIFS({col},{cr},{L(label)}{r}{when}))" if dates else f"={plain}"

    label, kg, cost = widths_cols
    labels = [x for x in sheet["labels"] if x != "Total"]
    for i, name in enumerate(labels + ["Total"]):
        r = row + i
        c = ws.cell(row=r, column=label, value=name)
        c.font = X.F(10, True)
        if name == "Total":
            ws.cell(row=r, column=kg, value=f"=SUM({L(kg)}{row}:{L(kg)}{r - 1})")
            ws.cell(row=r, column=cost, value=f"=SUM({L(cost)}{row}:{L(cost)}{r - 1})")
        else:
            ws.cell(row=r, column=kg, value=count(ck, r))
            ws.cell(row=r, column=cost, value=count(cc, r))
        ws.cell(row=r, column=kg).number_format = '0.0;-0.0;"-"'
        ws.cell(row=r, column=cost).number_format = '£0.00;-£0.00;"-"'
        for col in (kg, cost):
            ws.cell(row=r, column=col).font = X.F(10, name == "Total")
            ws.cell(row=r, column=col).alignment = X._al("center", vertical="center")
    ch = BarChart()
    ch.type, ch.style, ch.gapWidth = "bar", 10, 45
    ch.roundedCorners = False
    ch.title, ch.legend = "Cost by reason, £", None
    ch.title.overlay = False
    ch.add_data(Reference(ws, min_col=cost, min_row=row, max_row=row + len(labels) - 1), titles_from_data=False)
    ch.set_categories(Reference(ws, min_col=label, min_row=row, max_row=row + len(labels) - 1))
    s = ch.series[0]
    s.graphicalProperties.solidFill = "1F7A52"
    s.dLbls = DataLabelList()
    s.dLbls.showVal, s.dLbls.showSerName, s.dLbls.showCatName, s.dLbls.showLegendKey = True, False, False, False
    s.dLbls.numFmt = "£0.00"
    ch.x_axis.delete, ch.y_axis.delete = False, True
    ch.x_axis.scaling.orientation = "maxMin"
    ch.y_axis.majorGridlines = None
    ch.y_axis.scaling.min = 0
    if not dates:
        ch.y_axis.scaling.max = 18  # room for the longest label next to its bar
    ch.width, ch.height = chart_at[1]
    ws.add_chart(ch, chart_at[0])
    return row + len(labels) + 1


def xl_sheet(t, wb, sheet, tab, example):
    ws = wb.create_sheet(tab)
    cols, n = sheet["cols"], len(sheet["cols"])
    wide = not sheet.get("portrait")
    meta = list(zip(sheet["meta"], sheet["ex_meta"] if example else [""] * len(sheet["meta"])))
    row = X.xl_head(ws, sheet["title"] + (": filled example" if example else ""), sheet["ex_lead"] if example else sheet["xl_lead"] if sheet.get("xl_lead") else sheet["lead"], n, meta, landscape=wide)
    if example or sheet.get("xl_one"):  # xl_one: the blank sheet prints on one page too
        ws.page_setup.fitToHeight = 1
    if "xl_number" in sheet:  # compared with the readings below
        c = ws.cell(row=3 + sheet["xl_number"], column=2)
        c.value, c.alignment = float(c.value) if c.value else None, X._al("left", vertical="center")
    kinds = [c[2] for c in cols]
    if form(sheet):
        src = form_rows(sheet, example)
    else:
        src = list(sheet["rows"]) if example else []
        src += [()] * (0 if example else sheet.get("xl_blank", max(40, sheet["blank"])))
    rows = [[r[1]] if is_sec(r) else [xl_value(r[i], kinds[i]) if i < len(r) else None for i in range(n)] for r in src]
    aligns = ["center" if centre(k, w) else "left" if k == "d" else None for _, w, k in cols]
    printed = form(sheet)
    widths = [round(c[1] * sheet.get("xl_scale", 1.3), 1) for c in cols]
    widths[0] = max(widths[0], max(len(m) for m in sheet["meta"]) * 1.1 + 3)  # the labels above the table sit in column A
    if t["key"] == "waste" and sheet is t["sheets"][0]:  # real dates, so the totals can be limited to a week or a month
        for r in rows:
            if r[0]:
                r[0] = dt.date(2026, 11, int(r[0].split()[1]))
    first, last = X.xl_table(ws, row, [c[0] for c in cols], widths, rows, aligns, hand_from=lock(sheet) + 1, height=sheet.get("xl_height", 20), hand=True)
    for k, r in enumerate(src):
        if is_sec(r):
            ws.merge_cells(start_row=first + k, start_column=1, end_row=first + k, end_column=n)
            ws.cell(row=first + k, column=1).fill, ws.cell(row=first + k, column=1).font = X.FILL("EFF6F2"), X.F(10, True, X.GREEN)
    if t["key"] == "waste" and sheet is t["sheets"][0]:
        for r in range(first, last + 1):
            ws.cell(row=r, column=1).number_format = "ddd d mmm"
    if t["key"] == "probe" and sheet is t["sheets"][0]:
        for r in range(first, last + 1):
            ws.cell(row=r, column=5, value=f'=IF(COUNT(C{r}:D{r})<2,"",IF(AND(C{r}>=-1,C{r}<=1,D{r}>=99,D{r}<=101),"Yes","No"))').font = X.F(10, True)
    if t["key"] == "training" and sheet is t["sheets"][1]:
        for r in range(first, last + 1):
            for c in (3, 8):
                ws.cell(row=r, column=c).number_format = "d mmm yyyy"
    xl_rules(t, ws, first, last, n)
    end = last + 2
    if sheet.get("total") and example:  # the totals right under the example, so the file shows what it does
        head = end
        for c, v in ((1, "Why it was thrown away"), (3, "Kg"), (5, "Cost £")):
            ws.cell(row=head, column=c, value=v).font = X.F(10, True)
            ws.cell(row=head, column=c).alignment = X._al("center" if c > 1 else None, vertical="center")
        for c in range(1, 6):
            ws.cell(row=head, column=c).fill = X.FILL("E7EFEA")
        totals = t["sheets"][1]
        end = xl_totals(ws, head + 1, totals, ws.title, first, last, (1, 3, 5), chart_at=(f"F{head}", (8.6, 6.1))) + 1
        for r in range(head, end - 1):
            ws.row_dimensions[r].height = 22
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
            ws.cell(row=r, column=1).alignment = X._al(vertical="center")
            for c in range(1, 6):
                ws.cell(row=r, column=c).border = X.Border(bottom=X.Side(style="thin", color="C9D1CC"))
    for a, b in sheet.get("signs", ()):
        ws.cell(row=end, column=1, value=a).font = X.F(10, True)
        ws.cell(row=end, column=1).alignment = X._al(vertical="center")
        ws.cell(row=end, column=2, value=b if example else None).font = X.F(10, color=X.HAND)
        ws.cell(row=end, column=2).border = X.Border(bottom=X.Side(style="thin", color="9AA19D"))
        ws.row_dimensions[end].height = 22
        end += 1
    X.xl_notes(ws, end + (1 if sheet.get("signs") else 0), sheet["notes"], n)
    return ws, first, last


def xl_totals_tab(t, wb, log, first, last):
    """Food waste: the Totals tab counts from the log, for the dates typed at the top."""
    sheet = t["sheets"][1]
    ws = wb.create_sheet(sheet["tab"])
    row = X.xl_head(ws, "Food waste totals", "The numbers come from the Food waste log tab. Type two dates to see one week or one month, or leave them empty to see everything.", 4,
                    [("From date", ""), ("To date", "")], landscape=False)
    for r in (3, 4):
        ws.cell(row=r, column=2).number_format = "d mmm yyyy"
    heads = ["Why it was thrown away", "Kg", "Cost £", "What you will change next"]
    f, l = X.xl_table(ws, row, heads, [30, 14, 14, 44], [[None] * 4 for _ in sheet["labels"]], [None, "center", "center", None], hand_from=4, height=24, hand=True)
    xl_totals(ws, f, sheet, log, first, last, (1, 2, 3), dates=("$B$3", "$B$4"), chart_at=(f"A{l + 2}", (19.2, 7.5)))
    X.xl_notes(ws, l + 18, sheet["notes"], 4)


def build_xlsx(t):
    wb = Workbook()
    wb.remove(wb.active)
    a, b = t["sheets"]
    ws, first, last = xl_sheet(t, wb, a, a["tab"], False)
    if t["key"] == "waste":
        xl_totals_tab(t, wb, a["tab"], first, last)
    else:
        xl_sheet(t, wb, b, b["tab"], False)
    xl_sheet(t, wb, a, "Filled example", True)
    X.xl_howto(wb, t["xl_steps"], [(n, u) for n, u, _ in t["page"]["sources"]], SITE + t["page"]["file"])
    X.xl_save(wb, t["stem"], t["page"]["crumb"])


# ================================================================ Word

def docx_sheets(d, pairs, new_page=False):
    for k, (sheet, example) in enumerate(pairs):
        cols, n = sheet["cols"], len(sheet["cols"])
        meta = list(zip(sheet["meta"], sheet["ex_meta"] if example else [""] * len(sheet["meta"])))
        X.dx_title(d, sheet["title"] + (": filled example" if example else ""), sheet["ex_lead"] if example else sheet["lead"], meta, new_page=new_page or k > 0)
        printed = form(sheet)
        if form(sheet):
            src = form_rows(sheet, example)
        else:
            src = list(sheet["rows"]) if example else []
            src += [()] * ((sheet.get("dx_rows", 15) if not example else len(src) + 2) - len(src))
            if sheet.get("total"):
                src.append(total(sheet) if example else ("Total",))
        rows = [[r[1]] + [""] * (n - 1) if is_sec(r) else [neg(r[i]) if i < len(r) else "" for i in range(n)] for r in src]
        aligns = ["center" if centre(c[2], c[1]) else None for c in cols]
        tb = X.dx_table(d, [c[0] for c in cols], [c[1] for c in cols], rows, size=8 if n > 8 else 8.5, height=sheet.get("dx_height", 10.5), hand_from=lock(sheet), aligns=aligns, head_height=9)
        for i, r in enumerate(src, start=1):
            if is_sec(r):
                cells = tb.rows[i].cells
                m = cells[0].merge(cells[-1])
                for p in m.paragraphs[1:]:
                    p._p.getparent().remove(p._p)
                X._shade(m._tc.get_or_add_tcPr(), "EFF6F2")
                tb.rows[i].height = X.Mm(min(6, sheet.get("dx_height", 6)))
            elif r and r[0] == "Total":
                for run in tb.rows[i].cells[0].paragraphs[0].runs:
                    run.font.bold, run.font.color.rgb = True, X.RGBColor.from_string(X.INK)
            elif r and not printed and sheet.get("red") and sheet["bad"](r):
                for c in sheet["red"]:
                    X._shade(tb.rows[i].cells[c]._tc.get_or_add_tcPr(), "FBE3DF")
            if example and r:
                for name, c in sheet.get("low", ()):
                    if r[0] == name:
                        X._shade(tb.rows[i].cells[c]._tc.get_or_add_tcPr(), "FBE3DF")
        if sheet.get("write"):
            X.dx_lines(d, sheet["write"][0], sheet.get("ex_write", "").replace("<br>", " ") if example else "", lines=sheet["write"][1])
        if sheet.get("signs"):
            d.add_paragraph().paragraph_format.line_spacing = 0.5
            p = d.add_paragraph()
            for a, b in sheet["signs"]:
                X._run(p, a + ":  ", 10, True)
                X._run(p, (b if example else "_" * 16) + "      ", 10, color=X.HAND if example else "9AA19D")
        X.dx_notes(d, sheet["notes"], size=8.5)


def build_docx(t):
    a, b = t["sheets"]
    d = X.dx_new(t["page"]["crumb"], margin=13)
    docx_sheets(d, ((a, False), (a, True), (b, False)))
    X.dx_sources(d, [(n, u) for n, u, _ in t["page"]["sources"]], SITE + t["page"]["file"])
    X.dx_save(d, t["stem"])


# ================================================================ page

def config(t):
    p = t["page"]
    url = SITE + p["file"]
    h2, intro, stops = p["facts"]
    return {
        "file": p["file"], "url": url, "lang": "en-GB", "hreflang": False, "slug": p["slug"], "source": f'haccp-template:{p["slug"]}',
        "subject": f'New {p["crumb"].lower()} download (UK)', "pdf": f'{t["stem"]}.pdf', "img": t["img"], "files": t["stem"],
        "title": p["title"], "desc": p["desc"], "doc_name": f'{p["crumb"]} (UK)', "crumb": p["crumb"], "h1": p["h1"], "lede": p["lede"], "button": p["button"],
        "note": "The PDF downloads straight away. We also email you our full 22-page HACCP pack, then two short follow-ups. Unsubscribe anytime.",
        "offer": True, "date": t.get("date", "2026-12-13"), "chip": p["chip"], "bridge": "This same record saves itself in Blueroll", "alts": p["alts"],
        "sections": [
            {"type": "split", "sheet": 2, "h2": p["use_h2"], "blocks": [("ol", p["use"]), ("p", p["use_p"])]},
            {"type": "scale", "h2": h2, "intro": [("p", intro)], "stops": stops},
            {"type": "split", "sheet": 3, "h2": p["law_h2"], "blocks": p["law"]},
            O.section(t["stem"], p["excel_h2"], [("ul", p["excel"])]),
            {"type": "split", "shot": "checklists", "h2": "How Blueroll does it", "blocks": [
                ("p", p["app"]),
                ("p", 'It costs &pound;24.99 per site per month after a 14-day free trial, with no card needed, and we set it up for you, free. <a href="https://app.blueroll.app/">Start the free trial</a>.')]},
        ],
        "faq": p["faq"], "end_h2": p["end_h2"], "sources": p["sources"], "exit_h2": p["exit_h2"], "exit_p": p["exit_p"],
    }


def main():
    args = set(sys.argv[1:])
    want = {a for a in args if a.startswith("--")}
    chosen = [t for t in TEMPLATES if not args - want or t["key"] in args]
    everything = not want
    for t in TEMPLATES:
        O.SHOTS[t["stem"]] = ("Filled example", t["xl_alt"])
    for t in chosen:
        if everything or "--pdf" in want:
            build_pdf(t)
        if everything or "--office" in want:
            build_xlsx(t)
            build_docx(t)
        if everything or "--shots" in want:
            O.shot(t["stem"], "Filled example")
    if everything or "--pages" in want:
        W.build([config(t) for t in chosen])


if __name__ == "__main__":
    main()
