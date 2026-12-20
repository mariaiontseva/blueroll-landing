#!/usr/bin/env python3
"""Excel and Word versions of the free templates.

  blueroll-haccp-plan-template      UK  HACCP plan, filled cafe example, temperature log, quick reference
  blueroll-fridge-temperature-log   UK  weekly fridge and freezer log, cooking log, filled example
  blueroll-food-temperature-log     US  the same in degrees F
  blueroll-kitchen-cleaning-schedule       UK  weekly schedule, monthly log, filled example
  blueroll-restaurant-cleaning-checklist   US  daily checklist, weekly and monthly log, filled example

Each one is written as .xlsx and .docx next to the PDF of the same name. The rows, limits and examples are
imported from the PDF builders, so the three formats never disagree. The helpers here are shared with
build_log_templates.py and build_haccp_trades.py. Run from the repo root:

    python3 _build/office_files.py
"""
import html
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cleaning_pdfs as C  # noqa: E402
import build_haccp_pack as H  # noqa: E402
import build_temperature_pdfs as T  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GREEN, INK, MUTED, HAND = "11523A", "16181D", "5C626B", "1D3A8A"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def txt(s):
    """Plain text out of the builders' HTML."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", str(s or "")))).strip()


# ================================================================ Excel

_thin = Side(style="thin", color="C9D1CC")
BOX = Border(left=_thin, right=_thin, top=_thin, bottom=_thin)
F = lambda size=10, bold=False, color=INK, **k: Font(name="Arial", size=size, bold=bold, color=color, **k)  # noqa: E731
FILL = lambda c: PatternFill("solid", fgColor=c)  # noqa: E731
RED, AMBER, OK = FILL("F8D0CB"), FILL("FCE8C5"), FILL("DDF0E5")


def _al(h=None, **k):
    """Left-aligned cells get a small indent, so the text does not touch the border."""
    return Alignment(horizontal=h or "left", indent=0 if h == "center" else 1, wrap_text=True, **k)


def xl_head(ws, title, lead, ncols, meta=(), landscape=True, paper="A4"):
    """Green title band, one line of instructions, the fields to fill in. Returns the first free row."""
    ws.sheet_view.showGridLines = False
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    for c in range(1, ncols + 1):
        ws.cell(row=1, column=c).fill = FILL(GREEN)
    ws["A1"] = title
    ws["A1"].font = F(18, True, "FFFFFF")
    ws["A1"].alignment = Alignment(vertical="center", horizontal="left", indent=1)
    ws.row_dimensions[1].height = 36
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    ws["A2"] = lead
    ws["A2"].font = F(10, color=MUTED)
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="center", horizontal="left", indent=1)
    ws.row_dimensions[2].height = 32
    row = 3
    for label, value in meta:
        ws.cell(row=row, column=1, value=label).font = F(10, True)
        ws.cell(row=row, column=1).alignment = Alignment(vertical="center", horizontal="left", indent=1)
        end = min(ncols, 4)
        ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=end)
        ws.cell(row=row, column=2, value=value or None).font = F(10, color=HAND)
        for c in range(2, end + 1):
            ws.cell(row=row, column=c).border = Border(bottom=Side(style="thin", color="9AA19D"))
        ws.row_dimensions[row].height = 20
        row += 1
    ws.page_setup.orientation = "landscape" if landscape else "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4 if paper == "A4" else ws.PAPERSIZE_LETTER
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left = ws.page_margins.right = 0.4
    ws.page_margins.top = ws.page_margins.bottom = 0.5
    ws.oddFooter.left.text = "Blueroll free templates, blueroll.app"
    ws.oddFooter.right.text = "Page &P of &N"
    return row + 1


def xl_table(ws, row, heads, widths, rows, aligns=None, hand_from=None, height=20, hand=False):
    """Header plus rows with borders. Columns from hand_from on are the ones people fill in (blue)."""
    for i, (h, w) in enumerate(zip(heads, widths), start=1):
        c = ws.cell(row=row, column=i, value=h)
        c.fill, c.font, c.border = FILL("E7EFEA"), F(10, True), BOX
        c.alignment = _al((aligns or [None] * len(heads))[i - 1], vertical="center")
        ws.column_dimensions[L(i)].width = w
    ws.row_dimensions[row].height = 30
    for k, r in enumerate(rows, start=1):
        lines = 1
        for i, w in enumerate(widths, start=1):
            v = r[i - 1] if i <= len(r) else None
            c = ws.cell(row=row + k, column=i, value=v if v != "" else None)
            filled = hand_from is not None and i >= hand_from
            c.font = F(10, color=HAND if filled and (hand or v not in (None, "")) else INK, bold=(i == 1 and not filled))
            c.border = BOX
            c.alignment = _al((aligns or [None] * len(heads))[i - 1], vertical="center")
            if isinstance(v, str) and not v.startswith("="):
                lines = max(lines, -(-int(len(v) * 1.12) // max(1, int(w))))
        ws.row_dimensions[row + k].height = max(height, 13.5 * lines + 6)
    ws.freeze_panes = ws.cell(row=row + 1, column=1)
    ws.print_title_rows = f"{row}:{row}"
    return row + 1, row + len(rows)


def xl_notes(ws, row, notes, ncols):
    for label, text in notes:
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
        ws.cell(row=row, column=1, value=f"{label}{'' if label.endswith('?') else ':'} {text}" if label else text).font = F(9.5, color=MUTED)
        ws.cell(row=row, column=1).alignment = Alignment(wrap_text=True, vertical="top", horizontal="left", indent=1)
        total = sum(ws.column_dimensions[L(c)].width for c in range(1, ncols + 1))
        ws.row_dimensions[row].height = 14 * max(1, -(-int(len(label + text) * 1.0) // int(total))) + 4
        row += 1
    return row


def xl_howto(wb, steps, sources, page, extra=()):
    ws = wb.create_sheet("How to use")
    row = xl_head(ws, "How to use this file", "Type in the white cells. Everything else is already set up.", 2, landscape=False)
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 26, 92

    def line(a, b, link=None):
        nonlocal row
        ws.cell(row=row, column=1, value=a).font = F(10, True)
        ws.cell(row=row, column=1).alignment = Alignment(vertical="top", horizontal="left", indent=1, wrap_text=True)
        c = ws.cell(row=row, column=2, value=b)
        c.font = F(10, color="1F7A52", underline="single") if link else F(10)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        if link:
            c.hyperlink = link
        ws.row_dimensions[row].height = 14.5 * max(1, -(-len(b) // 92)) + 4
        row += 1

    for i, s in enumerate(steps, start=1):
        line(f"Step {i}", s)
    row += 1
    for a, b in extra:
        line(a, b)
    if extra:
        row += 1
    for name, url in sources:
        line("Source", name, url)
    line("This template online", page.replace("https://", ""), page)
    line("", "A record-keeping aid, not legal advice.")


def xl_save(wb, stem, title):
    wb.properties.creator = wb.properties.lastModifiedBy = "Blueroll"
    wb.properties.title = title
    wb.save(ROOT / f"{stem}.xlsx")
    print("built", f"{stem}.xlsx")


# ================================================================ Word

def _shade(el, color):
    shd = OxmlElement("w:shd")
    for k, v in (("val", "clear"), ("color", "auto"), ("fill", color)):
        shd.set(qn(f"w:{k}"), v)
    el.append(shd)


def _run(p, text, size=10.5, bold=False, color=INK):
    r = p.add_run(text)
    r.font.name, r.font.size, r.font.bold = "Arial", Pt(size), bold
    r.font.color.rgb = RGBColor.from_string(color)
    r._element.rPr.rFonts.set(qn("w:cs"), "Arial")
    return r


def dx_new(title, landscape=False, paper="A4", margin=14):
    d = Document()
    d.core_properties.author = d.core_properties.last_modified_by = "Blueroll"
    d.core_properties.title = title
    st = d.styles["Normal"]
    st.font.name, st.font.size = "Arial", Pt(10.5)
    st.paragraph_format.space_after = Pt(0)
    for name, size in (("Heading 1", 20), ("Heading 2", 12.5)):
        h = d.styles[name]
        h.font.name, h.font.size, h.font.bold, h.font.color.rgb = "Arial", Pt(size), True, RGBColor.from_string(INK)
        h.element.rPr.rFonts.set(qn("w:asciiTheme"), "")
        for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            h.element.rPr.rFonts.attrib.pop(qn(f"w:{a}"), None)
        h.element.rPr.rFonts.set(qn("w:ascii"), "Arial")
        h.element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
    s = d.sections[0]
    w, h = (Mm(210), Mm(297)) if paper == "A4" else (Mm(215.9), Mm(279.4))
    s.page_width, s.page_height = (h, w) if landscape else (w, h)
    s.orientation = WD_ORIENT.LANDSCAPE if landscape else WD_ORIENT.PORTRAIT
    s.left_margin = s.right_margin = Mm(margin)
    s.top_margin, s.bottom_margin = Mm(12), Mm(12)
    s.footer_distance = Mm(6)
    _run(s.footer.paragraphs[0], "Blueroll free templates, blueroll.app", 8, color=MUTED)
    d.inner = (s.page_width - s.left_margin - s.right_margin) / 36000  # mm
    return d


def dx_title(d, title, lead, meta=(), new_page=False):
    p = d.add_paragraph(style="Heading 1")
    if new_page:
        p.paragraph_format.page_break_before = True
    p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(0), Pt(9)
    p.paragraph_format.left_indent = p.paragraph_format.right_indent = Mm(1.8)
    ppr = p._p.get_or_add_pPr()
    b = OxmlElement("w:pBdr")
    for side in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{side}")
        for k, v in (("val", "single"), ("sz", "24"), ("space", "3"), ("color", GREEN)):
            e.set(qn(f"w:{k}"), v)
        b.append(e)
    ppr.append(b)
    _shade(ppr, GREEN)
    _run(p, title, 18, True, "FFFFFF")
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    _run(p, lead, 9.5, color=MUTED)
    if meta:
        n = len(meta)
        t = d.add_table(rows=1, cols=n)
        t.autofit = False
        for i, (label, value) in enumerate(meta):
            c = t.cell(0, i)
            c.width = Mm(d.inner / n)
            _run(c.paragraphs[0], label + ":  ", 10, True)
            _run(c.paragraphs[0], value or "_" * max(6, int(d.inner / n / 2.2) - len(label) - 4), 10,
                 color=HAND if value else "9AA19D")
        d.add_paragraph().paragraph_format.line_spacing = 0.6


def dx_table(d, heads, widths, rows, size=9, height=8, hand_from=None, aligns=None, bold_first=True, head_height=None):
    """widths are shares; they are scaled to the page."""
    total = sum(widths)
    mm = [w / total * d.inner for w in widths]
    t = d.add_table(rows=1 + len(rows), cols=len(heads))
    t.style, t.autofit, t.alignment = "Table Grid", False, WD_TABLE_ALIGNMENT.CENTER
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{side}")
        for k, v in (("val", "single"), ("sz", "4"), ("space", "0"), ("color", "B9C2BC")):
            b.set(qn(f"w:{k}"), v)
        borders.append(b)
    t._tbl.tblPr.append(borders)
    mar = OxmlElement("w:tblCellMar")
    for side, w in (("top", 35), ("left", 85), ("bottom", 35), ("right", 60)):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:w"), str(w))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    t._tbl.tblPr.append(mar)
    for i, col in enumerate(t.columns):
        col.width = Mm(mm[i])
    for ri, r in enumerate([heads] + [list(x) for x in rows]):
        row = t.rows[ri]
        row.height, row.height_rule = Mm(head_height if head_height and ri == 0 else height), WD_ROW_HEIGHT_RULE.AT_LEAST
        trpr = row._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        if ri == 0:
            trpr.append(OxmlElement("w:tblHeader"))
        for ci in range(len(heads)):
            c = row.cells[ci]
            c.width = Mm(mm[ci])
            c.vertical_alignment = 1
            v = r[ci] if ci < len(r) else ""
            p = c.paragraphs[0]
            if aligns and aligns[ci] == "center":
                p.alignment = 1
            if ri == 0:
                _shade(c._tc.get_or_add_tcPr(), "E7EFEA")
                _run(p, v, size, True)
            else:
                hand = hand_from is not None and ci >= hand_from
                _run(p, v or "", size, bold=bold_first and ci == 0 and not hand, color=HAND if hand else INK)
    return t


def dx_lines(d, label, value="", lines=2, size=9):
    """A labelled block: the filled text, or empty ruled lines to write on."""
    d.add_paragraph().paragraph_format.line_spacing = 0.5
    p = d.add_paragraph()
    _run(p, label, size, True)
    if value:
        p.paragraph_format.space_after = Pt(2)
        _run(d.add_paragraph(), value, size, color=HAND)
        return
    tb = d.add_table(rows=lines, cols=1)
    tb.autofit = False
    for row in tb.rows:
        row.height, row.height_rule = Mm(7.5), WD_ROW_HEIGHT_RULE.EXACTLY
        c = row.cells[0]
        c.width = Mm(d.inner)
        b = OxmlElement("w:tcBorders")
        e = OxmlElement("w:bottom")
        for k, v in (("val", "single"), ("sz", "4"), ("space", "0"), ("color", "9AA19D")):
            e.set(qn(f"w:{k}"), v)
        b.append(e)
        c._tc.get_or_add_tcPr().append(b)


def dx_notes(d, notes, size=9):
    d.add_paragraph().paragraph_format.line_spacing = 0.5
    for label, text in notes:
        p = d.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        if label:
            _run(p, label + (" " if label.endswith("?") else ". "), size, True)
        _run(p, text[:1].upper() + text[1:], size)


def dx_link(p, text, url, size=9):
    rid = p.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    r = _run(p, text, size, color="1F7A52")
    r.font.underline = True
    h.append(r._element)
    p._p.append(h)


def dx_sources(d, sources, page):
    d.add_paragraph().paragraph_format.line_spacing = 0.5
    for name, url in list(sources) + [("This template online", page)]:
        p = d.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        dx_link(p, name, url)


def dx_save(d, stem):
    d.save(ROOT / f"{stem}.docx")
    print("built", f"{stem}.docx")


# ================================================================ temperature logs

def num(v):
    """'&minus;18.4' -> -18.4; the circled reading keeps its first (out of range) value; ticks and initials stay text."""
    s = txt(v).replace("−", "-").replace("✓", "").strip()
    m = re.match(r"^-?\d+(\.\d+)?", s)
    return float(m.group(0)) if m else txt(v)


TEMP = {
    "uk": dict(stem="blueroll-fridge-temperature-log", unit="°C", paper="A4", title="Fridge temperature log",
               page="https://blueroll.app/fridge-temperature-log.html", business="Business", cafe="St James's Cafe", week="Week starting",
               week_v="Mon 16 Nov 2026", units=T.UK_UNITS, extra=T.UK_EXTRA, filled=T.UK_FILLED,
               limits=lambda u: (-18, -15) if "reezer" in u else (5, 8),
               limit_head="Limit °C", probe=(-1, 1),
               month=["Fridge 1", "Fridge 2", "Fridge 3", "Freezer"],
               boss="SR", ex_lead="Filled example, up to Thursday. Wednesday's 7.6°C is above the 5°C target, so the note says what was done.",
               word_notes=[("Fridges", "5°C or below is the target, 8°C is the legal limit in England, Wales and Northern Ireland."),
                           ("Freezers", "−18°C or below.")],
               lead="Type the number you read at opening and before close. Above the target turns amber, above the limit turns red.",
               notes=[("Fridges", "5°C or below is the target, 8°C is the legal limit in England, Wales and Northern Ireland."),
                      ("Freezers", "−18°C or below. The −15°C line only marks a freezer that needs attention; change it to suit you."),
                      ("Out of range", "Write what you did in the last column, then recheck.")],
               action={3: "Wed 16:10: 7.6°C, door propped open for a delivery. Shut it, probed the food at 4.8°C. Fridge at 4.2°C by 16:40. PK"},
               cook=[("Cooking, core", "75°C, or 70°C for 2 minutes"), ("Hot holding", "63°C or above"), ("Reheating", "75°C, in Scotland 82°C"),
                     ("Cooling", "into the fridge within 90 minutes"), ("Probe check", "−1°C to 1°C in iced water, 99°C to 101°C in boiling water")],
               sources=[("Food Standards Agency: chilling and freezing (GOV.UK)", "https://www.gov.uk/food-hygiene-businesses/chilling-and-freezing"),
                        ("Safer food, better business for caterers (GOV.UK)", "https://www.gov.uk/government/publications/safer-food-better-business-for-caterers")]),
    "us": dict(stem="blueroll-food-temperature-log", unit="°F", paper="letter", title="Cooler and freezer temperature log",
               page="https://blueroll.app/food-temperature-log.html", business="Restaurant", cafe="Main Street Diner", week="Week of",
               week_v="Mon, Nov 16, 2026", units=T.US_UNITS, extra=T.US_EXTRA, filled=T.US_FILLED,
               limits=lambda u: (0, 10) if "reezer" in u else (39, 41),
               limit_head="Limit °F", probe=(30, 34),
               boss="DL", ex_lead="Filled example, up to Thursday. Wednesday's 45°F is above the 41°F limit, so the note says what was done.",
               word_notes=[("Cold holding", "41°F or below (FDA Food Code)."), ("Freezers", "0°F or below is the usual target.")],
               lead="Type the number you read at opening and before close. Above the target turns amber, above the limit turns red.",
               notes=[("Cold holding", "41°F or below (FDA Food Code). The 39°F target leaves a margin; change it to suit you."),
                      ("Freezers", "0°F or below is the usual target. The 10°F line only marks a freezer that needs attention."),
                      ("Out of range", "Write what you did in the last column, then recheck.")],
               action={7: "Wed 3:15 pm: 45°F, lids left open through the lunch rush. Closed them, probed the pans at 40°F. Cooler at 39°F by 3:45 pm. JM"},
               cook=[("Poultry, stuffed foods", "165°F, under 1 second"), ("Ground beef and pork", "155°F for 17 seconds"),
                     ("Steaks, chops, fish, eggs", "145°F for 15 seconds"), ("Reheating for hot holding", "165°F for 15 seconds, within 2 hours"),
                     ("Hot holding", "135°F or above"), ("Cooling", "135°F to 70°F in 2 hours, to 41°F within 6 hours in total")],
               sources=[("FDA Food Code 2026", "https://www.fda.gov/food/fda-food-code/food-code-2026")]),
}


def temp_rows(k, example):
    rows = []
    for i, (u, _) in enumerate(k["units"]):
        name = txt(u).replace(" · ", ", ")
        tgt, lim = k["limits"](name)
        vals = [num(v) for v in k["filled"][i]] if example else []
        rows.append([name, tgt, lim] + vals + [""] * (7 - len(vals)) + ["", k["action"].get(i, "") if example else ""])
    return rows


def temp_xlsx(k):
    wb = Workbook()
    for example in (False, True):
        ws = wb.active if not example else wb.create_sheet("Filled example")
        ws.title = "Temperature log" if not example else "Filled example"
        meta = [(k["business"], k["cafe"] if example else ""), (k["week"], k["week_v"] if example else "")]
        row = xl_head(ws, k["title"] + (": filled example" if example else ""), k["lead"], 12, meta, paper=k["paper"])
        heads = ["Fridge or freezer", f"Target {k['unit']}", k["limit_head"]] + DAYS + ["Highest", "Out of range: what you did"]
        a, b = xl_table(ws, row, heads, [26, 9, 9] + [8] * 7 + [10, 44], temp_rows(k, example),
                        [None] + ["center"] * 10 + [None], hand_from=4)
        for r in range(a, b + 1):
            c = ws.cell(row=r, column=11, value=f'=IF(COUNT(D{r}:J{r})=0,"",MAX(D{r}:J{r}))')
            c.font, c.number_format = F(10, True), "0.0"
            for col in range(4, 11):
                ws.cell(row=r, column=col).number_format = "0.0"
            for col in (2, 3):
                ws.cell(row=r, column=col).font = F(10, color=MUTED)
            ws.cell(row=r, column=12).font = F(9.5, color=HAND)
        rng = f"D{a}:K{b}"
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f"AND(ISNUMBER(D{a}),D{a}>$C{a})"], fill=RED, stopIfTrue=True))
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f"AND(ISNUMBER(D{a}),D{a}>$B{a})"], fill=AMBER, stopIfTrue=True))
        r = b + 1
        lo, hi = k["probe"]
        n_units = len(k["units"])
        for j, (lab, tgt) in enumerate(k["extra"]):
            vals = [num(v) for v in k["filled"][n_units + j]] if example else []
            vals += [""] * (7 - len(vals))
            name = txt(lab).replace(" · ", ", ")
            for c, v in enumerate([name, txt(tgt), ""] + vals + ["", ""], start=1):
                cell = ws.cell(row=r, column=c, value=None if v == "" else v)
                cell.border, cell.font = BOX, F(10, bold=c == 1, color=HAND if c > 3 else MUTED if c > 1 else INK)
                cell.alignment = _al("center" if 1 < c < 12 else None, vertical="center")
            if tgt:
                ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
                ws.conditional_formatting.add(f"D{r}:J{r}", FormulaRule(formula=[f"AND(ISNUMBER(D{r}),OR(D{r}<{lo},D{r}>{hi}))"], fill=RED))
            ws.row_dimensions[r].height = 20
            r += 1
        for lab, val in (("Checked by (manager)", k["boss"]),):
            ws.cell(row=r + 1, column=1, value=lab).font = F(10, True)
            ws.cell(row=r + 1, column=1).alignment = Alignment(horizontal="left", indent=1)
            ws.merge_cells(start_row=r + 1, start_column=2, end_row=r + 1, end_column=4)
            ws.cell(row=r + 1, column=2, value=val if example else None).font = F(10, color=HAND)
            for c in (2, 3, 4):
                ws.cell(row=r + 1, column=c).border = Border(bottom=Side(style="thin", color="9AA19D"))
        xl_notes(ws, r + 3, k["notes"], 12)
        if not example:
            cw = wb.create_sheet("Cooking log")
            row2 = xl_head(cw, "Cooking, cooling and hot-holding log", "Probe the thickest part of the food. Write the temperature, the time, "
                           "and what you did if it was not safe.", 8, paper=k["paper"])
            a2, b2 = xl_table(cw, row2, ["Date", "Food", "Check", "Time", f"Temp {k['unit']}", "Safe?", "If not, what you did", "Initials"],
                              [13, 30, 14, 10, 11, 9, 46, 10], [[""] * 8 for _ in range(60)],
                              [None, None, None, "center", "center", "center", None, "center"], hand_from=1, hand=True)
            for f1, col in (('"Cook,Hot hold,Reheat,Cooling"', "C"), ('"Yes,No"', "F")):
                dv = DataValidation(type="list", formula1=f1, allow_blank=True)
                cw.add_data_validation(dv)
                dv.add(f"{col}{a2}:{col}{b2}")
            cw.conditional_formatting.add(f"A{a2}:H{b2}", FormulaRule(formula=[f'$F{a2}="No"'], fill=RED))
            xl_notes(cw, b2 + 2, k["cook"], 8)
    if k.get("month"):
        temp_month(wb, k)
    xl_howto(wb, ["Keep one copy of the Temperature log tab for each week: right-click the tab, choose Move or Copy, tick Create a copy."
                  + (" Or use the One month tab: 31 days on one page." if k.get("month") else ""),
                  "Rename the fridges and freezers in the first column to match your kitchen. Delete the rows you do not need.",
                  "Type the number you read, not a tick. The cell turns amber above your target and red above the limit.",
                  "If a cell is red, write what you did in the last column and recheck.",
                  "Use the Cooking log tab for cooking, cooling, reheating and hot holding."],
             k["sources"], k["page"], k["cook"])
    xl_save(wb, k["stem"], k["title"] + " | Blueroll")


def temp_month(wb, k):
    """31 days on one page, four units, morning and evening."""
    ws = wb.create_sheet("One month", 1)
    n = len(k["month"]) * 2
    row = xl_head(ws, k["title"] + ": one month", k["lead"], n + 3, [(k["business"], ""), ("Month", "")], landscape=False, paper=k["paper"])
    lim = [k["limits"](u) for u in k["month"] for _ in (0, 1)]
    heads = ["Day"] + [f"{u} {h}" for u in k["month"] for h in ("AM", "PM")] + ["Initials", "Out of range: what you did"]
    rows = [[f"Target {k['unit']}"] + [a for a, _ in lim], [k["limit_head"]] + [b for _, b in lim]] + [[d] for d in range(1, 32)]
    a, b = xl_table(ws, row, heads, [12] + [10] * n + [10, 40], rows, ["center"] * (n + 2) + [None], hand_from=2, hand=True, height=21)
    for r in (a, a + 1):
        for c in range(1, n + 4):
            ws.cell(row=r, column=c).font = F(10, c == 1, MUTED)
            ws.cell(row=r, column=c).fill = FILL("F4F8F5")
    ws.freeze_panes = ws.cell(row=a + 2, column=2)
    first, last = a + 2, b
    hi = last + 1
    for c in range(1, n + 4):
        cell = ws.cell(row=hi, column=c)
        cell.border, cell.fill, cell.font, cell.alignment = BOX, FILL("F4F8F5"), F(10, True), _al("center", vertical="center")
        if c == 1:
            cell.value = "Highest"
        elif c <= n + 1:
            cell.value = f'=IF(COUNT({L(c)}{first}:{L(c)}{last})=0,"",MAX({L(c)}{first}:{L(c)}{last}))'
    for r in range(first, hi + 1):
        for c in range(2, n + 2):
            ws.cell(row=r, column=c).number_format = "0.0"
    rng = f"B{first}:{L(n + 1)}{hi}"
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f"AND(ISNUMBER(B{first}),B{first}>B${a + 1})"], fill=RED, stopIfTrue=True))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f"AND(ISNUMBER(B{first}),B{first}>B${a})"], fill=AMBER, stopIfTrue=True))
    ws.page_setup.fitToHeight = 1
    xl_notes(ws, hi + 2, k["notes"], n + 3)


def temp_docx(k):
    d = dx_new(k["title"] + " | Blueroll", paper=k["paper"], margin=13)
    for example in (False, True):
        meta = [(k["business"], k["cafe"] if example else ""), (k["week"], k["week_v"] if example else "")]
        dx_title(d, k["title"], k["ex_lead"] if example else
                 "Read at opening and before close. Write the number, not a tick.", meta, new_page=example)
        rows = []
        for i, (u, t) in enumerate(list(k["units"]) + list(k["extra"])):
            vals = [txt(v).replace("→", " → ") for v in k["filled"][i]] if example else []
            rows.append([txt(u).replace(" · ", ", "), txt(t)] + vals + [""] * (7 - len(vals)))
        dx_table(d, ["Fridge or freezer", "Target"] + DAYS, [42, 34] + [15] * 7, rows, 9, 9.2, hand_from=2,
                 aligns=[None, None] + ["center"] * 7)
        note = list(k["action"].values())[0] if example else ""
        dx_lines(d, "Out of range: what you did", note, 3)
        dx_lines(d, "Checked by (manager)", k["boss"] if example else "", 1)
        if not example:
            dx_notes(d, k["word_notes"])
    if k.get("month"):
        dx_title(d, k["title"], "One month on one page. Write the number, not a tick.", [(k["business"], ""), ("Month", "")], new_page=True)
        dx_table(d, ["Day"] + [f"{u} {h}" for u in k["month"] for h in ("AM", "PM")] + ["Initials", "Out of range: what you did"],
                 [11] + [14] * 8 + [17, 44], [[str(i)] for i in range(1, 32)], 8.5, 5.7, aligns=["center"] * 10 + [None])
        dx_notes(d, k["word_notes"])
    dx_title(d, "Cooking, cooling and hot-holding log", "Probe the thickest part of the food.",
             [(k["business"], ""), (k["week"], "")], new_page=True)
    dx_table(d, ["Date", "Food", "Check", "Time", f"Temp {k['unit']}", "Safe?", "If not, what you did", "Initials"],
             [18, 38, 20, 16, 18, 14, 42, 16], [[""] * 8 for _ in range(17 if k["paper"] == "A4" else 15)], 9, 8.8)
    dx_notes(d, k["cook"])
    dx_sources(d, k["sources"], k["page"])
    dx_save(d, k["stem"])


# ================================================================ cleaning

CLEAN = {
    "uk": dict(stem="blueroll-kitchen-cleaning-schedule", title="Kitchen cleaning schedule", paper="A4", row_mm=8.9,
               page="https://blueroll.app/kitchen-cleaning-schedule-template.html", rows=C.UK_ROWS, filled=C.UK_FILLED,
               heads=["Item or area", "How often", "Method and chemical"], business="Business", cafe="St James's Cafe",
               week="Week starting", week_v="Mon 16 Nov 2026", periodic=C.UK_MONTHLY, p_title="Monthly and deep-clean log",
               p_heads=["Job", "How often", "Date done", "Done by", "Checked by", "Notes"],
               lead="Type your initials when the job is done, at the time it is done. Leave the cell blank if it is not due that day.",
               notes=[("Two-stage clean", "wash with hot water and detergent, rinse, then apply sanitiser for the contact time on the label. "
                       "Sanitiser should meet BS EN 1276 or BS EN 13697.")],
               done="Extractor filters through the dishwasher Tue PM, PK. Fridge 2 door seal split, new seal ordered Wed, SR.",
               sources=[("Food Standards Agency: cleaning (GOV.UK)", "https://www.gov.uk/food-hygiene-businesses/cleaning"),
                        ("Safer food, better business for caterers (GOV.UK)", "https://www.gov.uk/government/publications/safer-food-better-business-for-caterers")]),
    "us": dict(stem="blueroll-restaurant-cleaning-checklist", title="Restaurant cleaning checklist", paper="letter", row_mm=7.4,
               page="https://blueroll.app/restaurant-cleaning-checklist.html", rows=C.US_ROWS, filled=C.US_FILLED,
               heads=["Task", "When", "How"], business="Restaurant", cafe="Main Street Diner",
               week="Week of", week_v="Mon, Nov 16, 2026", periodic=C.US_PERIODIC, p_title="Weekly and monthly cleaning log",
               p_heads=["Task", "How often", "Date done", "Done by", "Checked by", "Notes"],
               lead="Type your initials when the job is done, at the time it is done. Leave the cell blank if it is not due that day.",
               notes=[("Clean, rinse, sanitize", "food-contact surfaces in constant use with TCS food get cleaned and sanitized at least every "
                       "4 hours (FDA Food Code 4-602.11)."),
                      ("Test strips", "chlorine usually 50-100 ppm, quat at the strength on the label, often 200-400 ppm.")],
               done="Wed: dish machine sanitizer read low at close, changed the bucket and called the chemical rep, RC.",
               sources=[("FDA Food Code 2026", "https://www.fda.gov/food/fda-food-code/food-code-2026")]),
}


def clean_rows(k, example):
    """(is_section, cells) for each line of the weekly sheet, blanks dropped."""
    out = []
    for i, r in enumerate(k["rows"]):
        if r[0] == "sec":
            out.append((True, [r[1]]))
        elif r[0]:
            marks = list(k["filled"][i]) if example else []
            out.append((False, [txt(x) for x in r] + marks + [""] * (7 - len(marks))))
    return out


def clean_xlsx(k):
    wb = Workbook()
    for example in (False, True):
        ws = wb.active if not example else wb.create_sheet("Filled example")
        ws.title = "Filled example" if example else "Weekly schedule"
        meta = [(k["business"], k["cafe"] if example else ""), (k["week"], k["week_v"] if example else "")]
        row = xl_head(ws, k["title"] + (": filled example" if example else ""), k["lead"], 11, meta, paper=k["paper"])
        data = clean_rows(k, example)
        if not example:
            data += [(False, [""] * 10)] * 4
        a, b = xl_table(ws, row, k["heads"] + DAYS + ["Times done"], [34, 18, 38] + [7.5] * 7 + [10],
                        [c if not s else c + [""] * 9 for s, c in data], [None] * 3 + ["center"] * 8, hand_from=4)
        for j, (sec, _) in enumerate(data):
            r = a + j
            if sec:
                for c in range(1, 12):
                    ws.cell(row=r, column=c).fill = FILL("F3F6F4")
                ws.cell(row=r, column=1).font = F(10, True, GREEN)
                continue
            for c in (2, 3):
                ws.cell(row=r, column=c).font = F(9.5, color=MUTED)
            ws.cell(row=r, column=11, value=f'=IF(COUNTA(D{r}:J{r})=0,"",COUNTA(D{r}:J{r}))').font = F(10, color=MUTED)
        ws.conditional_formatting.add(f"D{a}:J{b}", FormulaRule(formula=[f"LEN(D{a})>0"], fill=OK))
        ws.merge_cells(start_row=b + 2, start_column=2, end_row=b + 2, end_column=11)
        ws.cell(row=b + 2, column=1, value="Problems found").font = F(10, True)
        ws.cell(row=b + 2, column=1).alignment = Alignment(horizontal="left", indent=1, vertical="top")
        ws.cell(row=b + 2, column=2, value=k["done"] if example else None).font = F(10, color=HAND)
        ws.cell(row=b + 2, column=2).alignment = Alignment(wrap_text=True, vertical="top")
        for c in range(2, 12):
            ws.cell(row=b + 2, column=c).border = Border(bottom=Side(style="thin", color="9AA19D"))
        ws.row_dimensions[b + 2].height = 32
        xl_notes(ws, b + 4, k["notes"], 11)
        if not example:
            pw = wb.create_sheet("Monthly and deep clean")
            r2 = xl_head(pw, k["p_title"], "For jobs that are not on the weekly sheet. Set how often from how busy you are and what the maker says.",
                         6, [(k["business"], "")], paper=k["paper"])
            xl_table(pw, r2, k["p_heads"], [40, 30, 14, 12, 14, 44], [[txt(j), txt(f), "", "", "", ""] for j, f in k["periodic"] if j]
                     + [[""] * 6] * 6, hand_from=3, height=22)
    xl_howto(wb, ["Keep one copy of the Weekly schedule tab for each week: right-click the tab, choose Move or Copy, tick Create a copy.",
                  "Change the jobs, how often and the products to match your kitchen. There are four empty rows at the bottom for your own jobs.",
                  "Type your initials in the day when the job is done. The cell turns green and the last column counts how many times it was done.",
                  "Write problems and repairs in the Problems found line.",
                  "At the end of the week a manager checks the sheet."], k["sources"], k["page"], k["notes"])
    xl_save(wb, k["stem"], k["title"] + " | Blueroll")


def clean_docx(k):
    d = dx_new(k["title"] + " | Blueroll", paper=k["paper"], margin=12)
    for example in (False, True):
        meta = [(k["business"], k["cafe"] if example else ""), (k["week"], k["week_v"] if example else "")]
        dx_title(d, k["title"], "Filled example, up to Thursday. A blank cell means the job was not due that day." if example else
                 "Initial each cell when the job is done, at the time it is done.", meta, new_page=example)
        data = clean_rows(k, example) + ([] if example else [(False, [""] * 10)] * 2)
        t = dx_table(d, k["heads"] + DAYS, [42, 22, 44] + [11] * 7, [c for _, c in data], 8.5, k["row_mm"], hand_from=3,
                     aligns=[None] * 3 + ["center"] * 7)
        for j, (sec, _) in enumerate(data, start=1):
            if sec:
                cell = t.rows[j].cells[0].merge(t.rows[j].cells[9])
                for p in cell.paragraphs[1:]:
                    p._p.getparent().remove(p._p)
                _shade(cell._tc.get_or_add_tcPr(), "F3F6F4")
        dx_lines(d, "Problems found", k["done"] if example else "", 2, 8.5)
        if not example:
            dx_notes(d, k["notes"][:1], 8.5)
    dx_title(d, k["p_title"], "For jobs that are not on the weekly sheet. Change how often to suit your kitchen.",
             [(k["business"], ""), ("Year", "")], new_page=True)
    dx_table(d, k["p_heads"], [52, 40, 20, 18, 20, 36], [[txt(j), txt(f)] for j, f in k["periodic"] if j] + [[""]] * 5, 9, 10, hand_from=2)
    dx_sources(d, k["sources"], k["page"])
    dx_save(d, k["stem"])


# ================================================================ HACCP plan

HACCP_PAGE = "https://blueroll.app/free-haccp-template.html"
HACCP_SRC = [("HACCP, Food Standards Agency (GOV.UK)", "https://www.gov.uk/guidance/hazard-analysis-and-critical-control-point-haccp"),
             ("Safer food, better business for caterers (GOV.UK)", "https://www.gov.uk/government/publications/safer-food-better-business-for-caterers")]
PLAN_HEADS = ["Step", "What could go wrong", "Safe limit", "How you check it", "If it goes wrong", "Record"]
QUICK = [("Fridge", "8°C or below by law in England, Wales and Northern Ireland, aim for 5°C"), ("Freezer", "−18°C or below"),
         ("Cooking", "75°C for 30 seconds, or 70°C for 2 minutes"), ("Hot holding", "63°C or above"),
         ("Reheating", "75°C, in Scotland 82°C, once only"), ("Cooling", "below 8°C within 90 minutes"),
         ("Probe", "−1°C to 1°C in iced water, 99°C to 101°C in boiling water")]


def plan_rows(steps, plan, filled):
    out = []
    for i, (key, _, name, _) in enumerate(steps, start=1):
        limit, means, hazard, check, fix, rec, _ = plan[key]
        out.append([f"{i}. {name}"] + ([hazard, f"{limit}. {means}", check, fix, rec] if filled else [""] * 5))
    return out


def plan_xlsx(stem, title, page, steps, plan, cafe, owner, sources=HACCP_SRC, extra_rows=3, quick=QUICK, lead_example=None):
    wb = Workbook()
    for filled in (False, True):
        ws = wb.active if not filled else wb.create_sheet("Filled example")
        ws.title = "Filled example" if filled else "HACCP plan"
        meta = [("Business", cafe if filled else ""), ("Written by, date", owner if filled else ""), ("Next review", "Four weeks later, or when the menu changes" if filled else "")]
        lead = (lead_example or "A filled plan, at the level of detail an inspector expects. Use it as a guide, then write your own.") if filled else \
            "One row for every step food takes through your kitchen. Delete the steps you do not have, add your own at the bottom."
        row = xl_head(ws, title + (": filled example" if filled else ""), lead, 6, meta)
        rows = plan_rows(steps, plan, filled) + ([] if filled else [[""] * 6] * extra_rows)
        a, b = xl_table(ws, row, PLAN_HEADS, [24, 36, 36, 36, 38, 20], rows, hand_from=2, height=20 if filled else 54)
        for r in range(a, b + 1):
            for c in range(1, 7):
                ws.cell(row=r, column=c).alignment = _al(vertical="center")
        ws.page_setup.fitToHeight = 1
        if not filled:
            xl_notes(ws, b + 2, [("Quick reference", "; ".join(f"{a_} {b_}" for a_, b_ in quick))], 6)
    tw = wb.create_sheet("Temperature log")
    row = xl_head(tw, "Daily temperature log", "The daily record behind the plan. Readings outside the safe limit turn red.", 8, [("Business", "")])
    a, b = xl_table(tw, row, ["Date", "Time", "What you checked", "Type", "Temp °C", "Safe?", "If not, what you did", "Initials"],
                    [13, 10, 32, 14, 11, 10, 46, 10], [[""] * 8 for _ in range(80)],
                    [None, "center", None, None, "center", "center", None, "center"], hand_from=1, hand=True)
    dv = DataValidation(type="list", formula1='"Fridge,Freezer,Cooking,Reheating,Hot holding,Delivery"', allow_blank=True)
    tw.add_data_validation(dv)
    dv.add(f"D{a}:D{b}")
    for r in range(a, b + 1):
        tw.cell(row=r, column=6, value=(
            f'=IF(OR(D{r}="",E{r}=""),"",IF(AND(D{r}="Cooking",E{r}>=70,E{r}<75),"Hold 2 min",'
            f'IF(OR(AND(OR(D{r}="Fridge",D{r}="Delivery"),E{r}<=8),AND(D{r}="Freezer",E{r}<=-18),'
            f'AND(OR(D{r}="Cooking",D{r}="Reheating"),E{r}>=75),AND(D{r}="Hot holding",E{r}>=63)),"Yes","No")))'))
        tw.cell(row=r, column=6).font = F(10, True)
        tw.cell(row=r, column=5).number_format = "0.0"
    tw.conditional_formatting.add(f"E{a}:F{b}", FormulaRule(formula=[f'$F{a}="No"'], fill=RED))
    tw.conditional_formatting.add(f"E{a}:F{b}", FormulaRule(formula=[f'$F{a}="Yes"'], fill=OK))
    tw.conditional_formatting.add(f"E{a}:F{b}", FormulaRule(formula=[f'$F{a}="Hold 2 min"'], fill=AMBER))
    xl_notes(tw, b + 2, [("Safe limits used here", "fridge and chilled delivery 8°C or below, freezer −18°C or below, cooking and reheating 75°C or above, "
                          "hot holding 63°C or above. Cooking at 70°C to 74°C is safe if the core stays there for 2 minutes. In Scotland reheat to 82°C.")], 8)
    xl_howto(wb, ["Read the Filled example tab first.",
                  "On the HACCP plan tab, go through your kitchen step by step: what could go wrong, the safe limit, how you check it and what you do if it fails.",
                  "Delete steps you do not have and use the empty rows for your own, such as vacuum packing or off-site events.",
                  "Keep the Temperature log every day. Pick the type, type the temperature, and the Safe column answers for you.",
                  "Review the plan every four weeks, and whenever the menu, a supplier or a piece of equipment changes."], sources, page, quick)
    xl_save(wb, stem, title + " | Blueroll")


def plan_docx(stem, title, page, steps, plan, cafe, owner, sources=HACCP_SRC, quick=QUICK):
    d = dx_new(title + " | Blueroll", landscape=True, margin=13)
    dx_title(d, title, "One row for every step food takes through your kitchen. Delete the steps you do not have and add your own.",
             [("Business", ""), ("Written by", ""), ("Date", "")])
    dx_table(d, PLAN_HEADS, [32, 48, 46, 48, 50, 32], plan_rows(steps, plan, False) + [[""] * 6], 9.5, 16.2 if len(steps) < 8 else 13.2, head_height=9)
    dx_title(d, "Filled example", f"{cafe}. Use it to see the level of detail, then write your own.",
             [("Business", cafe), ("Written by", owner.split(",")[0]), ("Date", owner.split(",")[-1].strip())], new_page=True)
    dx_table(d, PLAN_HEADS, [32, 48, 50, 48, 48, 30], plan_rows(steps, plan, True), 8.5, 10, hand_from=1)
    dx_title(d, "Daily temperature log", "The daily record behind the plan. Write the number, not a tick.",
             [("Business", ""), ("Week starting", "")], new_page=True)
    dx_table(d, ["Date", "Time", "What you checked", "Temp °C", "Safe?", "If not, what you did", "Initials"],
             [22, 18, 60, 22, 18, 90, 22], [[""] * 7 for _ in range(10)], 9.5, 9)
    dx_notes(d, [("Safe limits", "; ".join(f"{a} {b}" for a, b in quick))])
    dx_sources(d, sources, page)
    dx_save(d, stem)


def main():
    for k in TEMP.values():
        temp_xlsx(k)
        temp_docx(k)
    for k in CLEAN.values():
        clean_xlsx(k)
        clean_docx(k)
    args = ("blueroll-haccp-plan-template", "HACCP plan template", HACCP_PAGE, H.STEPS, H.PLAN, H.CAFE, "S. Mehta, 2 Dec 2026")
    plan_xlsx(*args)
    plan_docx(*args)


if __name__ == "__main__":
    main()
