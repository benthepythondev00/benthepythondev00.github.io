#!/usr/bin/env python3
"""Build the free 5-creditor Cellwork Debt Snowball starter workbook (.xlsx).

Stdlib-only OOXML writer so the file is reproducible in CI with no pip install.
Workbook:
  README          - how to use it, APR convention, what the full suite adds
  Snowball_Starter- editable inputs (5 creditors, smallest balance first) + summary
  Schedule        - month-by-month balances with live Excel/Google Sheets formulas

APR convention (explicit, to avoid the 100x error): enter APR as a percent
number, e.g. 19.9 for 19.9 percent. Formulas divide by 100 and by 12.
"""
from __future__ import annotations

import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "cellwork-debt-snowball" / "cellwork-debt-snowball-starter-5-creditor.xlsx"

# Example debts already on the free calculator page, smallest balance first,
# plus two blank rows. Extra payment matches the calculator example.
EXAMPLE = [
    ("Credit card A", 2400, 22.0, 60),
    ("Credit card B", 5200, 18.0, 120),
    ("Auto loan", 8500, 6.5, 260),
    ("", 0, 0, 0),
    ("", 0, 0, 0),
]
EXTRA = 250
MONTHS = 120  # schedule horizon in the starter sheet


def col(i: int) -> str:  # 0-based -> Excel column letter
    return chr(ord("A") + i)


def cell(ref: str, value=None, formula: str | None = None, style: int | None = None, kind: str | None = None) -> str:
    attrs = f' r="{ref}"'
    if style is not None:
        attrs += f' s="{style}"'
    if formula is not None:
        # ECMA-376: <f> content never carries the leading '=' the UI shows.
        formula = formula[1:] if formula.startswith("=") else formula
        return f"<c{attrs}><f>{escape(formula)}</f></c>"
    if kind == "str" or isinstance(value, str):
        return f'<c{attrs} t="inlineStr"><is><t>{escape(str(value))}</t></is></c>'
    return f"<c{attrs}><v>{value}</v></c>"


def row_xml(r: int, cells: list[str]) -> str:
    return f'<row r="{r}">' + "".join(cells) + "</row>"


# Styles: 0 default, 1 bold, 2 money #,##0.00, 3 header fill+bold, 4 pct-number #,##0.0
STYLES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<numFmts count="2">
<numFmt numFmtId="164" formatCode="#,##0.00"/>
<numFmt numFmtId="165" formatCode="#,##0.0"/>
</numFmts>
<fonts count="3">
<font><sz val="11"/><name val="Calibri"/></font>
<font><b/><sz val="11"/><name val="Calibri"/></font>
<font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
</fonts>
<fills count="3">
<fill><patternFill patternType="none"/></fill>
<fill><patternFill patternType="gray125"/></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FF23425E"/><bgColor indexed="64"/></patternFill></fill>
</fills>
<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="5">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>
<xf numFmtId="0" fontId="2" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>
<xf numFmtId="165" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>
</cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>"""


def readme_sheet() -> str:
    lines = [
        (1, "Cellwork Debt Snowball Starter (free, 5 creditors)", 1),
        (2, "This starter sheet is free and ungated. It works in Microsoft Excel and in Google Sheets (upload the .xlsx to Google Drive, then open it with Google Sheets).", 0),
        (3, "How to use it:", 1),
        (4, "1. On the Snowball_Starter tab, replace the example rows with your own debts. List them smallest balance first - that order is the snowball payoff order.", 0),
        (5, "2. Balance: what you owe today. APR %: enter APR as a percent number, for example 19.9 for 19.9 percent (not 0.199). Minimum: the minimum payment on your statement.", 0),
        (6, "3. Extra every month: anything you can add on top of the minimums. The sheet rolls each cleared minimum into the next debt.", 0),
        (7, "4. Read the summary: debt-free month, total interest, and the month each debt clears. The Schedule tab shows every month.", 0),
        (8, "Leave unused creditor rows at 0.", 0),
        (9, "What the full Cellwork suite adds (one-time $29, no subscription): up to 25 debts, snowball vs avalanche comparison, a 12-month cash flow, sinking funds, net worth and an emergency fund, English and German, Excel + Google Sheets + a 100-page printable PDF.", 0),
        (10, "Get the full suite: https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite", 0),
        (11, "This sheet is a planning estimate, not financial advice. Interest is estimated monthly as balance x APR / 100 / 12.", 0),
    ]
    rows = []
    for r, text, style in lines:
        rows.append(row_xml(r, [cell(f"A{r}", text, style=style)]))
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<cols><col min="1" max="1" width="120"/></cols><sheetData>'
        + "".join(rows)
        + "</sheetData></worksheet>"
    )


def snowball_sheet() -> str:
    rows = []
    rows.append(row_xml(1, [cell("A1", "Debt Snowball Starter - 5 creditors (smallest balance first)", style=1)]))
    rows.append(row_xml(2, [cell("A2", "APR % means enter 19.9 for 19.9 percent. Replace the example rows with your own debts.", style=0)]))
    headers = ["#", "Creditor", "Balance", "APR %", "Minimum"]
    rows.append(row_xml(4, [cell(f"{col(i)}4", h, style=3) for i, h in enumerate(headers)]))
    for i, (name, bal, apr, mn) in enumerate(EXAMPLE):
        r = 5 + i
        rows.append(row_xml(r, [
            cell(f"A{r}", i + 1),
            cell(f"B{r}", name),
            cell(f"C{r}", bal, style=2),
            cell(f"D{r}", apr, style=4),
            cell(f"E{r}", mn, style=2),
        ]))
    rows.append(row_xml(11, [cell("A11", "Extra every month, on top of the minimums", style=1), cell("B11", EXTRA, style=2)]))
    # Schedule layout: row1 title, row2 headers, row3 = month 0, month m at row 3+m.
    last_sched_row = 3 + MONTHS
    sch = "Schedule"
    cleared = ",".join(f'MATCH(0,{sch}!{col(1+i)}:{col(1+i)},0)-3' for i in range(5))
    rows.append(row_xml(13, [cell("A13", "Summary", style=1)]))
    rows.append(row_xml(14, [cell("A14", "Total debt"), cell("B14", formula="SUM(C5:C9)", style=2)]))
    rows.append(row_xml(15, [cell("A15", "Paid every month (minimums + extra)"), cell("B15", formula="SUM(E5:E9)+B11", style=2)]))
    rows.append(row_xml(16, [cell("A16", "Debt-free month"), cell("B16", formula=f"MAX({cleared})", style=1)]))
    rows.append(row_xml(17, [cell("A17", "Total interest"), cell("B17", formula=f"SUM({sch}!H4:H{last_sched_row})", style=2)]))
    rows.append(row_xml(18, [cell("A18", "Cleared month per creditor (row order)"),
                              *[cell(f"{col(1+i)}18", formula=f"MATCH(0,{sch}!{col(1+i)}:{col(1+i)},0)-3") for i in range(5)]]))
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<cols><col min="1" max="1" width="10"/><col min="2" max="2" width="34"/>'
        '<col min="3" max="5" width="14"/></cols><sheetData>'
        + "".join(rows)
        + "</sheetData></worksheet>"
    )


def schedule_sheet() -> str:
    rows = []
    rows.append(row_xml(1, [cell("A1", "Month-by-month schedule (formulas - do not type here)", style=1)]))
    headers = ["Month"] + [f"Debt {i+1} balance" for i in range(5)] + ["Extra pool", "Interest this month"]
    rows.append(row_xml(2, [cell(f"{col(i)}2", h, style=3) for i, h in enumerate(headers)]))
    # Month 0 row (row 3): starting balances straight from the inputs.
    m0 = [cell("A3", 0)]
    for i in range(5):
        m0.append(cell(f"{col(1+i)}3", formula=f"'Snowball_Starter'!C{5+i}", style=2))
    m0.append(cell("G3", formula="'Snowball_Starter'!B11", style=2))
    m0.append(cell("H3", 0, style=2))
    rows.append(row_xml(3, m0))
    inp = "Snowball_Starter"
    for m in range(1, MONTHS + 1):
        r = 3 + m
        p = r - 1  # previous row
        # Pool: extra + minimums of debts already cleared before this month.
        # Balances run across a row, while minimums run down a column.
        # Pair them individually so Excel and Sheets never multiply unlike arrays.
        pool = f"{inp}!$B$11+" + "+".join(
            f"IF({col(1+i)}{p}<0.01,{inp}!$E${5+i},0)" for i in range(5)
        )
        by_col = {0: cell(f"A{r}", m), 6: cell(f"G{r}", formula=pool, style=2)}
        after_mins = []
        for i in range(5):
            c = col(1 + i)
            prev = f"{c}{p}"
            interest = f"MAX({prev},0)*{inp}!$D${5+i}/100/12"
            after_min = f"MAX({prev}+{interest}-MIN({inp}!$E${5+i},{prev}+{interest}),0)"
            after_mins.append(after_min)
        for i in range(5):
            c = col(1 + i)
            prev = f"{c}{p}"
            interest = f"MAX({prev},0)*{inp}!$D${5+i}/100/12"
            after_min = after_mins[i]
            if i == 0:
                extra_i = f"MIN($G{r},{after_min})"
            else:
                # extra_i = MIN(pool - sum(previous extras), after_min_i); expand previous extras inline
                prev_extras = []
                remaining = f"$G{r}"
                for j in range(i):
                    prev_extras.append(f"MIN({remaining},{after_mins[j]})")
                    remaining = f"({remaining}-{prev_extras[-1]})"
                extra_i = f"MIN({remaining},{after_min})"
            bal = f"MAX({after_min}-({extra_i}),0)"
            by_col[1 + i] = cell(f"{c}{r}", formula=bal, style=2)
            _ = prev
        interest_total = "+".join(
            f"MAX({col(1+i)}{p},0)*{inp}!$D${5+i}/100/12" for i in range(5)
        )
        # OOXML rows list cells strictly in column order A..H (G after F).
        ordered = [by_col[i] for i in range(7)] + [cell(f"H{r}", formula=interest_total, style=2)]
        rows.append(row_xml(r, ordered))
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<cols><col min="1" max="1" width="8"/><col min="2" max="8" width="16"/></cols><sheetData>'
        + "".join(rows)
        + "</sheetData></worksheet>"
    )


def build() -> Path:
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
<Override PartName="/xl/worksheets/sheet3.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""
    workbook = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<sheets>
<sheet name="README" sheetId="1" r:id="rId1"/>
<sheet name="Snowball_Starter" sheetId="2" r:id="rId2"/>
<sheet name="Schedule" sheetId="3" r:id="rId3"/>
</sheets>
</workbook>"""
    wb_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet3.xml"/>
<Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", rels)
        z.writestr("xl/workbook.xml", workbook)
        z.writestr("xl/_rels/workbook.xml.rels", wb_rels)
        z.writestr("xl/styles.xml", STYLES)
        z.writestr("xl/worksheets/sheet1.xml", readme_sheet())
        z.writestr("xl/worksheets/sheet2.xml", snowball_sheet())
        z.writestr("xl/worksheets/sheet3.xml", schedule_sheet())
    return OUT


if __name__ == "__main__":
    print(build())
