#!/usr/bin/env python3
"""Build the free Cellwork Trade P&L & Job-Costing starter (.xlsx).

Ungated sample published with the SSR landing page at
cellwork/trade-bookkeeping/. Re-run after editing the numbers below:
    python3 scripts/build_cellwork_trade_starter.py
Example figures are labelled EXAMPLE on every sheet; formulas are live
SUM / difference / margin cells so a reader can change a yellow input
and watch the totals move, the same way the full suite works.
"""
import pathlib

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

OUT = pathlib.Path(__file__).resolve().parent.parent / (
    "cellwork/trade-bookkeeping/cellwork-trade-pl-starter.xlsx"
)
INPUT_FILL = PatternFill("solid", fgColor="FFF3CD")
HEAD_FONT = Font(bold=True, size=13)
MONEY = '#,##0'
PCT = '0.0%'


def sheet_setup(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.page_setup.orientation = "portrait"
    ws.print_title_rows = "1:2"


def put(ws, cell, value, font=None, fill=None, fmt=None, wrap=False):
    c = ws[cell]
    c.value = value
    if font:
        c.font = font
    if fill:
        c.fill = fill
    if fmt:
        c.number_format = fmt
    if wrap:
        c.alignment = Alignment(wrap_text=True, vertical="top")
    return c


def main():
    wb = Workbook()

    # --- README -------------------------------------------------------------
    ws = wb.active
    ws.title = "README"
    sheet_setup(ws, [22, 95])
    put(ws, "A1", "Cellwork Trade P&L & Job-Costing Starter (free)", HEAD_FONT)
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
    row = 3
    for label, text in lines:
        put(ws, f"A{row}", label, Font(bold=True))
        put(ws, f"B{row}", text, wrap=True)
        ws.row_dimensions[row].height = 42
        row += 1

    # --- Quarter P&L ---------------------------------------------------------------
    ws = wb.create_sheet("Quarter P&L")
    sheet_setup(ws, [38, 18, 44])
    put(ws, "A1", "Trade profit and loss - one quarter (EXAMPLE figures)", HEAD_FONT)
    put(ws, "B1", "Amount ($)", Font(bold=True))
    put(ws, "C1", "Notes", Font(bold=True))

    def section(r, title):
        put(ws, f"A{r}", title, Font(bold=True))

    def line(r, label, value, note=""):
        put(ws, f"A{r}", label)
        put(ws, f"B{r}", value, fill=INPUT_FILL if isinstance(value, (int, float)) else None,
            fmt=MONEY if isinstance(value, (int, float)) else None)
        if note:
            put(ws, f"C{r}", note)

    def total(r, label, formula, note=""):
        put(ws, f"A{r}", label, Font(bold=True))
        put(ws, f"B{r}", formula, Font(bold=True), fmt=MONEY)
        if note:
            put(ws, f"C{r}", note)

    section(3, "Income")
    line(4, "Job revenue", 48000, "Invoiced job value this quarter")
    line(5, "Other income", 1200, "Call-out fees, scrap, refunds")
    total(6, "Total income", "=SUM(B4:B5)")
    section(8, "Direct job costs")
    line(9, "Materials", 9600, "At cost, before your markup")
    line(10, "Subcontractors", 4200)
    line(11, "Crew wages (direct)", 16800, "Hours on jobs x rate")
    total(12, "Total direct costs", "=SUM(B9:B11)")
    total(14, "Gross profit", "=B6-B12")
    put(ws, "A15", "Gross margin")
    put(ws, "B15", "=IF(B6=0,0,B14/B6)", fmt=PCT)
    section(17, "Overhead")
    for i, (label, value) in enumerate([
        ("Workshop / rent", 1800), ("Insurance", 900), ("Truck and fuel (overhead share)", 1500),
        ("Tools and equipment", 600), ("Phone and software", 450),
        ("Marketing", 750), ("Other overhead", 600),
    ]):
        line(18 + i, label, value)
    total(25, "Total overhead", "=SUM(B18:B24)")
    total(27, "Operating profit", "=B14-B25", "Before tax and owner drawings")
    put(ws, "A28", "Operating margin")
    put(ws, "B28", "=IF(B6=0,0,B27/B6)", fmt=PCT)
    put(ws, "A30", "Tax reserve rate (your accountant's rate)")
    put(ws, "B30", 0.25, fill=INPUT_FILL, fmt=PCT)
    put(ws, "A31", "Suggested reserve this quarter")
    put(ws, "B31", "=B27*B30", fmt=MONEY)
    put(ws, "C31", "Estimate only - not tax advice")
    ws.freeze_panes = "A3"

    # --- Job Costing ----------------------------------------------------------
    ws = wb.create_sheet("Job Costing")
    sheet_setup(ws, [24, 13, 13, 11, 13, 13, 13, 13, 13, 11])
    put(ws, "A1", "Job costing - worked examples (EXAMPLE jobs)", HEAD_FONT)
    heads = ["Job", "Price", "Materials", "Crew hrs", "Crew rate", "Crew cost",
             "Overhead $", "Total cost", "Profit", "Margin"]
    for col, h in enumerate(heads, 1):
        put(ws, f"{get_column_letter(col)}2", h, Font(bold=True))
    jobs = [
        ("Kitchen refit", 4800, 1320, 32, 45, 480),
        ("Bathroom remodel", 6500, 1900, 48, 45, 650),
        ("Emergency repair", 950, 180, 6, 45, 95),
    ]
    r = 3
    for name, price, mats, hrs, rate, ohd in jobs:
        put(ws, f"A{r}", name)
        for col, v in zip("BCDEG", [price, mats, hrs, rate, ohd]):
            put(ws, f"{col}{r}", v, fill=INPUT_FILL, fmt=MONEY if col != "D" else "0.0")
        put(ws, f"F{r}", f"=D{r}*E{r}", fmt=MONEY)          # crew cost
        put(ws, f"H{r}", f"=C{r}+F{r}+G{r}", fmt=MONEY)     # total cost
        put(ws, f"I{r}", f"=B{r}-H{r}", fmt=MONEY)          # profit
        put(ws, f"J{r}", f"=IF(B{r}=0,0,I{r}/B{r})", fmt=PCT)
        r += 1
    put(ws, "A7", "Check: Kitchen refit matches the free calculator at "
        "cellwork/calculators/trade-profit/ - $3,240 cost, $1,560 profit, 32.5% margin.")
    ws.freeze_panes = "A3"

    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
