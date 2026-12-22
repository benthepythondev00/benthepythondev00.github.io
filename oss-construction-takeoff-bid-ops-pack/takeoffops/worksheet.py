"""Bid revision review worksheet routing for takeoffops."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import __version__
from .core import ValidationError
from .review import PACK_NAME, PRICE_USD, PRODUCT_NAME, PRODUCT_URL, STARTER_REPO, attribution

TOOL_NAME = "takeoffops"
REQUIRED_COLUMNS = (
    "revision_id",
    "bid_package",
    "trade_match",
    "scope_match",
    "addendum_checked",
)
ALIASES = {
    "revision_id": ("revision_id", "revision", "submission", "submission_id", "record_id", "id"),
    "bid_package": ("bid_package", "package", "package_ref", "bid_ref", "scope_package"),
    "trade_match": ("trade_match", "trade_matched", "match_trade"),
    "scope_match": ("scope_match", "scope_matched", "match_scope"),
    "addendum_checked": ("addendum_checked", "addendum_reviewed", "checked_addendum"),
    "expected_status": ("expected_status", "expected_queue", "expected"),
}
STATUS_ORDER = ("Scope Review", "Addendum Check", "Ready")
FLAG_ORDER = (
    "trade_mismatch",
    "scope_mismatch",
    "addendum_unchecked",
    "shared_package",
    "expected_mismatch",
)
WORKSHEET_COLUMNS = (
    "revision_id",
    "bid_package",
    "trade_match",
    "scope_match",
    "addendum_checked",
    "status",
    "expected_status",
    "flags",
)


def normalize_header(name: Any) -> str:
    text = "" if name is None else str(name)
    text = text.strip().lstrip("\ufeff").lower()
    text = re.sub(r"[\s\-/]+", "_", text)
    text = re.sub(r"_+", "_", text)
    return text.strip("_")


def canonical_for_header(name: Any) -> Optional[str]:
    normalized = normalize_header(name)
    for canonical, accepted in ALIASES.items():
        if normalized in accepted:
            return canonical
    return None


def parse_flag(value: Any, field: str, line_no: int) -> bool:
    text = ("" if value is None else str(value)).strip().lower()
    if text in ("1", "true", "yes", "y"):
        return True
    if text in ("0", "false", "no", "n"):
        return False
    raise ValidationError([f"row {line_no}: {field} must be 0 or 1, got {value!r}"])


def _header_map(fieldnames: Sequence[str]) -> Tuple[Dict[str, str], List[str]]:
    actual: Dict[str, str] = {}
    for raw in fieldnames:
        canonical = canonical_for_header(raw)
        if canonical and canonical not in actual:
            actual[canonical] = raw
    missing = [column for column in REQUIRED_COLUMNS if column not in actual]
    return actual, missing


def worksheet_file(path: Path) -> Dict[str, Any]:
    try:
        with Path(path).open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            fieldnames = reader.fieldnames or []
            raw_rows = list(reader)
    except FileNotFoundError as exc:
        raise ValidationError([f"file: not found: {path}"]) from exc
    if not fieldnames:
        raise ValidationError(["file: CSV has no header row"])
    if not raw_rows:
        raise ValidationError(["file: CSV has no data rows"])
    headers, missing = _header_map(fieldnames)
    if missing:
        raise ValidationError([f"header: missing required column(s): {', '.join(missing)}"])
    errors: List[str] = []
    parsed: List[Dict[str, Any]] = []
    seen: Dict[str, int] = {}
    for line_no, raw in enumerate(raw_rows, start=2):
        def cell(canonical: str) -> str:
            header = headers.get(canonical)
            if not header:
                return ""
            return (raw.get(header) or "").strip()

        row_errors: List[str] = []
        revision_id = cell("revision_id")
        if not revision_id:
            row_errors.append("revision_id is required")
        elif revision_id in seen:
            row_errors.append(
                f"revision_id: duplicate revision_id {revision_id!r} (first on row {seen[revision_id]})"
            )
        else:
            seen[revision_id] = line_no
        bid_package = cell("bid_package")
        if not bid_package:
            row_errors.append("bid_package is required")
        flags: Dict[str, bool] = {}
        for field in ("trade_match", "scope_match", "addendum_checked"):
            try:
                flags[field] = parse_flag(cell(field), field, line_no)
            except ValidationError as exc:
                row_errors.extend(exc.errors)
        expected_status = cell("expected_status")
        if row_errors:
            errors.extend(f"row {line_no} ({revision_id or 'no id'}): {message}" for message in row_errors)
            continue
        parsed.append(
            {
                "line": line_no,
                "revision_id": revision_id,
                "bid_package": bid_package,
                "trade_match": flags["trade_match"],
                "scope_match": flags["scope_match"],
                "addendum_checked": flags["addendum_checked"],
                "expected_status": expected_status,
            }
        )
    if errors:
        raise ValidationError(errors)
    package_counts: Dict[str, int] = {}
    for row in parsed:
        package_counts[row["bid_package"]] = package_counts.get(row["bid_package"], 0) + 1
    rows: List[Dict[str, Any]] = []
    for row in parsed:
        row_flags: List[str] = []
        if not row["trade_match"]:
            row_flags.append("trade_mismatch")
            status = "Scope Review"
        elif not row["scope_match"]:
            row_flags.append("scope_mismatch")
            status = "Scope Review"
        elif not row["addendum_checked"]:
            row_flags.append("addendum_unchecked")
            status = "Addendum Check"
        else:
            status = "Ready"
        if package_counts[row["bid_package"]] > 1:
            row_flags.append("shared_package")
        expected_status = row["expected_status"]
        if expected_status and expected_status != status:
            row_flags.append("expected_mismatch")
        rows.append(
            {
                "revision_id": row["revision_id"],
                "bid_package": row["bid_package"],
                "trade_match": 1 if row["trade_match"] else 0,
                "scope_match": 1 if row["scope_match"] else 0,
                "addendum_checked": 1 if row["addendum_checked"] else 0,
                "status": status,
                "expected_status": expected_status,
                "flags": row_flags,
            }
        )
    rows.sort(
        key=lambda item: (
            STATUS_ORDER.index(item["status"]),
            item["bid_package"],
            item["revision_id"],
        )
    )
    status_counts = {status: 0 for status in STATUS_ORDER}
    for row in rows:
        status_counts[row["status"]] += 1
    packages = [
        {
            "bid_package": package,
            "revisions": count,
            "revision_ids": [row["revision_id"] for row in rows if row["bid_package"] == package],
            "shared": count > 1,
        }
        for package, count in sorted(package_counts.items())
    ]
    summary = {
        "revisions": len(rows),
        "packages": len(package_counts),
        "shared_packages": sum(1 for package in package_counts.values() if package > 1),
        "expected_mismatches": sum(
            1 for row in rows if "expected_mismatch" in row["flags"]
        ),
        "statuses": status_counts,
    }
    return {
        "generated_by": f"{TOOL_NAME} {__version__}",
        "product": PRODUCT_NAME,
        "pack": PACK_NAME,
        "summary": summary,
        "packages": packages,
        "rows": rows,
        "attribution": attribution(),
    }


def worksheet_csv(report: Dict[str, Any]) -> str:
    lines = [",".join(WORKSHEET_COLUMNS)]
    for row in report["rows"]:
        flags = row["flags"]
        cells = [
            str(row["revision_id"]),
            str(row["bid_package"]),
            str(row["trade_match"]),
            str(row["scope_match"]),
            str(row["addendum_checked"]),
            str(row["status"]),
            str(row["expected_status"]),
            ",".join(flags),
        ]
        escaped = [
            '"' + cell.replace('"', '""') + '"' if ("," in cell or '"' in cell) else cell
            for cell in cells
        ]
        lines.append(",".join(escaped))
    return "\n".join(lines) + "\n"


def worksheet_markdown(report: Dict[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        "# Construction Bid Revision Review Worksheet",
        "",
        f"- Revisions reviewed: {summary['revisions']}",
        f"- Bid packages: {summary['packages']}",
        f"- Shared packages: {summary['shared_packages']}",
        "- Statuses: "
        + ", ".join(f"{status} {summary['statuses'][status]}" for status in STATUS_ORDER),
        f"- Expected status mismatches: {summary['expected_mismatches']}",
        "",
        "| Revision | Bid package | Trade | Scope | Addendum | Status | Flags |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["rows"]:
        lines.append(
            "| "
            + " | ".join(
                [
                    str(row["revision_id"]),
                    str(row["bid_package"]).replace("|", "\\|"),
                    str(row["trade_match"]),
                    str(row["scope_match"]),
                    str(row["addendum_checked"]),
                    str(row["status"]),
                    ", ".join(row["flags"]),
                ]
            )
            + " |"
        )
    lines.append("")
    return "\n".join(lines)


def worksheet_json_text(report: Dict[str, Any]) -> str:
    return json.dumps(report, indent=2, ensure_ascii=False) + "\n"


def worksheet_needs_follow_up(report: Dict[str, Any]) -> bool:
    return any(
        row["status"] != "Ready" or "expected_mismatch" in row["flags"]
        for row in report["rows"]
    )
