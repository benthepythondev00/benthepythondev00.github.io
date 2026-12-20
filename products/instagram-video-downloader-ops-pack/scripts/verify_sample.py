#!/usr/bin/env python3
"""Verify the documented workflow rule and time-budget formula on the public sample.

Prints one JSON summary and exits non-zero when the sample differs from the
documented flags (+20% and -25%) or the raw-grid time budget math differs.
"""
from __future__ import annotations

import ast
import csv
import io
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "examples" / "studio_reel_sample.csv"
EXPECTED = ROOT / "examples" / "expected_flags.csv"
BUDGET = ROOT / "examples" / "time_budget_template.csv"
CELL_REF = re.compile(r"\b([A-Z]+)(\d+)\b")


def parse_timestamp(value: str) -> float:
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("captured_at needs a time zone")
    return stamp.astimezone(timezone.utc).timestamp()


def review_changes(rows: list[dict], minimum_percent: float = 10.0) -> list[dict]:
    """Compare consecutive readings by id and unit, flagging inclusive changes."""
    series: dict[tuple[str, str], dict[float, tuple[float, dict]]] = {}
    for row in rows:
        row_id = str(row.get("id", "")).strip()
        unit = str(row.get("unit", "")).strip()
        if not row_id or not unit:
            raise ValueError("id and unit are required")
        value = float(row["video_plays"])
        if value <= 0:
            raise ValueError("video_plays must be positive")
        stamp = parse_timestamp(str(row["captured_at"]).strip())
        points = series.setdefault((row_id, unit), {})
        if stamp in points and points[stamp][0] != value:
            raise ValueError("conflicting observations at one time")
        points[stamp] = (value, row)
    flags: list[dict] = []
    for (_row_id, unit), points in series.items():
        ordered = sorted(points.items())
        for index in range(1, len(ordered)):
            previous = ordered[index - 1][1][0]
            value, row = ordered[index][1]
            change = 100 * (value - previous) / previous
            if abs(change) >= minimum_percent:
                flags.append({
                    "id": row["id"],
                    "entity_name": row["entity_name"],
                    "video_plays": value,
                    "unit": unit,
                    "captured_at": row["captured_at"],
                    "previous": previous,
                    "change_percent": round(change, 2),
                })
    return flags


def column_index(letters: str) -> int:
    number = 0
    for char in letters:
        number = number * 26 + (ord(char) - 64)
    return number - 1


def _arithmetic(expression: str) -> float:
    tree = ast.parse(expression, mode="eval")

    def walk(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = walk(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            left, right = walk(node.left), walk(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            return left / right
        raise ValueError("unsupported formula token")

    return walk(tree)


def resolve_budget_grid(grid: list[list[str]], overrides: dict[str, float] | None = None) -> dict[str, float]:
    """Resolve the workbook from raw csv.reader coordinates A1..Bn, like a spreadsheet."""
    cells: dict[str, str] = {}
    label_cells: dict[str, str] = {}
    for row_index, row in enumerate(grid, 1):
        for col_index, value in enumerate(row):
            ref = f"{chr(65 + col_index)}{row_index}"
            cells[ref] = value
            if col_index == 0 and row_index > 1:
                label_cells[value] = f"B{row_index}"
    for label, value in (overrides or {}).items():
        if label not in label_cells:
            raise ValueError(f"unknown input label: {label}")
        cells[label_cells[label]] = str(value)
    memo: dict[str, float] = {}

    def evaluate(ref: str) -> float:
        if ref in memo:
            return memo[ref]
        raw = cells[ref].strip()
        if raw.startswith("="):
            expression = CELL_REF.sub(
                lambda match: repr(evaluate(match.group(0))),
                raw[1:],
            )
            value = _arithmetic(expression)
        else:
            value = float(raw)
        memo[ref] = value
        return value

    result = {}
    for row_index, row in enumerate(grid, 1):
        if row_index == 1 or not row:
            continue
        label = row[0]
        if not label:
            continue
        if label == "net_usd":
            result[label] = round(evaluate(f"B{row_index}"), 2)
        else:
            result[label] = float(cells[label_cells[label]])
    return result


def load_rows(path: Path) -> list[dict]:
    return list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8"))))


def verify() -> dict:
    rows = load_rows(SAMPLE)
    flags = review_changes(rows)
    expected = load_rows(EXPECTED)
    normalized = [
        {
            "id": item["id"],
            "entity_name": item["entity_name"],
            "video_plays": float(item["video_plays"]),
            "unit": item["unit"],
            "captured_at": item["captured_at"],
            "previous": float(item["previous"]),
            "change_percent": float(item["change_percent"]),
        }
        for item in expected
    ]
    if flags != normalized:
        raise AssertionError(f"sample flags differ: {flags!r} != {normalized!r}")
    grid = list(csv.reader(io.StringIO(BUDGET.read_text(encoding="utf-8"))))
    base = resolve_budget_grid(grid)
    example = resolve_budget_grid(grid, {"minutes_saved": 5, "monthly_expenses_usd": 50})
    if base["net_usd"] != 0.0:
        raise AssertionError(f"default time budget should be 0, got {base['net_usd']}")
    if example["net_usd"] != 250.0:
        raise AssertionError(f"example time budget should be 250, got {example['net_usd']}")
    return {
        "rows": len(rows),
        "flags": len(flags),
        "flag_percents": [item["change_percent"] for item in flags],
        "default_net_usd": base["net_usd"],
        "example_net_usd": example["net_usd"],
    }


def main() -> int:
    try:
        print(json.dumps(verify()))
    except Exception as exc:  # noqa: BLE001 - one-line CLI failure
        print(f"verify_sample failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
