"""Raw-grid time budget resolver for takeoffops."""

from __future__ import annotations

import ast
import csv
import io
import json
import math
import re
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import __version__
from .core import ValidationError
from .review import PACK_NAME, PRICE_USD, PRODUCT_NAME, PRODUCT_URL, STARTER_REPO

TOOL_NAME = "takeoffops"
CELL_REF = re.compile(r"\$?[A-Za-z]{1,3}\$?[0-9]{1,6}")


def attribution() -> Dict[str, Any]:
    return {
        "product": PRODUCT_NAME,
        "pack": PACK_NAME,
        "price_usd": PRICE_USD,
        "starter_repo": STARTER_REPO,
        "paid_pack_url": (
            f"{PRODUCT_URL}?utm_source=cli_report&utm_medium=oss_starter"
            "&utm_campaign=oss-construction-takeoff-bid-ops-pack"
        ),
    }


def column_index(letters: str) -> int:
    number = 0
    for char in letters.upper():
        number = number * 26 + (ord(char) - ord("A") + 1)
    return number - 1


def column_letters(index: int) -> str:
    letters = ""
    current = index + 1
    while current > 0:
        current, remainder = divmod(current - 1, 26)
        letters = chr(ord("A") + remainder) + letters
    return letters


def _cell_name(row_index: int, col_index: int) -> str:
    return f"{column_letters(col_index)}{row_index}"


def _arithmetic(expression: str) -> float:
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ValidationError(["Unsupported formula syntax"]) from exc

    def walk(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if (
            isinstance(node, ast.Constant)
            and isinstance(node.value, (int, float))
            and not isinstance(node.value, bool)
        ):
            return float(node.value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = walk(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp) and isinstance(
            node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)
        ):
            left = walk(node.left)
            right = walk(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if right == 0:
                raise ValidationError(["Division by zero in formula"])
            return left / right
        raise ValidationError(["Unsupported formula operation"])

    return walk(tree)


def load_grid(path: Path) -> List[List[str]]:
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except FileNotFoundError as exc:
        raise ValidationError([f"file: not found: {path}"]) from exc
    reader = csv.reader(io.StringIO(text))
    grid = [row for row in reader]
    while grid and not any(cell.strip() for cell in grid[-1]):
        grid.pop()
    if not grid:
        raise ValidationError([f"Workbook is empty: {path}"])
    return grid


def _format_override(value: float) -> str:
    if not math.isfinite(value):
        raise ValidationError(["Override value must be a finite number"])
    text = format(Decimal(str(value)), "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def resolve_budget_grid(
    grid: List[List[str]], overrides: Optional[Dict[str, float]] = None
) -> Dict[str, Any]:
    cells: Dict[str, str] = {}
    label_cells: Dict[str, str] = {}
    for row_index, row in enumerate(grid, 1):
        for col_index, value in enumerate(row):
            cells[_cell_name(row_index, col_index)] = value.strip()
        if row_index > 1 and row and row[0].strip():
            label_cells[row[0].strip()] = _cell_name(row_index, 1)
    if len(grid) < 2 or not label_cells:
        raise ValidationError(["Workbook needs an input,value header and label rows"])
    for label, value in (overrides or {}).items():
        if label not in label_cells:
            raise ValidationError([f"Unknown input label: {label}"])
        cells[label_cells[label]] = _format_override(value)

    memo: Dict[str, float] = {}
    visiting: set = set()

    def evaluate(ref: str) -> float:
        if ref in memo:
            return memo[ref]
        if ref in visiting:
            raise ValidationError([f"Circular formula reference at {ref}"])
        raw = cells.get(ref)
        if raw is None or raw == "":
            raise ValidationError([f"Cell {ref} is empty"])
        if raw.startswith("="):
            visiting.add(ref)
            expression = CELL_REF.sub(
                lambda match: repr(evaluate(match.group(0).replace("$", "").upper())),
                raw[1:],
            )
            value = _arithmetic(expression)
            visiting.remove(ref)
        else:
            try:
                value = float(raw)
            except ValueError as exc:
                raise ValidationError([f"Cell {ref} is not a number or formula: {raw}"]) from exc
            if not math.isfinite(value):
                raise ValidationError([f"Cell {ref} is not a finite number"])
        memo[ref] = value
        return value

    values: Dict[str, float] = {}
    for row_index, row in enumerate(grid, 1):
        if row_index == 1 or not row:
            continue
        label = row[0].strip()
        if not label:
            continue
        value = evaluate(label_cells[label])
        values[label] = round(value, 2) if label == "net_usd" else value
    formula = ""
    if "net_usd" in label_cells:
        formula = cells.get(label_cells["net_usd"], "")
    return {"values": values, "formula": formula, "label_cells": label_cells}


def budget_payload(path: Path, overrides: Optional[Dict[str, float]] = None, pack_price: float = 139.0) -> Dict[str, Any]:
    if not math.isfinite(pack_price) or pack_price <= 0:
        raise ValidationError(["--pack-price: expected a finite number greater than 0"])
    grid = load_grid(path)
    resolved = resolve_budget_grid(grid, overrides)
    values = resolved["values"]
    derived: Dict[str, Any] = {}
    volume_key = next(
        (key for key in ("monthly_bid_changes", "monthly_reviews", "monthly_records") if key in values),
        None,
    )
    if volume_key and "minutes_saved" in values:
        hours = values[volume_key] * values["minutes_saved"] / 60.0
        derived["hours_saved_per_month"] = round(hours, 2)
        if "hourly_cost_usd" in values:
            derived["labor_savings_usd"] = round(hours * values["hourly_cost_usd"], 2)
    net = values.get("net_usd")
    payback_days = None
    first_year_net = None
    if net is not None:
        if net > 0:
            payback_days = round(pack_price / (net / 30.0), 2)
        first_year_net = round(net * 12.0 - pack_price, 2)
    return {
        "generated_by": f"{TOOL_NAME} {__version__}",
        "workbook": str(path),
        "formula": resolved["formula"],
        "values": values,
        "derived": derived,
        "pack_price_usd": round(float(pack_price), 2),
        "payback_days": payback_days,
        "first_year_net_usd": first_year_net,
        "attribution": attribution(),
    }


def budget_markdown(payload: Dict[str, Any]) -> str:
    lines = ["# Construction Bid Review Time Budget", ""]
    for label, value in payload["values"].items():
        lines.append(f"- {label}: {value}")
    if payload["derived"]:
        lines.append("")
        for label, value in payload["derived"].items():
            lines.append(f"- {label}: {value}")
    lines.extend(
        [
            "",
            f"- Pack price: ${payload['pack_price_usd']:.2f}",
            (
                f"- Payback days: {payload['payback_days']:.2f}"
                if payload["payback_days"] is not None
                else "- Payback days: n/a"
            ),
            (
                f"- First-year net: ${payload['first_year_net_usd']:.2f}"
                if payload["first_year_net_usd"] is not None
                else "- First-year net: n/a"
            ),
            "",
        ]
    )
    return "\n".join(lines)
