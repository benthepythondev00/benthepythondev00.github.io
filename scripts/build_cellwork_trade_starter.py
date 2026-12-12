#!/usr/bin/env python3
"""Build the free Cellwork Trade P&L & Job-Costing starter (.xlsx).

Ungated sample published with the SSR landing page at
cellwork/trade-bookkeeping/. Re-run after editing the numbers below:
    python3 scripts/build_cellwork_trade_starter.py
Example figures are labelled EXAMPLE on every sheet; formulas are live
SUM / difference / margin cells so a reader can change a yellow input
and watch the totals move, the same way the full suite works.

Standard library only (zipfile + XML): no third-party dependencies, so
the documented regeneration command works in a clean clone.
"""
import pathlib
import zipfile
from xml.sax.saxutils import escape

OUT = pathlib.Path(__file__).resolve().parent.parent / (
    "cellwork/trade-bookkeeping/cellwork-trade-pl-starter.xlsx"
)

# Style indexes into styles.xml cellXfs (see STYLES below).
PLAIN, HEAD, BOLD, INPUT_MONEY, INPUT_PCT, INPUT_NUM, MONEY, PCT, WRAP = range(9)

STYLES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<numFmts count="3">
<numFmt numFmtId="164" formatCode="#,##0"/>
<numFmt numFmtId="165" formatCode="0.0%"/>
<numFmt numFmtId="166" formatCode="0.0"/>
</numFmts>
<fonts count="3">
<font><sz val="11"/><name val="Calibri"/></font>
<font><b/><sz val="13"/><name val="Calibri"/></font>
<font><b/><sz val="11"/><name val="Calibri"/></font>
</fonts>
<fills count="3">
<fill><patternFill patternType="none"/></fill>
<fill><patternFill patternType="gray125"/></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFFFF3CD"/><bgColor indexed="64"/></patternFill></fill>
</fills>
<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="9">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="164" fontId="0" fillId="2" borderId="0" xfId="0" applyNumberFormat="1"/>
<xf numFmtId="165" fontId="0" fillId="2" borderId="0" xfId="0" applyNumberFormat="1"/>
<xf numFmtId="166" fontId="0" fillId="2" borderId="0" xfId="0" applyNumberFormat="1"/>
<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>
<xf numFmtId="165" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf>
</cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>"""


class Sheet:
    def __init__(self, title, widths):
        self.title = title
        self.widths = widths
        self.cells = {}       # "B4" -> (value, style)
        self.row_heights = {}  # row int -> height

    def put(self, cell, value, style=PLAIN):
        self.cells[cell] = (value, style)

    def to_xml(self):
        cols = "".join(
            f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>'
            for i, w in enumerate(self.widths, 1))
        rows = {}
        for ref, (value, style) in self.cells.items():
            row = int("".join(ch for ch in ref if ch.isdigit()))
            rows.setdefault(row, []).append((ref, value, style))
        body = []
        for r in sorted(rows):
            ht = (f' ht="{self.row_heights[r]}" customHeight="1"'
                  if r in self.row_heights else "")
            cells = []
            for ref, value, style in sorted(rows[r], key=lambda c: c[0]):
                s = f' s="{style}"' if style else ""
                if isinstance(value, str) and value.startswith("="):
                    cells.append(f'<c r="{ref}"{s}><f>{escape(value[1:])}</f><v>0</v></c>')
                elif isinstance(value, str):
                    cells.append(f'<c r="{ref}"{s} t="inlineStr"><is><t>{escape(value)}</t></is></c>')
                else:
                    cells.append(f'<c r="{ref}"{s}><v>{value}</v></c>')
            body.append(f'<row r="{r}"{ht}>' + "".join(cells) + "</row>")
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>'
            f'<dimension ref="A1:{max(self.cells, key=len)}"/>'
            '<sheetViews><sheetView workbookViewId="0">'
            '<pane ySplit="2" topLeftCell="A3" activePane="bottomLeft" state="frozen"/>'
            '<selection pane="bottomLeft" activeCell="A3" sqref="A3"/>'
            '</sheetView></sheetViews>'
            f'<cols>{cols}</cols><sheetData>' + "".join(body) + "</sheetData>"
            '<pageSetup fitToWidth="1" fitToHeight="0" orientation="portrait"/>'
            "</worksheet>")


def build_sheets():
    sheets = []

    # --- README -------------------------------------------------------------
    ws = Sheet("README", [22, 95])
    ws.put("A1", "Cellwork Trade P&L & Job-Costing Starter (free)", HEAD)
    lines = [
        ("What this is", "One quarter of trade profit and loss, plus three worked jobs, "
         "in Excel and Google Sheets. It is the free starter for the Cellwork Small Business "
         "& Trade Bookkeeping Suite: https://benthepythondev.gumroad.com/l/cellwork-trade-bookkeeping-suite"),
        ("How to use it", "Replace the pale yellow cells with your own figures. Every total, "
         "gross profit, operating profit and margin is a formula. Do not type over a formula cell."),
        ("Google Sheets", "Open Google Sheets, choose File > Import > Upload, and select this "
         ".xlsx file. The formulas carry over and it becomes your own Sheet."),
        ("Caution", "Be comfortable using a spreadsheet and understand that spreadsheets are "
         "somewhat error-prone. Even if this file is error-free when you download it, you can "
         "introduce errors as you edit it. Check every total after you change a row or category."),
        ("Full suite", "The paid suite adds job costing per job, an estimate calculator, income "
         "and expense ledgers, monthly P&L, a VAT and tax reserve, invoices, receivables, a crew "
         "timesheet, and a 100-page printable PDF, in English and German."),
        ("Not advice", "This starter is a bookkeeping aid, not tax or accounting advice. "
         "Take the tax reserve rate from your accountant."),
    ]
    for i, (label, text) in enumerate(lines):
        r = 3 + i
        ws.put(f"A{r}", label, BOLD)
        ws.put(f"B{r}", text, WRAP)
        ws.row_heights[r] = 42
    sheets.append(ws)

    # --- Quarter P&L --------------------------------------------------------
    ws = Sheet("Quarter P&L", [38, 18, 44])
    ws.put("A1", "Trade profit and loss - one quarter (EXAMPLE figures)", HEAD)
    ws.put("B1", "Amount ($)", BOLD)
    ws.put("C1", "Notes", BOLD)

    def line(r, label, value, note=""):
        ws.put(f"A{r}", label)
        style = INPUT_MONEY if isinstance(value, (int, float)) else PLAIN
        ws.put(f"B{r}", value, style)
        if note:
            ws.put(f"C{r}", note)

    def total(r, label, formula, note=""):
        ws.put(f"A{r}", label, BOLD)
        ws.put(f"B{r}", formula, MONEY)
        if note:
            ws.put(f"C{r}", note)

    ws.put("A3", "Income", BOLD)
    line(4, "Job revenue", 48000, "Invoiced job value this quarter")
    line(5, "Other income", 1200, "Call-out fees, scrap, refunds")
    total(6, "Total income", "=SUM(B4:B5)")
    ws.put("A8", "Direct job costs", BOLD)
    line(9, "Materials", 9600, "At cost, before your markup")
    line(10, "Subcontractors", 4200)
    line(11, "Crew wages (direct)", 16800, "Hours on jobs x rate")
    total(12, "Total direct costs", "=SUM(B9:B11)")
    total(14, "Gross profit", "=B6-B12")
    ws.put("A15", "Gross margin")
    ws.put("B15", "=IF(B6=0,0,B14/B6)", PCT)
    ws.put("A17", "Overhead", BOLD)
    for i, (label, value) in enumerate([
        ("Workshop / rent", 1800), ("Insurance", 900), ("Truck and fuel (overhead share)", 1500),
        ("Tools and equipment", 600), ("Phone and software", 450),
        ("Marketing", 750), ("Other overhead", 600),
    ]):
        line(18 + i, label, value)
    total(25, "Total overhead", "=SUM(B18:B24)")
    total(27, "Operating profit", "=B14-B25", "Before tax and owner drawings")
    ws.put("A28", "Operating margin")
    ws.put("B28", "=IF(B6=0,0,B27/B6)", PCT)
    ws.put("A30", "Tax reserve rate (your accountant's rate)")
    ws.put("B30", 0.25, INPUT_PCT)
    ws.put("A31", "Suggested reserve this quarter")
    ws.put("B31", "=B27*B30", MONEY)
    ws.put("C31", "Estimate only - not tax advice")
    sheets.append(ws)

    # --- Job Costing --------------------------------------------------------
    ws = Sheet("Job Costing", [24, 13, 13, 11, 13, 13, 13, 13, 13, 11])
    ws.put("A1", "Job costing - worked examples (EXAMPLE jobs)", HEAD)
    heads = ["Job", "Price", "Materials", "Crew hrs", "Crew rate", "Crew cost",
             "Overhead $", "Total cost", "Profit", "Margin"]
    from string import ascii_uppercase
    for col, h in zip(ascii_uppercase, heads):
        ws.put(f"{col}2", h, BOLD)
    jobs = [
        ("Kitchen refit", 4800, 1320, 32, 45, 480),
        ("Bathroom remodel", 6500, 1900, 48, 45, 650),
        ("Emergency repair", 950, 180, 6, 45, 95),
    ]
    for i, (name, price, mats, hrs, rate, ohd) in enumerate(jobs):
        r = 3 + i
        ws.put(f"A{r}", name)
        for col, v in zip("BCDEG", [price, mats, hrs, rate, ohd]):
            ws.put(f"{col}{r}", v, INPUT_NUM if col == "D" else INPUT_MONEY)
        ws.put(f"F{r}", f"=D{r}*E{r}", MONEY)          # crew cost
        ws.put(f"H{r}", f"=C{r}+F{r}+G{r}", MONEY)     # total cost
        ws.put(f"I{r}", f"=B{r}-H{r}", MONEY)          # profit
        ws.put(f"J{r}", f"=IF(B{r}=0,0,I{r}/B{r})", PCT)
    ws.put("A7", "Check: Kitchen refit matches the free calculator at "
        "cellwork/calculators/trade-profit/ - $3,240 cost, $1,560 profit, 32.5% margin.")
    sheets.append(ws)
    return sheets


def workbook_xml(sheets):
    sheet_tags = "".join(
        f'<sheet name="{escape(s.title, {chr(34): "&quot;"})}" sheetId="{i}" state="visible" r:id="rId{i}"/>'
        for i, s in enumerate(sheets, 1))
    prints = "".join(
        f'<definedName name="_xlnm.Print_Titles" localSheetId="{i}">\'{escape(s.title)}\'!$1:$2</definedName>'
        for i, s in enumerate(sheets) if s.title != "README")
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f"<sheets>{sheet_tags}</sheets>"
        f"<definedNames>{prints}</definedNames>"
        '<calcPr calcId="124519" fullCalcOnLoad="1"/></workbook>')


def main():
    sheets = build_sheets()
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" '
                  'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                  for i in range(1, len(sheets) + 1))
        + '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        "</Types>")
    rels_root = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="xl/workbook.xml"/></Relationships>')
    rels_wb = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
                  f'Target="worksheets/sheet{i}.xml"/>' for i in range(1, len(sheets) + 1))
        + f'<Relationship Id="rId{len(sheets) + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        "</Relationships>")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", rels_root)
        z.writestr("xl/workbook.xml", workbook_xml(sheets))
        z.writestr("xl/_rels/workbook.xml.rels", rels_wb)
        z.writestr("xl/styles.xml", STYLES)
        for i, s in enumerate(sheets, 1):
            z.writestr(f"xl/worksheets/sheet{i}.xml", s.to_xml())
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
