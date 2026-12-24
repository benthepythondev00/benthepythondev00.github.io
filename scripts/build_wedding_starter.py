"""Rebuild the free workbook with XlsxWriter 3.3.7. No API or customer data."""
from datetime import datetime
from pathlib import Path

import json

import xlsxwriter

OUT = Path(__file__).resolve().parents[1] / "spreadsheets/wedding-budget-spreadsheet"
SUITE = json.loads((OUT.parents[1] / "config/cellwork-wedding-suite.json").read_text())
LIMIT, GUESTS, RATE = 15000, 80, 85
CATEGORIES = [
    ("Venue", 4200, 4400),
    ("Food and drinks", None, None),
    ("Photography", 1500, None),
    ("Music", 650, None),
    ("Flowers", 450, None),
    ("Attire", 750, None),
    ("Stationery", 150, None),
    ("Transport", 300, None),
    ("Other", 0, None),
]


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    with xlsxwriter.Workbook(OUT / "cellwork-wedding-budget.xlsx") as book:
        book.set_properties({"title": "Wedding budget starter", "author": "Cellwork",
                             "created": datetime(2026, 12, 24)})
        sheet = book.add_worksheet("Wedding budget")
        sheet.hide_gridlines(2)
        sheet.set_column("A:A", 30)
        sheet.set_column("B:E", 20)
        sheet.set_default_row(24)
        sheet.set_row(0, 34)
        sheet.set_landscape()
        sheet.set_paper(9)
        sheet.fit_to_pages(1, 1)
        sheet.print_area("A1:E24")
        sheet.freeze_panes(7, 1)
        for row in (1, 19, 20, 21, 22):
            sheet.set_row(row, 32)

        def style(bg="#FFFFFF", fg="#141413", bold=False, number=None, size=11):
            fmt = book.add_format(dict(bg_color=bg, font_color=fg, bold=bold,
                                       font_size=size, valign="vcenter", indent=1))
            if number:
                fmt.set_num_format(number)
            return fmt

        usd = '"$"#,##0.00;[Red]("$"#,##0.00);"$"0.00'
        title = style("#141413", "#FFFFFF", True, size=16)
        heading = style("#7C2634", "#FFFFFF", True)
        label, note = style(bold=True), style("#EFEFEA", size=10)
        note.set_text_wrap()
        value, guests = style("#FFF2C6", number=usd), style("#FFF2C6", number="0")
        calculated = style("#F8F8F5", number=usd)
        total = style("#F8E8EB", "#69212D", True, usd)

        sheet.merge_range("A1:E1", "Cellwork    /    Wedding budget starter", title)
        sheet.merge_range("A2:E2", "Example in USD. Edit yellow cells. Rename fixed categories as needed. Keep the food formula in B9.", note)
        for row, name, n, fmt, hint in [
            (3, "Spending limit", LIMIT, value, "Use the amount available for the whole wedding."),
            (4, "Guests", GUESTS, guests, "Change this count to compare invitation lists."),
            (5, "Food per guest", RATE, value, "Include drinks, tax and service in this rate."),
        ]:
            sheet.write(f"A{row}", name, label)
            sheet.write(f"B{row}", n, fmt)
            sheet.merge_range(f"C{row}:E{row}", hint, note)
        sheet.write_row("A7", ["Category", "Estimate", "Actual", "Forecast", "Over / under"], heading)
        estimates = paid = projected = 0
        for i, (name, estimate, actual) in enumerate(CATEGORIES, 8):
            sheet.write(f"A{i}", name, label)
            if estimate is None:
                estimate = GUESTS * RATE
                sheet.write_formula(f"B{i}", "=B4*B5", calculated, estimate)
            else:
                sheet.write(f"B{i}", estimate, value)
            sheet.write(f"C{i}", actual, value)
            forecast = estimate if actual is None else actual
            estimates += estimate
            paid += actual or 0
            projected += forecast
            sheet.write_formula(f"D{i}", f'=IF(ISNUMBER(C{i}),C{i},B{i})', calculated, forecast)
            sheet.write_formula(f"E{i}", f"=D{i}-B{i}", calculated, forecast - estimate)
        sheet.write("A17", "Totals", label)
        for col, result in zip("BCDE", [estimates, paid, projected, projected - estimates]):
            sheet.write_formula(f"{col}17", f"=SUM({col}8:{col}16)", total, result)
        sheet.write("A18", "Budget remaining", label)
        sheet.write_formula("B18", "=B3-D17", total, LIMIT - projected)
        sheet.merge_range("C18:E18", "A negative balance means you are over your limit.", note)
        for row, text in enumerate([
            "Enter final category costs only, including any deposit. Clear the example venue actual in C8 before you start.",
            "A blank actual keeps your estimate in the forecast. Enter 0 for a waived charge. Actual totals only include filled cells.",
            "Food scales with headcount until you enter its final cost in C9. Clear C9 to try another guest count.",
            "Over / under = forecast minus estimate. Positive means over. Use Other for expenses outside the listed categories.",
        ], 20):
            sheet.merge_range(f"A{row}:E{row}", text, note)
        sheet.merge_range("A24:E24", "")
        sheet.write_url("A24", SUITE["checkoutUrl"] + "?utm_source=cellwork_starter&utm_medium=xlsx&utm_campaign=wedding_budget", string="View the full Cellwork Wedding Suite on Gumroad")
        for cells in ["B3", "B4", "B5", "B8", "B10:B16", "C8:C16"]:
            sheet.data_validation(cells, dict(validate="integer" if cells == "B4" else "decimal",
                                              criteria=">=", value=0, error_message="Use a nonnegative number, with whole guests."))


if __name__ == "__main__":
    build()
