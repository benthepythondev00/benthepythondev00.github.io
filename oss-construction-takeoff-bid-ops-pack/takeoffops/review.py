"""Consecutive bid amount change review for takeoffops."""

from __future__ import annotations

import csv
import json
import math
import re
from dataclasses import dataclass
from datetime import date, datetime, time, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import __version__
from .core import ValidationError

TOOL_NAME = "takeoffops"
PRODUCT_NAME = "Construction bid revision review for n8n (manual kit)"
PACK_NAME = "Construction Takeoff & Bid Tracking Ops Pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/noheb"
STARTER_REPO = "https://github.com/benthepythondev00/oss-construction-takeoff-bid-ops-pack"
PRICE_USD = "139.00"
PAID_PACK_URL = (
    f"{PRODUCT_URL}?utm_source=cli_report&utm_medium=oss_starter"
    "&utm_campaign=oss-construction-takeoff-bid-ops-pack"
)
REQUIRED_COLUMNS = ("id", "metric_value", "captured_at")
OPTIONAL_COLUMNS = ("entity_name", "unit", "currency")
FLAG_COLUMNS = (
    "id",
    "entity_name",
    "metric_value",
    "unit",
    "captured_at",
    "previous",
    "change_percent",
)
ALIASES = {
    "id": ("id", "series_id", "record_id", "bid_id", "entity_id", "package_id"),
    "entity_name": (
        "entity_name",
        "name",
        "label",
        "title",
        "entity",
        "project_name",
        "package_name",
    ),
    "metric_value": (
        "metric_value",
        "value",
        "metric",
        "bid_amount",
        "amount",
        "quote",
        "price",
    ),
    "unit": ("unit", "metric_unit", "measure"),
    "currency": ("currency", "curr", "currency_code"),
    "captured_at": (
        "captured_at",
        "timestamp",
        "captured",
        "date",
        "time",
        "snapshot_date",
        "recorded_at",
        "revision_date",
    ),
}


@dataclass(frozen=True)
class Observation:
    line: int
    id: str
    entity_name: str
    metric_value: float
    unit: str
    captured_dt: datetime
    captured_at: str


def normalize_header(name: str) -> str:
    return re.sub(r"[\s\-/]+", "_", (name or "").strip().lower())


def _header_map(fieldnames: Sequence[str]) -> Tuple[Dict[str, str], Dict[str, str]]:
    actual: Dict[str, str] = {}
    normalized: Dict[str, str] = {}
    for raw in fieldnames:
        key = normalize_header(raw)
        if key and key not in normalized:
            normalized[key] = raw
    for canonical, aliases in ALIASES.items():
        for alias in aliases:
            if alias in normalized:
                actual[canonical] = normalized[alias]
                break
    return actual, normalized


def parse_timestamp(value: str, label: str = "captured_at") -> Tuple[datetime, str]:
    text = (value or "").strip()
    if not text:
        raise ValidationError([f"{label}: captured_at is required"])
    if len(text) == 10:
        try:
            parsed = date.fromisoformat(text)
        except ValueError as exc:
            raise ValidationError([f"{label}: expected YYYY-MM-DD or ISO 8601 timestamp, got {text!r}"]) from exc
        moment = datetime.combine(parsed, time.min, tzinfo=timezone.utc)
        return moment, moment.isoformat().replace("+00:00", "Z")
    candidate = text[:-1] + "+00:00" if text.endswith("Z") else text
    try:
        moment = datetime.fromisoformat(candidate)
    except ValueError as exc:
        raise ValidationError([f"{label}: expected YYYY-MM-DD or ISO 8601 timestamp, got {text!r}"]) from exc
    if moment.tzinfo is None:
        raise ValidationError([f"{label}: timestamp must include a time zone, got {text!r}"])
    moment = moment.astimezone(timezone.utc)
    return moment, moment.isoformat().replace("+00:00", "Z")


def parse_positive_amount(value: str, label: str) -> float:
    text = (value or "").strip().replace(",", "").replace("$", "")
    if not text:
        raise ValidationError([f"{label}: metric_value is required"])
    try:
        number = float(text)
    except ValueError as exc:
        raise ValidationError([f"{label}: expected a number, got {value!r}"]) from exc
    if not math.isfinite(number) or number <= 0:
        raise ValidationError([f"{label}: metric_value must be a finite number greater than 0, got {value!r}"])
    return number


def json_number(value: float) -> Any:
    if float(value).is_integer():
        return int(value)
    return value


def plain_number(value: float) -> str:
    number = float(value)
    if number.is_integer():
        return str(int(number))
    return f"{number:.10f}".rstrip("0").rstrip(".")


def pct_change(previous: float, current: float) -> float:
    raw = (
        (Decimal(str(current)) - Decimal(str(previous)))
        / Decimal(str(previous))
        * Decimal(100)
    )
    quantized = raw.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return float(quantized)


def attribution() -> Dict[str, Any]:
    return {
        "product": PRODUCT_NAME,
        "pack": PACK_NAME,
        "price_usd": PRICE_USD,
        "starter_repo": STARTER_REPO,
        "paid_pack_url": PAID_PACK_URL,
    }


def _validate_threshold(threshold: float) -> None:
    if not math.isfinite(threshold) or threshold < 0:
        raise ValidationError(["--threshold: expected a finite number >= 0"])


def _parse_flag(value: str, label: str) -> bool:
    text = (value or "").strip().lower()
    if text in ("1", "true", "yes", "y"):
        return True
    if text in ("0", "false", "no", "n", ""):
        return False
    raise ValidationError([f"{label}: expected 0/1 or true/false, got {value!r}"])


def read_observations(path: Path) -> Tuple[List[Observation], int]:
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
    headers, normalized = _header_map(fieldnames)
    missing = [column for column in REQUIRED_COLUMNS if column not in headers]
    if missing:
        raise ValidationError([f"header: missing required column(s): {', '.join(missing)}"])
    if "unit" not in headers and "currency" not in headers:
        raise ValidationError(["header: missing required column(s): unit or currency"])
    errors: List[str] = []
    observations: List[Observation] = []
    duplicates = 0
    seen: Dict[Tuple[str, str, str], Observation] = {}
    series_entity: Dict[Tuple[str, str], str] = {}
    for index, raw in enumerate(raw_rows, start=2):
        row = {normalize_header(key): (value or "").strip() for key, value in raw.items() if key is not None}

        def cell(canonical: str) -> str:
            header = headers.get(canonical)
            if not header:
                return ""
            return (raw.get(header) or "").strip()

        row_errors: List[str] = []
        obs_id = cell("id")
        if not obs_id:
            row_errors.append("id is required")
        entity_name = cell("entity_name") or obs_id
        metric_raw = cell("metric_value")
        metric_value: Optional[float] = None
        try:
            metric_value = parse_positive_amount(metric_raw, "metric_value")
        except ValidationError as exc:
            row_errors.extend(exc.errors)
        captured_raw = cell("captured_at")
        captured_dt: Optional[datetime] = None
        captured_at = ""
        try:
            captured_dt, captured_at = parse_timestamp(captured_raw)
        except ValidationError as exc:
            row_errors.extend(exc.errors)
        unit = cell("unit")
        currency = cell("currency")
        if not unit:
            unit = currency.upper()
        if not unit:
            row_errors.append("unit or currency is required")
        if row_errors:
            errors.extend(f"row {index} ({obs_id or 'no id'}): {message}" for message in row_errors)
            continue
        assert metric_value is not None and captured_dt is not None
        key = (obs_id, unit, captured_at)
        existing = seen.get(key)
        if existing is not None:
            if existing.metric_value == metric_value and existing.entity_name == entity_name:
                duplicates += 1
                continue
            errors.append(
                f"row {index} ({obs_id}): conflicting values at {captured_at} for unit {unit} "
                f"(first on row {existing.line})"
            )
            continue
        series_key = (obs_id, unit)
        previous_entity = series_entity.get(series_key)
        if previous_entity is not None and previous_entity != entity_name:
            errors.append(
                f"row {index} ({obs_id}): entity_name changed from {previous_entity!r} to {entity_name!r}"
            )
            continue
        series_entity[series_key] = entity_name
        observation = Observation(
            line=index,
            id=obs_id,
            entity_name=entity_name,
            metric_value=metric_value,
            unit=unit,
            captured_dt=captured_dt,
            captured_at=captured_at,
        )
        seen[key] = observation
        observations.append(observation)
    if errors:
        raise ValidationError(errors)
    if not observations:
        raise ValidationError(["file: CSV has no usable observations"])
    return observations, duplicates


def _build_review(
    observations: List[Observation], duplicates: int, threshold: float
) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[Dict[str, Any]]]:
    grouped: Dict[Tuple[str, str], List[Observation]] = {}
    for observation in observations:
        grouped.setdefault((observation.id, observation.unit), []).append(observation)
    threshold_dec = Decimal(str(threshold))
    all_changes: List[Dict[str, Any]] = []
    series_rows: List[Dict[str, Any]] = []
    comparisons = 0
    for (obs_id, unit) in sorted(grouped):
        readings = sorted(grouped[(obs_id, unit)], key=lambda item: (item.captured_dt, item.line))
        entity_name = readings[0].entity_name
        for previous, current in zip(readings, readings[1:]):
            comparisons += 1
            raw_change = (
                (Decimal(str(current.metric_value)) - Decimal(str(previous.metric_value)))
                / Decimal(str(previous.metric_value))
                * Decimal(100)
            )
            change = float(raw_change.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
            change_value = Decimal(str(change))
            material = abs(change_value) >= threshold_dec
            if change_value > 0:
                direction = "increase"
            elif change_value < 0:
                direction = "decrease"
            else:
                direction = "flat"
            all_changes.append(
                {
                    "id": obs_id,
                    "entity_name": entity_name,
                    "metric_value": json_number(current.metric_value),
                    "unit": unit,
                    "captured_at": current.captured_at,
                    "previous": json_number(previous.metric_value),
                    "previous_captured_at": previous.captured_at,
                    "change_percent": json_number(change),
                    "direction": direction,
                    "material": bool(material),
                    "summary": (
                        f"{obs_id} {change:+.2f}% "
                        f"({previous.captured_at} -> {current.captured_at})"
                    ),
                }
            )
        first, last = readings[0], readings[-1]
        overall = (
            float(
                (
                    (Decimal(str(last.metric_value)) - Decimal(str(first.metric_value)))
                    / Decimal(str(first.metric_value))
                    * Decimal(100)
                ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            )
            if len(readings) > 1
            else None
        )
        series_rows.append(
            {
                "id": obs_id,
                "entity_name": entity_name,
                "unit": unit,
                "readings": len(readings),
                "comparisons": max(0, len(readings) - 1),
                "flag_count": sum(
                    1
                    for item in all_changes
                    if item["id"] == obs_id
                    and item["unit"] == unit
                    and item["material"]
                ),
                "first_captured_at": first.captured_at,
                "last_captured_at": last.captured_at,
                "first_metric_value": json_number(first.metric_value),
                "last_metric_value": json_number(last.metric_value),
                "change_percent": None if overall is None else json_number(overall),
            }
        )
    all_changes.sort(key=lambda item: (item["id"], item["unit"], item["captured_at"]))
    changes = [item for item in all_changes if item["material"]]
    increases = sum(1 for item in changes if item["change_percent"] > 0)
    decreases = sum(1 for item in changes if item["change_percent"] < 0)

    def top_change(positive: bool) -> Optional[Dict[str, Any]]:
        pool = [
            item
            for item in changes
            if (item["change_percent"] > 0) == positive and item["change_percent"] != 0
        ]
        if not pool:
            return None
        chosen = max(pool, key=lambda item: item["change_percent"]) if positive else min(
            pool, key=lambda item: item["change_percent"]
        )
        return {
            "id": chosen["id"],
            "entity_name": chosen["entity_name"],
            "unit": chosen["unit"],
            "captured_at": chosen["captured_at"],
            "change_percent": chosen["change_percent"],
        }

    summary = {
        "observations": len(observations),
        "series": len(series_rows),
        "comparisons": comparisons,
        "material_changes": len(changes),
        "within_threshold": comparisons - len(changes),
        "duplicates_skipped": duplicates,
        "increases": increases,
        "decreases": decreases,
        "top_increase": top_change(True),
        "top_decrease": top_change(False),
    }
    report = {
        "generated_by": f"{TOOL_NAME} {__version__}",
        "product": PRODUCT_NAME,
        "threshold_percent": json_number(float(threshold)),
        "summary": summary,
        "series": series_rows,
        "changes": changes,
        "attribution": attribution(),
    }
    observations_payload = [
        {
            "row": observation.line,
            "id": observation.id,
            "entity_name": observation.entity_name,
            "metric_value": json_number(observation.metric_value),
            "unit": observation.unit,
            "captured_at": observation.captured_at,
        }
        for observation in sorted(observations, key=lambda item: (item.id, item.unit, item.captured_dt))
    ]
    return report, all_changes, observations_payload


def review_file(path: Path, threshold: float = 10.0) -> Dict[str, Any]:
    _validate_threshold(threshold)
    observations, duplicates = read_observations(path)
    report, _, _ = _build_review(observations, duplicates, threshold)
    return report


def review_details(
    path: Path, threshold: float = 10.0
) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[Dict[str, Any]]]:
    _validate_threshold(threshold)
    observations, duplicates = read_observations(path)
    return _build_review(observations, duplicates, threshold)


def review_flags_csv(report: Dict[str, Any]) -> str:
    lines = [",".join(FLAG_COLUMNS)]
    for change in report["changes"]:
        cells = [
            str(change["id"]),
            str(change["entity_name"]),
            plain_number(change["metric_value"]),
            str(change["unit"]),
            str(change["captured_at"]),
            plain_number(change["previous"]),
            plain_number(change["change_percent"]),
        ]
        escaped = ['"' + cell.replace('"', '""') + '"' if ("," in cell or '"' in cell) else cell for cell in cells]
        lines.append(",".join(escaped))
    return "\n".join(lines) + "\n"


def review_markdown(report: Dict[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        "# Construction Bid Change Review",
        "",
        f"- Threshold: {plain_number(report['threshold_percent'])}%",
        f"- Observations: {summary['observations']}",
        f"- Series: {summary['series']}",
        f"- Comparisons: {summary['comparisons']}",
        f"- Material changes: {summary['material_changes']}",
        f"- Within threshold: {summary['within_threshold']}",
        f"- Duplicate observations skipped: {summary['duplicates_skipped']}",
        f"- Increases: {summary['increases']}, decreases: {summary['decreases']}",
    ]
    top_increase = summary["top_increase"]
    top_decrease = summary["top_decrease"]
    lines.append(
        f"- Top increase: {top_increase['id']} {float(top_increase['change_percent']):+.2f}%"
        if top_increase
        else "- Top increase: none"
    )
    lines.append(
        f"- Top decrease: {top_decrease['id']} {float(top_decrease['change_percent']):+.2f}%"
        if top_decrease
        else "- Top decrease: none"
    )
    lines.extend(
        [
            "",
            "| ID | Entity | Unit | Captured at | Previous | Metric value | Change % |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for change in report["changes"]:
        lines.append(
            "| "
            + " | ".join(
                [
                    str(change["id"]),
                    str(change["entity_name"]).replace("|", "\\|"),
                    str(change["unit"]),
                    str(change["captured_at"]),
                    plain_number(change["previous"]),
                    plain_number(change["metric_value"]),
                    f"{float(change['change_percent']):+.2f}%",
                ]
            )
            + " |"
        )
    lines.append("")
    return "\n".join(lines)


def review_json_text(report: Dict[str, Any]) -> str:
    return json.dumps(report, indent=2, ensure_ascii=False) + "\n"
