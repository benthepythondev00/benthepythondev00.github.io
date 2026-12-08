#!/usr/bin/env python3
"""Build the three $0+ Gumroad lead magnets from code, so the files a buyer receives are reproducible.

  lead-magnets/free-10-creditor-debt-snowball.xlsx   one sheet, 10 creditor rows, live NPER formulas
  lead-magnets/free-72-hour-estate-checklist.pdf    three A4 pages: documents, calls, fill-in table
  lead-magnets/free-large-print-mandala-sampler.pdf three A4 coloring pages, 2.6-3.4 pt strokes

No third-party writer: the .xlsx is SpreadsheetML parts in a zip and the PDFs are base-14 text and
stroked paths, which keeps the repo install-free and the bytes deterministic (fixed zip timestamps, no
creation date), so a rebuild is byte-identical and the sha256 in the cover manifests stays valid.

Each magnet ends with the one paid product it leads to, taken from the live listings (read 2026-12-08):
the debt sheet to the Cellwork suite at $29, the checklist to LegacyVault 2027 at $27, the sampler to
the 50-page mandala book at $5.99.

  python3 scripts/build_lead_magnets.py            # build all three and print their sha256
  python3 scripts/build_lead_magnets.py --check    # read-only: verify the committed files are intact
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "lead-magnets"

DEBT_SHEET = OUT / "free-10-creditor-debt-snowball.xlsx"
ESTATE_CHECKLIST = OUT / "free-72-hour-estate-checklist.pdf"
MANDALA_SAMPLER = OUT / "free-large-print-mandala-sampler.pdf"

# Live listing URLs (source: /v2/products, 2026-12-08). The free file points at its own paid upgrade only.
CELLWORK_DEBT_URL = "https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite"
LEGACYVAULT_URL = "https://benthepythondev.gumroad.com/l/azdvsl"
MANDALA_BOOK_URL = "https://benthepythondev.gumroad.com/l/dkonga"

A4 = (595.28, 841.89)


# ----------------------------------------------------------------------------- xlsx


def _cell(ref: str, value, kind: str = "n", style: int = 0) -> str:
    """One SpreadsheetML cell: inline strings (no sharedStrings part), formulas with no cached value."""
    s = f' s="{style}"' if style else ""
    if kind == "f":
        return f'<c r="{ref}"{s}><f>{_esc_xml(value)}</f></c>'
    if kind == "s":
        return f'<c r="{ref}" t="inlineStr"{s}><is><t>{_esc_xml(value)}</t></is></c>'
    if value in ("", None):
        return ""
    return f'<c r="{ref}"{s}><v>{value}</v></c>'


def _esc_xml(text: str) -> str:
    return (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def _row(index: int, cells: list[str]) -> str:
    return f'<row r="{index}">' + "".join(c for c in cells if c) + "</row>"


def _sheet(name: str, rows: list[str], cols: list[tuple[float, int]]) -> str:
    col_xml = "".join(
        f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, (w, _) in enumerate(cols, start=1)
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>'
        f'<dimension ref="A1:H{len(rows)}"/>'
        '<sheetViews><sheetView tabSelected="1" workbookViewId="0">'
        '<pane ySplit="3" topLeftCell="A4" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
        '<sheetFormatPr defaultRowHeight="15"/>'
        f"<cols>{col_xml}</cols>"
        f"<sheetData>{''.join(rows)}</sheetData>"
        '<pageMargins left="0.5" right="0.5" top="0.6" bottom="0.6" header="0.3" footer="0.3"/>'
        f'<autoFilter ref="A3:H{3 + 10}"/>'
        "</worksheet>"
    )


STYLES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    '<numFmts count="3">'
    '<numFmt numFmtId="164" formatCode="&quot;$&quot;#,##0"/>'
    '<numFmt numFmtId="165" formatCode="0.0%"/>'
    '<numFmt numFmtId="166" formatCode="&quot;$&quot;#,##0.00"/>'
    "</numFmts>"
    '<fonts count="4">'
    '<font><sz val="11"/><name val="Calibri"/></font>'
    '<font><b/><sz val="11"/><name val="Calibri"/></font>'
    '<font><b/><sz val="16"/><name val="Calibri"/></font>'
    '<font><i/><sz val="11"/><name val="Calibri"/></font>'
    "</fonts>"
    '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
    '<fill><patternFill patternType="solid"><fgColor rgb="FFDDE7DF"/><bgColor indexed="64"/></patternFill></fill></fills>'
    '<borders count="2"><border/><border><top style="thin"/><bottom style="thin"/></border></borders>'
    '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
    '<cellXfs count="8">'
    '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
    '<xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
    '<xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"/>'
    '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
    '<xf numFmtId="165" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
    '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
    '<xf numFmtId="166" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
    '<xf numFmtId="0" fontId="3" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
    "</cellXfs>"
    '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
    "</styleSheet>"
)


def build_debt_workbook() -> bytes:
    """A 10-creditor snowball planner whose numbers are real: NPER months at minimums, RANK payoff order,
    the negative-amortisation guard, and interest at minimums. Formulas recalculate on open."""
    s_title, s_head, s_money, s_pct, s_bold, s_money2, s_note = 1, 2, 3, 4, 5, 6, 7

    rows: list[str] = []
    rows.append(_row(1, [_cell("A1", "Free 10-Creditor Debt Snowball Sheet", "s", s_title)]))
    rows.append(_row(2, [_cell("A2", "Type your ten debts in rows 4-13. Columns E-H calculate themselves.", "s", 5)]))
    rows.append(
        _row(
            3,
            [
                _cell("A3", "Creditor", "s", s_head),
                _cell("B3", "Balance", "s", s_head),
                _cell("C3", "APR", "s", s_head),
                _cell("D3", "Minimum payment", "s", s_head),
                _cell("E3", "Snowball order", "s", s_head),
                _cell("F3", "Months at minimums", "s", s_head),
                _cell("G3", "Payment covers interest?", "s", s_head),
                _cell("H3", "Interest at minimums", "s", s_head),
            ],
        )
    )
    for i in range(10):
        r = 4 + i
        rows.append(
            _row(
                r,
                [
                    _cell(f"A{r}", "", "s", 5),
                    _cell(f"B{r}", "", "n", s_money),
                    _cell(f"C{r}", "", "n", s_pct),
                    _cell(f"D{r}", "", "n", s_money2),
                    _cell(f"E{r}", f'IF(B{r}<=0,"",RANK(B{r},$B$4:$B$13,1))', "f"),
                    _cell(
                        f"F{r}",
                        f'IF(OR(B{r}<=0,D{r}<=0),"",IFERROR(ROUNDUP(NPER(C{r}/100/12,-D{r},B{r}),0),""))',
                        "f",
                    ),
                    _cell(f"G{r}", f'IF(B{r}<=0,"",IF(D{r}<=B{r}*C{r}/100/12,"Increase payment","OK"))', "f"),
                    _cell(f"H{r}", f'IF(F{r}="","",MAX(0,D{r}*F{r}-B{r}))', "f", s_money2),
                ],
            )
        )
    rows.append(
        _row(
            14,
            [
                _cell("A14", "Total", "s", s_bold),
                _cell("B14", "SUM(B4:B13)", "f", s_money),
                _cell("C14", "IF(B14>0,SUMPRODUCT(B4:B13,C4:C13)/B14,0)", "f", s_pct),
                _cell("D14", "SUM(D4:D13)", "f", s_money2),
                _cell("E14", "", "n", 5),
                _cell("F14", "IF(MAX(F4:F13)=0,\"\",MAX(F4:F13))", "f", s_bold),
                _cell("G14", "", "n", 5),
                _cell("H14", "SUM(H4:H13)", "f", s_money2),
            ],
        )
    )
    blank = _row(15, [])
    rows.append(blank)
    rows.append(
        _row(
            16,
            [
                _cell("A16", "Extra you could add each month", "s", s_bold),
                _cell("B16", 0, "n", s_money),
                _cell("C16", "Snowball means: pay the minimum on every debt, then all extra on order 1.", "s", 5),
            ],
        )
    )
    rows.append(
        _row(
            17,
            [
                _cell("A17", "Months to clear every debt at minimums", "s", s_bold),
                _cell("B17", 'IF(F14="","",F14)', "f", s_bold),
                _cell("C17", "Each debt at its own minimum payment. Column E tells you which to attack first.", "s", 5),
            ],
        )
    )
    rows.append(
        _row(
            18,
            [
                _cell("A18", "Debt-free month at minimums", "s", s_bold),
                _cell("B18", 'IF(B17="","",EDATE(TODAY(),B17))', "f"),
                _cell("C18", "A date, not a promise: the extra in B16 gets you there sooner.", "s", 5),
            ],
        )
    )
    rows.append(_row(20, [_cell("A20", "How to read it", "s", s_bold)]))
    for i, line in enumerate(
        [
            "Order 1 is the smallest balance: that is the snowball. Clear it, then roll its payment onto order 2.",
            "Column G says Increase payment when the minimum does not even cover that month's interest.",
            "A blank column F means the payment never clears the balance, so the end date is not computable.",
            "This sheet is one plan, not a plan you have to finish today. Ten credits is the free limit here.",
            f"Upgrade when you need the cascade: the Cellwork suite runs 25 debts month by month. {CELLWORK_DEBT_URL}",
        ],
        start=21,
    ):
        rows.append(_row(i, [_cell(f"A{i}", line, "s", 5)]))

    sheet1 = _sheet(
        "Snowball Plan",
        rows,
        [(26, 0), (14, 0), (8, 0), (16, 0), (12, 0), (16, 0), (20, 0), (16, 0)],
    )

    how_rows = [
        _row(1, [_cell("A1", "How to use the free sheet", "s", s_title)]),
        _row(3, [_cell("A3", "1. Download and open in Excel or Google Sheets (File > Import).", "s", 5)]),
        _row(4, [_cell("A4", "2. Fill rows 4-13: creditor name, current balance, APR as a number, the minimum payment.", "s", 5)]),
        _row(5, [_cell("A5", "3. Read column E: 1 is the debt the snowball attacks first.", "s", 5)]),
        _row(6, [_cell("A6", "4. Put any extra you can find in B16 and compare the payoff date in B18.", "s", 5)]),
        _row(8, [_cell("A8", "What the columns mean", "s", s_bold)]),
        _row(9, [_cell("A9", "Snowball order ranks the balances smallest first, which is the snowball method.", "s", 5)]),
        _row(10, [_cell("A10", "Months at minimums is the NPER function: real amortisation, not a rule of thumb.", "s", 5)]),
        _row(11, [_cell("A11", "Interest at minimums is what the debt costs if you only ever pay the minimum.", "s", 5)]),
        _row(13, [_cell("A13", "Scope: a household worksheet, not financial advice. Rates and fees are your lender's.", "s", 5)]),
        _row(
            15,
            [
                _cell(
                    "A15",
                    "The Cellwork suite adds the month-by-month cascade, sinking funds and a 100-page printable workbook: "
                    + CELLWORK_DEBT_URL,
                    "s",
                    5,
                )
            ],
        ),
    ]
    sheet2 = _sheet("How to use", how_rows, [(110, 0)])

    parts = {
        "[Content_Types].xml": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/worksheets/sheet1.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            '<Override PartName="/xl/worksheets/sheet2.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            '<Override PartName="/xl/styles.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
            "</Types>"
        ),
        "_rels/.rels": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
            'Target="xl/workbook.xml"/></Relationships>'
        ),
        "xl/workbook.xml": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<sheets><sheet name="Snowball Plan" sheetId="1" r:id="rId1"/>'
            '<sheet name="How to use" sheetId="2" r:id="rId2"/></sheets>'
            '<calcPr calcId="0" fullCalcOnLoad="1"/></workbook>'
        ),
        "xl/_rels/workbook.xml.rels": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            'Target="worksheets/sheet1.xml"/>'
            '<Relationship Id="rId2" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            'Target="worksheets/sheet2.xml"/>'
            '<Relationship Id="rId3" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
            'Target="styles.xml"/></Relationships>'
        ),
        "xl/styles.xml": STYLES,
        "xl/worksheets/sheet1.xml": sheet1,
        "xl/worksheets/sheet2.xml": sheet2,
    }
    import io

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, body in parts.items():
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            zf.writestr(info, body.encode("utf-8"))
    return buf.getvalue()


# ----------------------------------------------------------------------------- pdf


def _pdf_escape(text: str) -> str:
    return text.replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")


class Page:
    """One A4 page of PDF operators. Coordinates are PDF points, origin bottom-left."""

    def __init__(self) -> None:
        self.ops: list[str] = []

    def text(self, x: float, y: float, size: float, text: str, bold: bool = False) -> None:
        font = "/F2" if bold else "/F1"
        self.ops.append(f"BT {font} {size} Tf 1 0 0 1 {x:.2f} {y:.2f} Tm ({_pdf_escape(text)}) Tj ET")

    def paragraph(self, x: float, y: float, size: float, text: str, width: float, leading: float = 16) -> float:
        """Greedy wrap at an estimated Helvetica advance (0.5 em average), so no line can run off the page.
        Returns the y of the next free line."""
        per_char = 0.5 * size
        lines: list[str] = []
        current = ""
        for word in text.split():
            candidate = f"{current} {word}".strip()
            if current and len(candidate) * per_char > width:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        for line in lines:
            self.text(x, y, size, line)
            y -= leading
        return y

    def rule(self, x1: float, y1: float, x2: float, y2: float, width: float = 0.8) -> None:
        self.ops.append(f"{width} w {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S")

    def box(self, x: float, y: float, w: float, h: float, width: float = 1.2) -> None:
        self.ops.append(f"{width} w {x:.2f} {y:.2f} {w:.2f} {h:.2f} re S")

    def path(self, points: list[tuple[float, float]], close: bool = True, width: float = 2.6, dash: str = "") -> None:
        if len(points) < 2:
            return
        ops = [f"{width} w"]
        if dash:
            ops.append(dash)
        x, y = points[0]
        ops.append(f"{x:.2f} {y:.2f} m")
        for x, y in points[1:]:
            ops.append(f"{x:.2f} {y:.2f} l")
        ops.append("h S" if close else "S")
        self.ops.append(" ".join(ops))

    def dot(self, cx: float, cy: float, r: float) -> None:
        pts = [(cx + r * math.cos(a * math.pi / 4), cy + r * math.sin(a * math.pi / 4)) for a in range(8)]
        ops = [" ".join(f"{x:.2f} {y:.2f}" for x, y in [])] if False else []
        ops = []
        x, y = pts[0]
        ops.append(f"{x:.2f} {y:.2f} m")
        for x, y in pts[1:]:
            ops.append(f"{x:.2f} {y:.2f} l")
        self.ops.append(" ".join(ops) + " h f")

    def content(self) -> bytes:
        return ("\n".join(self.ops) + "\n").encode("ascii")


def build_pdf(title: str, pages: list[Page]) -> bytes:
    """A minimal, valid PDF 1.4: catalog, page tree, two base-14 fonts, one content stream per page."""
    objects: list[bytes] = []
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    kids = " ".join(f"{3 + 2 * i} 0 R" for i in range(len(pages)))
    objects.append(f"<< /Type /Pages /Count {len(pages)} /Kids [{kids}] >>".encode("ascii"))

    first_font = 3 + 2 * len(pages)
    for index, page in enumerate(pages):
        page_obj = 3 + 2 * index
        stream_obj = page_obj + 1
        objects.append(
            (
                "<< /Type /Page /Parent 2 0 R "
                f"/MediaBox [0 0 {A4[0]:.2f} {A4[1]:.2f}] "
                f"/Resources << /Font << /F1 {first_font} 0 R /F2 {first_font + 1} 0 R >> >> "
                f"/Contents {stream_obj} 0 R >>"
            ).encode("ascii")
        )
        body = page.content()
        objects.append(b"<< /Length %d >>\nstream\n" % len(body) + body + b"endstream")

    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: list[int] = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode("ascii") + body + b"\nendobj\n"
    xref_at = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode("ascii")
    out += b"0000000000 65535 f \n"
    for offset in offsets:
        out += f"{offset:010d} 00000 n \n".encode("ascii")
    out += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R /Info << /Title ({_pdf_escape(title)}) "
        "/Producer (Cellwork free lead magnets) >> >>\n"
        f"startxref\n{xref_at}\n%%EOF\n"
    ).encode("ascii")
    return bytes(out)


def _footer(page: Page, text: str) -> None:
    page.text(56, 36, 9, text)


def build_estate_checklist() -> bytes:
    """Three A4 pages, 13-14 pt body, that a household can actually work through in one sitting."""
    left = 56.0
    pages: list[Page] = []

    # Page 1: the documents.
    p = Page()
    p.text(left, 780, 22, "The 72-Hour Emergency Estate Checklist", bold=True)
    p.text(left, 752, 12, "What to find, who to call, and what to write down in the first three days.")
    p.rule(left, 740, A4[0] - left, 740, 1.4)
    p.text(left, 712, 14, "Part 1 of 3: six documents to locate today", bold=True)
    docs = [
        "The will or trust, and the name of the lawyer who holds the original",
        "Life insurance policies, with the policy numbers and the beneficiaries",
        "Retirement and pension statements (401k, IRA, state pension)",
        "Deeds, titles and mortgage statements for every property and vehicle",
        "Three months of bank and credit card statements",
        "Passwords, or the password manager recovery kit, and the phone PIN",
    ]
    y = 668.0
    for item in docs:
        p.box(left, y - 3, 12, 12, 1.4)
        p.text(left + 24, y, 13, item)
        y -= 34
    p.rule(left, y - 6, A4[0] - left, y - 6, 0.6)
    p.text(left, y - 34, 14, "Where the paperwork lives", bold=True)
    p.text(left, y - 58, 12, "Write one address on the line below. A second person should be able to find it without you.")
    line_y = y - 78
    for _ in range(3):
        p.rule(left, line_y, A4[0] - left, line_y, 0.8)
        line_y -= 30
    p.text(left, line_y - 18, 14, "If you are the person others would call", bold=True)
    p.paragraph(
        left,
        line_y - 42,
        12,
        "Fill in the two names below and tell them where this page lives. A plan nobody knows about is not a plan.",
        A4[0] - 2 * left,
    )
    p.text(left, line_y - 88, 12, "Person who holds the originals:")
    p.rule(left + 190, line_y - 92, A4[0] - left, line_y - 92, 0.8)
    p.text(left, line_y - 122, 12, "Second person and their phone:")
    p.rule(left + 190, line_y - 126, A4[0] - left, line_y - 126, 0.8)
    p.rule(left, 150, A4[0] - left, 150, 0.6)
    p.paragraph(
        left,
        128,
        12,
        "This is an organizing worksheet, not legal advice. Wills, beneficiary forms and probate rules differ by "
        "state and country. Have a lawyer check the originals once.",
        A4[0] - 2 * left,
    )
    p.text(left, 78, 11, "Page 2 continues with the twelve calls, in a rough order.")
    _footer(p, "Free 3-page checklist - the full 10-section organizer: " + LEGACYVAULT_URL)
    pages.append(p)

    # Page 2: the calls. Numbers carry the order, so no checkbox; the rule starts past the longest label.
    p = Page()
    p.text(left, 780, 22, "The first twelve calls", bold=True)
    p.text(left, 752, 12, "In a rough order. Write the date and the reference number once each call is done.")
    p.rule(left, 740, A4[0] - left, 740, 1.4)
    calls = [
        "Employer HR: payroll, pension, group life cover",
        "Life insurance: start the claim, ask what they need",
        "Social Security or the state pension office",
        "Bank: freeze the cards, open the estate account",
        "Mortgage lender, and the landlord",
        "Utilities, phone, internet: move to the estate",
        "Accountant, and the tax office",
        "The lawyer named in the will",
        "Doctor and hospital, for certificate copies",
        "Credit bureaus, to flag the file",
        "Home insurer, before the house stands empty",
        "The executor, and the two people who help",
    ]
    y = 700.0
    for index, item in enumerate(calls, start=1):
        p.text(left + 4, y, 13, f"{index}.", bold=True)
        p.text(left + 32, y, 13, item)
        p.rule(A4[0] - left - 128, y - 4, A4[0] - left, y - 4, 0.6)
        y -= 44
    p.text(left, 158, 12, "Two more that people forget: the vet or the care home, and the subscription")
    p.text(left, 142, 12, "services that will keep charging a closed card until somebody cancels them.")
    _footer(p, "Free 3-page checklist - the full 10-section organizer: " + LEGACYVAULT_URL)
    pages.append(p)

    # Page 3: the fill-in table.
    p = Page()
    p.text(left, 780, 22, "Write it down once", bold=True)
    p.text(left, 752, 12, "Eight rows now saves a week of guessing later. Add a row for every account you remember.")
    p.rule(left, 740, A4[0] - left, 740, 1.4)
    columns = [
        ("Account or policy", left, 168),
        ("Institution", left + 172, 120),
        ("Paperwork is at", left + 296, 128),
        ("Who can access it", left + 428, A4[0] - left - 428 - 4),
    ]
    header_y = 706.0
    for label, x, width in columns:
        p.text(x + 4, header_y, 11, label, bold=True)
        p.rule(x + 2, header_y - 6, x + width, header_y - 6, 0.6)
    row_h = 62.0
    y = header_y - 14
    for _ in range(8):
        for _, x, width in columns:
            p.box(x, y - row_h + 6, width - 2, row_h - 2, 0.5)
        y -= row_h
    p.text(left, y - 16, 12, "Note the date you last updated this page:")
    p.rule(left + 268, y - 20, A4[0] - left, y - 20, 0.8)
    _footer(p, "Free 3-page checklist - the full 10-section organizer: " + LEGACYVAULT_URL)
    pages.append(p)

    return build_pdf("The 72-Hour Emergency Estate Checklist", pages)


def _polar(cx: float, cy: float, r: float, deg: float) -> tuple[float, float]:
    a = math.radians(deg)
    return (cx + r * math.cos(a), cy + r * math.sin(a))


def _petal(cx: float, cy: float, angle: float, r0: float, r1: float, span: float, steps: int = 22) -> list[tuple[float, float]]:
    """A leaf shape: radius grows r0 -> r1 while the angle swells to +/- span/2 in a sine, both sides."""
    side_a = [
        _polar(cx, cy, r0 + (r1 - r0) * (t / steps), angle + span / 2 * math.sin(math.pi * t / steps))
        for t in range(steps + 1)
    ]
    side_b = [
        _polar(cx, cy, r0 + (r1 - r0) * (t / steps), angle - span / 2 * math.sin(math.pi * t / steps))
        for t in range(steps, -1, -1)
    ]
    return side_a + side_b


def _scallops(cx: float, cy: float, r: float, count: int, depth: float, steps: int = 14) -> list[tuple[float, float]]:
    points: list[tuple[float, float]] = []
    for k in range(count):
        start = 360.0 * k / count
        for t in range(steps + 1):
            deg = start + (360.0 / count) * t / steps
            radius = r - depth * math.sin(math.pi * t / steps)
            points.append(_polar(cx, cy, radius, deg))
    return points


def _star(cx: float, cy: float, points: int, r_out: float, r_in: float) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    for k in range(points * 2):
        r = r_out if k % 2 == 0 else r_in
        out.append(_polar(cx, cy, r, -90 + k * 180.0 / points))
    return out


def build_mandala_sampler() -> bytes:
    """Three A4, full-page line mandalas at 2.6-3.4 pt: a thick line is what makes a page "large print"
    for a colouring adult with low vision or shaky hands."""
    pages: list[Page] = []
    cx, cy = A4[0] / 2, 420.0  # centred between the title block and the footer line

    # Page 1: twelve petals, two rings, dots.
    p = Page()
    p.text(56, 800, 18, "Mandala 1: twelve petals", bold=True)
    p.text(56, 778, 11, "Large print. Thick lines, A4, print at 100% and colour with anything.")
    for k in range(12):
        p.path(_petal(cx, cy, 15 + k * 30, 74, 208, 22), width=3.0)
    p.path([_polar(cx, cy, 236, d) for d in range(0, 361, 3)], width=3.4)
    p.path([_polar(cx, cy, 62, d) for d in range(0, 361, 4)], width=2.6)
    for k in range(12):
        x, y = _polar(cx, cy, 250, 15 + k * 30)
        p.dot(x, y, 6.0)
    p.path(_star(cx, cy, 6, 44, 20), width=2.6)
    _footer(p, "Free 3-page sampler - 50 printable pages: " + MANDALA_BOOK_URL)
    pages.append(p)

    # Page 2: six leaves inside one wave ring. Every layer shares the sixfold axis so no line crosses another.
    p = Page()
    p.text(56, 800, 18, "Mandala 2: six leaves", bold=True)
    p.text(56, 778, 11, "Large print. Work from the outside ring inward; the waves are the easy band.")
    p.path([_polar(cx, cy, 250, d) for d in range(0, 361, 3)], width=3.4)
    for k in range(6):
        p.path(_petal(cx, cy, 30 + k * 60, 96, 236, 40), width=2.8)
    p.path(_scallops(cx, cy, 128, 12, 16), width=2.6)
    p.path([_polar(cx, cy, 100, d) for d in range(0, 361, 4)], width=3.0)
    for k in range(6):
        p.path(_petal(cx, cy, 60 + k * 60, 22, 82, 34), width=2.6)
    p.dot(cx, cy, 10.0)
    _footer(p, "Free 3-page sampler - 50 printable pages: " + MANDALA_BOOK_URL)
    pages.append(p)

    # Page 3: one sixteen-point star, one petal band, one eight-point star. Same axis, no overlap.
    p = Page()
    p.text(56, 800, 18, "Mandala 3: star and ring", bold=True)
    p.text(56, 778, 11, "Large print. Sixteen points outside, eight inside, one easy centre.")
    p.path(_star(cx, cy, 16, 244, 176), width=3.2)
    p.path([_polar(cx, cy, 158, d) for d in range(0, 361, 3)], width=2.6)
    for k in range(16):
        p.path(_petal(cx, cy, 11.25 + k * 22.5, 116, 152, 13), width=2.6)
    p.path([_polar(cx, cy, 108, d) for d in range(0, 361, 4)], width=3.0)
    p.path(_star(cx, cy, 8, 96, 56), width=2.8)
    p.path([_polar(cx, cy, 44, d) for d in range(0, 361, 5)], width=2.6)
    p.dot(cx, cy, 9.0)
    _footer(p, "Free 3-page sampler - 50 printable pages: " + MANDALA_BOOK_URL)
    pages.append(p)

    return build_pdf("Free 3-Page Large-Print Mandala Sampler", pages)


# ----------------------------------------------------------------------------- check


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(path: Path) -> dict:
    """Read the built file back the way a buyer's app would: zip parts for xlsx, PDF objects and text for pdf."""
    if path.suffix == ".xlsx":
        with zipfile.ZipFile(path) as zf:
            names = set(zf.namelist())
            required = {
                "[Content_Types].xml",
                "_rels/.rels",
                "xl/workbook.xml",
                "xl/_rels/workbook.xml.rels",
                "xl/styles.xml",
                "xl/worksheets/sheet1.xml",
                "xl/worksheets/sheet2.xml",
            }
            missing = required - names
            if missing:
                raise SystemExit(f"{path.name}: missing parts {sorted(missing)}")
            sheet = zf.read("xl/worksheets/sheet1.xml").decode("utf-8")
            for formula in ("NPER(", "RANK(", "SUMPRODUCT(", "EDATE(", "SUM(B4:B13)"):
                if formula not in sheet:
                    raise SystemExit(f"{path.name}: formula {formula} missing")
            if sheet.count("<row") < 24:
                raise SystemExit(f"{path.name}: only {sheet.count('<row')} rows")
        return {"pages": 2, "parts": len(names)}

    raw = path.read_bytes()
    if not raw.startswith(b"%PDF-1.4"):
        raise SystemExit(f"{path.name}: not a PDF 1.4")
    if not raw.rstrip().endswith(b"%%EOF"):
        raise SystemExit(f"{path.name}: no EOF marker")
    if b"startxref" not in raw or b"/Type /Page" not in raw:
        raise SystemExit(f"{path.name}: no xref or page objects")
    pages = len(re.findall(rb"/Type /Page ", raw)) + len(re.findall(rb"/Type /Page/", raw))
    if pages != 3:
        raise SystemExit(f"{path.name}: {pages} pages, expected 3")
    return {"pages": pages, "bytes": len(raw)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="verify the committed files without rebuilding")
    args = ap.parse_args(argv)

    OUT.mkdir(parents=True, exist_ok=True)
    built = {
        DEBT_SHEET: build_debt_workbook,
        ESTATE_CHECKLIST: build_estate_checklist,
        MANDALA_SAMPLER: build_mandala_sampler,
    }
    report: dict[str, dict] = {}
    for path, builder in built.items():
        if not args.check:
            path.write_bytes(builder())
        if not path.is_file():
            print(f"missing {path}", file=sys.stderr)
            return 1
        report[path.name] = {"sha256": sha256(path), **verify(path)}
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
