#!/usr/bin/env python3
"""Multi-portal rental comps review, rent-per-square-foot and yield CLI.

Reads a CSV of rental observations, validates every row, compares consecutive
readings per id and currency, flags material changes (default 10 percent),
deduplicates syndicated listings, computes rent per square foot comp ranges
and underwrites short-term rental yield from nightly rate and occupancy.

Zero dependencies, Python 3.9+.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import parse_qs, unquote, urlparse

VERSION = "1.0.0"
PRODUCT_NAME = "Multi-Portal Rental Comps & Yield Kit"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/yphvuz"
PRODUCT_PRICE_USD = 99

REQUIRED_COLUMNS = ("id", "entity_name", "metric_value", "currency", "captured_at")
COMPUTED_COLUMNS = ("previous_metric_value", "change_percent", "material_change", "flags")
CONSTANT_FIELDS = ("bedrooms", "area_sqft", "lease_months")
DEFAULT_MIN_PERCENT = 10.0
DEFAULT_DAYS_PER_MONTH = 30.0
DEFAULT_MAX_RENT_TO_REVENUE = 30.0
CENT = Decimal("0.01")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ADDRESS_RE = re.compile(r"[^a-z0-9]+")


class InputError(Exception):
    """Raised when the CSV cannot be processed without guessing."""


def _text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def _round2(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def _float_or_none(value: Optional[Decimal]) -> Optional[float]:
    return None if value is None else float(_round2(value))


def parse_number(
    value: Any,
    field: str,
    line_no: int,
    *,
    allow_zero: bool = False,
    maximum: Optional[Decimal] = None,
) -> Decimal:
    text = _text(value)
    if text == "":
        raise InputError(f"Line {line_no}: {field} is required")
    cleaned = text.replace("$", "").replace(",", "").strip()
    try:
        number = Decimal(cleaned)
    except InvalidOperation:
        raise InputError(f"Line {line_no}: {field} must be a number, got {text!r}") from None
    if not number.is_finite():
        raise InputError(f"Line {line_no}: {field} must be a finite number, got {text!r}")
    if allow_zero:
        if number < 0:
            raise InputError(f"Line {line_no}: {field} must be 0 or greater, got {text!r}")
    elif number <= 0:
        raise InputError(f"Line {line_no}: {field} must be greater than 0, got {text!r}")
    if maximum is not None and number > maximum:
        raise InputError(f"Line {line_no}: {field} must be at most {maximum}, got {text!r}")
    return number


def parse_optional_number(
    value: Any,
    field: str,
    line_no: int,
    *,
    allow_zero: bool = False,
) -> Optional[Decimal]:
    if _text(value) == "":
        return None
    return parse_number(value, field, line_no, allow_zero=allow_zero)


def parse_timestamp(value: Any, field: str, line_no: int) -> Tuple[datetime, str]:
    text = _text(value)
    if text == "":
        raise InputError(f"Line {line_no}: {field} is required")
    if DATE_RE.match(text):
        try:
            parsed = datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        except ValueError:
            raise InputError(f"Line {line_no}: {field} must be a valid date, got {text!r}") from None
        return parsed, parsed.strftime("%Y-%m-%dT%H:%M:%SZ")
    parse_text = text[:-1] + "+00:00" if text.endswith(("Z", "z")) else text
    try:
        parsed_dt = datetime.fromisoformat(parse_text)
    except ValueError:
        raise InputError(
            f"Line {line_no}: {field} must be an ISO 8601 date or timestamp with a timezone, got {text!r}"
        ) from None
    if parsed_dt.tzinfo is None or parsed_dt.utcoffset() is None:
        raise InputError(
            f"Line {line_no}: {field} must include a timezone (Z or +/-HH:MM), got {text!r}"
        )
    utc = parsed_dt.astimezone(timezone.utc)
    canonical = utc.isoformat().replace("+00:00", "Z")
    return utc, canonical


def _require_text(raw: Dict[str, Any], field: str, line_no: int) -> str:
    text = _text(raw.get(field))
    if not text:
        raise InputError(f"Line {line_no}: {field} is required")
    return text


def _normalize_attribute(name: str, value: Any, line_no: int) -> str:
    if _text(value) == "":
        return ""
    if name == "bedrooms":
        number = parse_number(value, name, line_no, allow_zero=True)
    elif name == "area_sqft":
        number = parse_number(value, name, line_no)
    elif name == "lease_months":
        number = parse_number(value, name, line_no)
    else:
        return _text(value)
    normalized = format(number.normalize(), "f")
    return "0" if normalized in ("-0", "") else normalized


def load_rows(csv_path: Path) -> Tuple[List[str], List[Dict[str, Any]]]:
    try:
        handle = csv_path.open(newline="", encoding="utf-8-sig")
    except OSError as exc:
        raise InputError(f"Cannot open {csv_path}: {exc}") from None
    with handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise InputError(f"{csv_path} is empty or has no header row")
        fieldnames = [name.strip() for name in reader.fieldnames if name is not None]
        missing = [name for name in REQUIRED_COLUMNS if name not in fieldnames]
        if missing:
            raise InputError("Missing required column(s): " + ", ".join(missing))
        reserved = [name for name in fieldnames if name in COMPUTED_COLUMNS]
        if reserved:
            raise InputError("Reserved computed column(s) in input: " + ", ".join(reserved))
        records: List[Dict[str, Any]] = []
        for line_no, raw in enumerate(reader, start=2):
            if None in raw:
                raise InputError(f"Line {line_no}: more values than header columns")
            if not any(_text(value) for value in raw.values()):
                continue
            record_id = _require_text(raw, "id", line_no)
            entity_name = _require_text(raw, "entity_name", line_no)
            currency = _require_text(raw, "currency", line_no).upper()
            metric_value = parse_number(raw.get("metric_value"), "metric_value", line_no)
            captured_dt, captured_utc = parse_timestamp(raw.get("captured_at"), "captured_at", line_no)
            extras: Dict[str, str] = {}
            attributes: Dict[str, str] = {}
            for name in fieldnames:
                if name in REQUIRED_COLUMNS:
                    continue
                extras[name] = _text(raw.get(name))
                if name in CONSTANT_FIELDS:
                    attributes[name] = _normalize_attribute(name, raw.get(name), line_no)
            records.append(
                {
                    "line": line_no,
                    "id": record_id,
                    "entity_name": entity_name,
                    "metric_value": metric_value,
                    "currency": currency,
                    "captured_at": _text(raw.get("captured_at")),
                    "captured_dt": captured_dt,
                    "captured_utc": captured_utc,
                    "extras": extras,
                    "attributes": attributes,
                }
            )
    if not records:
        raise InputError(f"{csv_path} has no observation rows")
    return fieldnames, records


def review_records(
    fieldnames: Sequence[str],
    records: Sequence[Dict[str, Any]],
    min_percent: float,
) -> Dict[str, Any]:
    threshold = Decimal(str(min_percent))
    groups: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for record in records:
        groups.setdefault((record["id"], record["currency"]), []).append(record)

    computed_by_line: Dict[int, Dict[str, Any]] = {}
    series_rows: List[Dict[str, Any]] = []
    duplicates_skipped = 0
    for series_id, currency in sorted(groups):
        rows = sorted(groups[(series_id, currency)], key=lambda r: (r["captured_dt"], r["line"]))
        first_name = rows[0]["entity_name"]
        for row in rows:
            if row["entity_name"] != first_name:
                raise InputError(
                    f"Line {row['line']}: entity_name {row['entity_name']!r} does not match "
                    f"{first_name!r} for series {series_id!r} ({currency})"
                )
            for attr in CONSTANT_FIELDS:
                expected = rows[0]["attributes"].get(attr, "")
                actual = row["attributes"].get(attr, "")
                if expected and actual and expected != actual:
                    raise InputError(
                        f"Line {row['line']}: {attr} {actual!r} does not match {expected!r} "
                        f"for series {series_id!r} ({currency}); hold bedrooms, area and lease length constant"
                    )
        points: List[Dict[str, Any]] = []
        for row in rows:
            if points and row["captured_dt"] == points[-1]["record"]["captured_dt"]:
                if row["metric_value"] != points[-1]["record"]["metric_value"]:
                    raise InputError(
                        f"Line {row['line']}: conflicting observations for {series_id!r} ({currency}) "
                        f"at {row['captured_at']!r} "
                        f"({points[-1]['record']['metric_value']} vs {row['metric_value']})"
                    )
                points[-1]["duplicate"] = True
                duplicates_skipped += 1
                continue
            points.append({"record": row, "duplicate": False})

        previous: Optional[Decimal] = None
        changes = 0
        material = 0
        for point in points:
            record = point["record"]
            flags: List[str] = []
            if previous is None:
                change_raw: Optional[Decimal] = None
                change_pct: Optional[Decimal] = None
                material_yes = False
                flags.append("baseline")
            else:
                change_raw = (record["metric_value"] - previous) / previous * Decimal("100")
                change_pct = _round2(change_raw)
                changes += 1
                if abs(change_raw) >= threshold:
                    material_yes = True
                    material += 1
                    flags.append("material_change")
                else:
                    material_yes = False
                    flags.append("within_threshold")
            if point["duplicate"]:
                flags.append("duplicate_observation")
            computed_by_line[record["line"]] = {
                "previous": previous,
                "change": change_pct,
                "change_raw": change_raw,
                "material": material_yes,
                "flags": flags,
            }
            previous = record["metric_value"]
        series_rows.append(
            {
                "id": series_id,
                "entity_name": first_name,
                "currency": currency,
                "observations": len(points),
                "changes": changes,
                "material_changes": material,
                "first_captured_at": points[0]["record"]["captured_utc"],
                "last_captured_at": points[-1]["record"]["captured_utc"],
                "latest_metric_value": float(_round2(points[-1]["record"]["metric_value"])),
            }
        )

    observations: List[Dict[str, Any]] = []
    for record in records:
        if record["line"] not in computed_by_line:
            continue
        computed = computed_by_line[record["line"]]
        row: Dict[str, Any] = {
            "id": record["id"],
            "entity_name": record["entity_name"],
            "metric_value": float(_round2(record["metric_value"])),
            "currency": record["currency"],
            "captured_at": record["captured_at"],
            "previous_metric_value": _float_or_none(computed["previous"]),
            "change_percent": _float_or_none(computed["change"]),
            "material_change": "yes" if computed["material"] else "no",
            "flags": list(computed["flags"]),
        }
        for name in fieldnames:
            if name not in REQUIRED_COLUMNS:
                row[name] = record["extras"].get(name, "")
        observations.append(row)

    changes_list = [row for row in observations if row["material_change"] == "yes"]
    changes_list.sort(
        key=lambda row: (
            -abs(row["change_percent"] if row["change_percent"] is not None else 0.0),
            row["id"],
            row["currency"],
            row["captured_at"],
        )
    )
    non_baseline = [row for row in observations if row["change_percent"] is not None]
    largest_increase = None
    largest_decrease = None
    if non_baseline:
        inc = min(
            non_baseline,
            key=lambda row: (-row["change_percent"], row["id"], row["currency"], row["captured_at"]),
        )
        dec = min(
            non_baseline,
            key=lambda row: (row["change_percent"], row["id"], row["currency"], row["captured_at"]),
        )
        largest_increase = {
            "id": inc["id"],
            "entity_name": inc["entity_name"],
            "currency": inc["currency"],
            "captured_at": inc["captured_at"],
            "change_percent": inc["change_percent"],
        }
        largest_decrease = {
            "id": dec["id"],
            "entity_name": dec["entity_name"],
            "currency": dec["currency"],
            "captured_at": dec["captured_at"],
            "change_percent": dec["change_percent"],
        }
    flag_counts: Dict[str, int] = {}
    for row in observations:
        for flag in row["flags"]:
            flag_counts[flag] = flag_counts.get(flag, 0) + 1
    currencies = sorted({row["currency"] for row in observations})
    start = min(records, key=lambda r: (r["captured_dt"], r["line"]))["captured_utc"]
    end = max(records, key=lambda r: (r["captured_dt"], r["line"]))["captured_utc"]
    summary = {
        "observations": len(observations),
        "series": len(series_rows),
        "changes": len(non_baseline),
        "material_changes": len(changes_list),
        "within_threshold": flag_counts.get("within_threshold", 0),
        "baselines": flag_counts.get("baseline", 0),
        "duplicate_observations": duplicates_skipped,
        "min_percent": float(min_percent),
        "currencies": currencies,
        "date_range": {"start": start, "end": end},
        "largest_increase": largest_increase,
        "largest_decrease": largest_decrease,
        "flag_counts": flag_counts,
    }
    return {
        "summary": summary,
        "series": series_rows,
        "observations": observations,
        "changes": changes_list,
    }


def _normalize_address(value: str) -> str:
    return ADDRESS_RE.sub(" ", value.lower()).strip()


def latest_records(records: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    latest: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for record in records:
        key = (record["id"], record["currency"])
        current = latest.get(key)
        if current is None or (record["captured_dt"], record["line"]) >= (
            current["captured_dt"],
            current["line"],
        ):
            latest[key] = record
    return sorted(latest.values(), key=lambda r: r["line"])


def analyze_comps(
    records: Sequence[Dict[str, Any]],
    *,
    subject_sqft: Optional[float] = None,
    bedrooms: Optional[float] = None,
    lease_months: Optional[float] = None,
) -> Dict[str, Any]:
    latest = latest_records(records)
    currencies = sorted({row["currency"] for row in latest})
    if len(currencies) > 1:
        raise InputError(
            "Comps must share one currency; found " + ", ".join(currencies)
        )
    currency = currencies[0] if currencies else ""
    matches: List[Dict[str, Any]] = []
    duplicates: List[Dict[str, Any]] = []
    seen: Dict[Tuple[str, str, str, str], Dict[str, Any]] = {}
    for record in latest:
        area = parse_optional_number(record["extras"].get("area_sqft"), "area_sqft", record["line"])
        if area is None:
            raise InputError(
                f"Line {record['line']}: area_sqft is required for comps rent per square foot"
            )
        asking = parse_optional_number(
            record["extras"].get("asking_price"), "asking_price", record["line"]
        )
        address = _text(record["extras"].get("address"))
        portal = _text(record["extras"].get("portal"))
        bedroom_value = _normalize_attribute(
            "bedrooms", record["extras"].get("bedrooms", ""), record["line"]
        )
        area_value = _normalize_attribute("area_sqft", area, record["line"])
        lease_value = _normalize_attribute(
            "lease_months", record["extras"].get("lease_months", ""), record["line"]
        )
        if bedrooms is not None and bedroom_value != _normalize_attribute(
            "bedrooms", str(bedrooms), record["line"]
        ):
            continue
        if lease_months is not None and lease_value != _normalize_attribute(
            "lease_months", str(lease_months), record["line"]
        ):
            continue
        dedupe_key: Optional[Tuple[str, str, str, str]] = None
        if address:
            dedupe_key = (
                _normalize_address(address),
                bedroom_value,
                area_value,
                lease_value,
            )
            existing = seen.get(dedupe_key)
            if existing is not None:
                duplicates.append(
                    {
                        "id": record["id"],
                        "entity_name": record["entity_name"],
                        "portal": portal,
                        "kept_id": existing["id"],
                        "kept_portal": _text(existing["extras"].get("portal")),
                        "address": address,
                        "bedrooms": float(bedroom_value) if bedroom_value else None,
                        "area_sqft": float(area_value),
                        "lease_months": float(lease_value) if lease_value else None,
                        "match": "address+bedrooms+area_sqft+lease_months",
                    }
                )
                continue
            seen[dedupe_key] = record
        rent = record["metric_value"]
        rent_per_sqft_raw = rent / area
        comp: Dict[str, Any] = {
            "id": record["id"],
            "entity_name": record["entity_name"],
            "address": address,
            "portal": portal,
            "bedrooms": float(bedroom_value) if bedroom_value else None,
            "area_sqft": float(area),
            "lease_months": float(lease_value) if lease_value else None,
            "metric_value": float(_round2(rent)),
            "currency": record["currency"],
            "captured_at": record["captured_at"],
            "rent_per_sqft": float(_round2(rent_per_sqft_raw)),
            "asking_price": _float_or_none(asking),
            "price_per_sqft": None,
            "gross_yield_pct": None,
        }
        if asking is not None:
            comp["price_per_sqft"] = float(_round2(asking / area))
            comp["gross_yield_pct"] = float(_round2(rent * Decimal("12") / asking * Decimal("100")))
        matches.append({"comp": comp, "rate": rent_per_sqft_raw, "rent": rent, "area": area})
    if not matches:
        raise InputError("No comps match the requested filters")
    rates = [item["rate"] for item in matches]
    rents = [item["rent"] for item in matches]
    average_rate = sum(rates) / Decimal(len(rates))
    min_rate = min(rates)
    max_rate = max(rates)
    average_rent = sum(rents) / Decimal(len(rents))
    spread_rate = max_rate - min_rate
    fields = [item["comp"] for item in matches]
    field_prices = [comp["price_per_sqft"] for comp in fields if comp["price_per_sqft"] is not None]
    field_yields = [comp["gross_yield_pct"] for comp in fields if comp["gross_yield_pct"] is not None]

    def target(rate: Decimal) -> Optional[float]:
        if subject_sqft is None:
            return None
        return float(_round2(rate * Decimal(str(subject_sqft))))

    summary: Dict[str, Any] = {
        "comps": len(fields),
        "duplicates_dropped": len(duplicates),
        "currency": currency,
        "bedrooms_filter": float(bedrooms) if bedrooms is not None else None,
        "lease_months_filter": float(lease_months) if lease_months is not None else None,
        "subject_sqft": float(subject_sqft) if subject_sqft is not None else None,
        "average_rent": float(_round2(average_rent)),
        "average_rent_per_sqft": float(_round2(average_rate)),
        "min_rent_per_sqft": float(_round2(min_rate)),
        "max_rent_per_sqft": float(_round2(max_rate)),
        "spread_per_sqft": float(_round2(spread_rate)),
        "spread_pct": float(_round2(spread_rate / average_rate * Decimal("100"))),
        "target_rent_at_average": target(average_rate),
        "target_rent_at_min": target(min_rate),
        "target_rent_at_max": target(max_rate),
        "average_asking_price_per_sqft": float(
            _round2(sum(Decimal(str(v)) for v in field_prices) / Decimal(len(field_prices)))
        )
        if field_prices
        else None,
        "average_gross_yield_pct": float(
            _round2(sum(Decimal(str(v)) for v in field_yields) / Decimal(len(field_yields)))
        )
        if field_yields
        else None,
    }
    return {"summary": summary, "comps": fields, "duplicates": duplicates}


def load_yield_rows(csv_path: Path) -> List[Dict[str, Any]]:
    required = (
        "id",
        "entity_name",
        "monthly_rent",
        "nightly_rate",
        "occupancy_pct",
        "currency",
        "captured_at",
    )
    try:
        handle = csv_path.open(newline="", encoding="utf-8-sig")
    except OSError as exc:
        raise InputError(f"Cannot open {csv_path}: {exc}") from None
    with handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise InputError(f"{csv_path} is empty or has no header row")
        fieldnames = [name.strip() for name in reader.fieldnames if name is not None]
        missing = [name for name in required if name not in fieldnames]
        if missing:
            raise InputError("Missing required column(s): " + ", ".join(missing))
        records: List[Dict[str, Any]] = []
        seen_ids: set = set()
        for line_no, raw in enumerate(reader, start=2):
            if None in raw:
                raise InputError(f"Line {line_no}: more values than header columns")
            if not any(_text(value) for value in raw.values()):
                continue
            record_id = _require_text(raw, "id", line_no)
            if record_id in seen_ids:
                raise InputError(f"Line {line_no}: duplicate id {record_id!r} for yield inputs")
            seen_ids.add(record_id)
            entity_name = _require_text(raw, "entity_name", line_no)
            currency = _require_text(raw, "currency", line_no).upper()
            monthly_rent = parse_number(raw.get("monthly_rent"), "monthly_rent", line_no)
            nightly_rate = parse_number(raw.get("nightly_rate"), "nightly_rate", line_no)
            occupancy = parse_number(
                raw.get("occupancy_pct"),
                "occupancy_pct",
                line_no,
                maximum=Decimal("100"),
            )
            utilities = parse_optional_number(
                raw.get("utilities_monthly"), "utilities_monthly", line_no, allow_zero=True
            )
            insurance = parse_optional_number(
                raw.get("insurance_monthly"), "insurance_monthly", line_no, allow_zero=True
            )
            captured_dt, captured_utc = parse_timestamp(raw.get("captured_at"), "captured_at", line_no)
            records.append(
                {
                    "line": line_no,
                    "id": record_id,
                    "entity_name": entity_name,
                    "monthly_rent": monthly_rent,
                    "nightly_rate": nightly_rate,
                    "occupancy_pct": occupancy,
                    "utilities_monthly": utilities if utilities is not None else Decimal("0"),
                    "insurance_monthly": insurance if insurance is not None else Decimal("0"),
                    "currency": currency,
                    "captured_at": _text(raw.get("captured_at")),
                    "captured_dt": captured_dt,
                    "captured_utc": captured_utc,
                    "notes": _text(raw.get("notes")),
                }
            )
    if not records:
        raise InputError(f"{csv_path} has no yield input rows")
    return records


def underwrite_records(
    records: Sequence[Dict[str, Any]],
    *,
    days_per_month: float = DEFAULT_DAYS_PER_MONTH,
    max_rent_to_revenue_pct: float = DEFAULT_MAX_RENT_TO_REVENUE,
) -> Dict[str, Any]:
    days = Decimal(str(days_per_month))
    max_ratio = Decimal(str(max_rent_to_revenue_pct))
    rows: List[Dict[str, Any]] = []
    for record in records:
        monthly_rent = record["monthly_rent"]
        nightly_rate = record["nightly_rate"]
        occupancy = record["occupancy_pct"]
        expenses = record["utilities_monthly"] + record["insurance_monthly"]
        revenue = nightly_rate * days * occupancy / Decimal("100")
        total_cost = monthly_rent + expenses
        profit = revenue - total_cost
        annual_profit = profit * Decimal("12")
        break_even = total_cost / (nightly_rate * days) * Decimal("100") if nightly_rate > 0 else None
        rent_to_revenue = monthly_rent / revenue * Decimal("100") if revenue > 0 else None
        flags: List[str] = []
        negative_profit = profit < 0
        below_break_even = break_even is not None and occupancy < break_even
        high_ratio = rent_to_revenue is not None and rent_to_revenue > max_ratio
        if negative_profit:
            flags.append("negative_profit")
        if below_break_even:
            flags.append("below_break_even")
        if high_ratio:
            flags.append("high_rent_to_revenue")
        if negative_profit:
            verdict = "loss"
        elif high_ratio:
            verdict = "thin"
        else:
            verdict = "healthy"
        rows.append(
            {
                "id": record["id"],
                "entity_name": record["entity_name"],
                "currency": record["currency"],
                "captured_at": record["captured_at"],
                "monthly_rent": float(_round2(monthly_rent)),
                "nightly_rate": float(_round2(nightly_rate)),
                "occupancy_pct": float(_round2(occupancy)),
                "utilities_monthly": float(_round2(record["utilities_monthly"])),
                "insurance_monthly": float(_round2(record["insurance_monthly"])),
                "gross_monthly_revenue": float(_round2(revenue)),
                "total_monthly_cost": float(_round2(total_cost)),
                "monthly_profit": float(_round2(profit)),
                "annual_profit": float(_round2(annual_profit)),
                "break_even_occupancy_pct": float(_round2(break_even)) if break_even is not None else None,
                "rent_to_revenue_pct": float(_round2(rent_to_revenue)) if rent_to_revenue is not None else None,
                "verdict": verdict,
                "flags": flags,
                "notes": record["notes"],
            }
        )
    verdict_counts = {"healthy": 0, "thin": 0, "loss": 0}
    flag_counts: Dict[str, int] = {}
    for row in rows:
        verdict_counts[row["verdict"]] += 1
        for flag in row["flags"]:
            flag_counts[flag] = flag_counts.get(flag, 0) + 1
    profits = [Decimal(str(row["monthly_profit"])) for row in rows]
    total_profit = sum(profits)
    summary = {
        "properties": len(rows),
        "currencies": sorted({row["currency"] for row in rows}),
        "days_per_month": float(days_per_month),
        "max_rent_to_revenue_pct": float(max_rent_to_revenue_pct),
        "total_monthly_profit": float(_round2(total_profit)),
        "average_monthly_profit": float(_round2(total_profit / Decimal(len(rows)))) if rows else 0.0,
        "verdict_counts": verdict_counts,
        "flag_counts": flag_counts,
        "below_break_even": flag_counts.get("below_break_even", 0),
        "high_rent_to_revenue": flag_counts.get("high_rent_to_revenue", 0),
    }
    return {"summary": summary, "properties": rows}


def _format_number(value: Optional[float]) -> str:
    if value is None:
        return ""
    return f"{Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP):.2f}"


def _format_signed_pct(value: Optional[float]) -> str:
    if value is None:
        return ""
    number = Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)
    return f"{number:+.2f}%" if number > 0 else f"{number:.2f}%"


def render_review_markdown(summary: Dict[str, Any]) -> str:
    lines = [
        "# Multi-Portal Rental Comps Reading Review",
        "",
        f"- Observations: {summary['observations']}",
        f"- Series: {summary['series']}",
        f"- Changes reviewed: {summary['changes']}",
        f"- Material changes (abs >= {summary['min_percent']:g}%): {summary['material_changes']}",
        f"- Within threshold: {summary['within_threshold']}",
        f"- Baselines: {summary['baselines']}",
        f"- Duplicate observations skipped: {summary['duplicate_observations']}",
        f"- Currencies: {', '.join(summary['currencies'])}",
        f"- Date range: {summary['date_range']['start']} to {summary['date_range']['end']}",
    ]
    inc = summary.get("largest_increase")
    dec = summary.get("largest_decrease")
    if inc:
        lines.append(
            f"- Largest increase: {inc['id']} {inc['currency']} "
            f"{_format_signed_pct(inc['change_percent'])} ({inc['captured_at']})"
        )
    else:
        lines.append("- Largest increase: none")
    if dec:
        lines.append(
            f"- Largest decrease: {dec['id']} {dec['currency']} "
            f"{_format_signed_pct(dec['change_percent'])} ({dec['captured_at']})"
        )
    else:
        lines.append("- Largest decrease: none")
    return "\n".join(lines) + "\n"


def render_comps_markdown(result: Dict[str, Any]) -> str:
    summary = result["summary"]
    currency = summary["currency"] or "USD"
    lines = [
        "# Rental Comps Rent-per-Square-Foot Review",
        "",
        f"- Comps included: {summary['comps']}",
        f"- Syndicated duplicates dropped: {summary['duplicates_dropped']}",
        f"- Currency: {summary['currency']}",
        f"- Average rent: {currency} {_format_number(summary['average_rent'])}",
        f"- Average rent per sqft: {currency} {_format_number(summary['average_rent_per_sqft'])}",
        f"- Min / max rent per sqft: {_format_number(summary['min_rent_per_sqft'])} / "
        f"{_format_number(summary['max_rent_per_sqft'])}",
        f"- Spread: {_format_number(summary['spread_per_sqft'])} "
        f"({summary['spread_pct']:.2f}%)",
    ]
    if summary["subject_sqft"] is not None:
        lines.append(
            f"- Target rent at {summary['subject_sqft']:g} sqft: "
            f"average {_format_number(summary['target_rent_at_average'])}, "
            f"low {_format_number(summary['target_rent_at_min'])}, "
            f"high {_format_number(summary['target_rent_at_max'])}"
        )
    if summary.get("average_asking_price_per_sqft") is not None:
        lines.append(
            f"- Average asking price per sqft: {_format_number(summary['average_asking_price_per_sqft'])}"
        )
    if summary.get("average_gross_yield_pct") is not None:
        lines.append(
            f"- Average gross yield: {summary['average_gross_yield_pct']:.2f}%"
        )
    lines.extend(["", "| Comp | Portal | Beds | Sqft | Rent | Rent/sqft | Asking $/sqft | Gross yield |"])
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for comp in result["comps"]:
        bedrooms_text = "" if comp["bedrooms"] is None else f"{comp['bedrooms']:g}"
        yield_text = (
            "" if comp["gross_yield_pct"] is None else f"{comp['gross_yield_pct']:.2f}%"
        )
        lines.append(
            f"| {comp['id']} | {comp['portal'] or 'direct'} | {bedrooms_text} | "
            f"{comp['area_sqft']:g} | {_format_number(comp['metric_value'])} | "
            f"{_format_number(comp['rent_per_sqft'])} | "
            f"{_format_number(comp['price_per_sqft'])} | {yield_text} |"
        )
    return "\n".join(lines) + "\n"


def render_yield_markdown(result: Dict[str, Any]) -> str:
    summary = result["summary"]
    lines = [
        "# Short-Term Rental Yield Review",
        "",
        f"- Properties: {summary['properties']}",
        f"- Days per month: {summary['days_per_month']:g}",
        f"- Max rent-to-revenue: {summary['max_rent_to_revenue_pct']:g}%",
        f"- Verdicts: healthy {summary['verdict_counts']['healthy']}, "
        f"thin {summary['verdict_counts']['thin']}, loss {summary['verdict_counts']['loss']}",
        f"- Total monthly profit: {_format_number(summary['total_monthly_profit'])}",
        f"- Average monthly profit: {_format_number(summary['average_monthly_profit'])}",
        f"- Below break-even occupancy: {summary['below_break_even']}",
        f"- High rent-to-revenue: {summary['high_rent_to_revenue']}",
        "",
        "| Property | Rent | Nightly | Occupancy | Revenue | Cost | Profit | Break-even | Rent/rev | Verdict |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in result["properties"]:
        lines.append(
            f"| {row['id']} | {_format_number(row['monthly_rent'])} | "
            f"{_format_number(row['nightly_rate'])} | {row['occupancy_pct']:.2f}% | "
            f"{_format_number(row['gross_monthly_revenue'])} | "
            f"{_format_number(row['total_monthly_cost'])} | "
            f"{_format_number(row['monthly_profit'])} | "
            f"{_format_number(row['break_even_occupancy_pct'])}% | "
            f"{_format_number(row['rent_to_revenue_pct'])}% | {row['verdict']} |"
        )
    return "\n".join(lines) + "\n"


def write_csv(path: Path, fieldnames: Sequence[str], observations: Sequence[Dict[str, Any]]) -> None:
    computed = [name for name in COMPUTED_COLUMNS if name not in fieldnames]
    extra = [name for name in fieldnames if name not in REQUIRED_COLUMNS]
    all_fields = list(REQUIRED_COLUMNS) + extra + computed
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=all_fields, extrasaction="ignore")
        writer.writeheader()
        for row in observations:
            out: Dict[str, Any] = {
                "id": row["id"],
                "entity_name": row["entity_name"],
                "metric_value": _format_number(row["metric_value"]),
                "currency": row["currency"],
                "captured_at": row["captured_at"],
                "previous_metric_value": _format_number(row["previous_metric_value"]),
                "change_percent": _format_number(row["change_percent"]),
                "material_change": row["material_change"],
                "flags": ",".join(row["flags"]),
            }
            for name in extra:
                out[name] = row.get(name, "")
            writer.writerow(out)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, result: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def input_schema() -> Dict[str, Any]:
    return {
        "title": "Rental Comp Reading",
        "type": "object",
        "required": list(REQUIRED_COLUMNS),
        "properties": {
            "id": {"type": "string", "description": "Stable comp or property identifier."},
            "entity_name": {"type": "string", "description": "Display name for the comp or property."},
            "metric_value": {
                "type": "number",
                "exclusiveMinimum": 0,
                "description": "Monthly rent reading in currency. Values are compared only within one id and currency.",
            },
            "currency": {
                "type": "string",
                "description": "Currency code such as USD or EUR. Uppercased on load.",
            },
            "captured_at": {
                "type": "string",
                "format": "date-time",
                "description": "ISO 8601 date or timestamp with a timezone (Z or +/-HH:MM).",
            },
            "portal": {"type": "string", "description": "Listing portal or source."},
            "address": {"type": "string", "description": "Normalized property address used to deduplicate syndicated listings."},
            "bedrooms": {"type": "number", "minimum": 0, "description": "Bedrooms held constant for comparisons."},
            "area_sqft": {"type": "number", "exclusiveMinimum": 0, "description": "Area in square feet, required for rent-per-sqft comps."},
            "lease_months": {"type": "number", "exclusiveMinimum": 0, "description": "Lease length in months held constant for comparisons."},
            "asking_price": {"type": "number", "exclusiveMinimum": 0, "description": "Optional purchase price for gross yield and price per sqft."},
        },
        "additionalProperties": True,
    }


def make_handler(
    review_result: Dict[str, Any],
    comps_result: Optional[Dict[str, Any]] = None,
    yield_result: Optional[Dict[str, Any]] = None,
    comp_records: Optional[Sequence[Dict[str, Any]]] = None,
) -> Any:
    summary = review_result["summary"]
    observations = review_result["observations"]
    changes = review_result["changes"]
    series = review_result["series"]
    by_id: Dict[str, List[Dict[str, Any]]] = {}
    for row in observations:
        by_id.setdefault(row["id"], []).append(row)
    schema = input_schema()
    yield_by_id: Dict[str, Dict[str, Any]] = {}
    if yield_result is not None:
        yield_by_id = {row["id"]: row for row in yield_result["properties"]}
    comps_by_id: Dict[str, Dict[str, Any]] = {}
    if comps_result is not None:
        comps_by_id = {row["id"]: row for row in comps_result["comps"]}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            query = parse_qs(parsed.query)
            if path == "/health":
                self._send(
                    200,
                    {
                        "status": "ok",
                        "observations": summary["observations"],
                        "series": summary["series"],
                        "min_percent": summary["min_percent"],
                        "comps_loaded": comps_result is not None,
                        "yield_loaded": yield_result is not None,
                    },
                )
            elif path == "/observations":
                self._send(200, {"count": len(observations), "observations": list(observations)})
            elif path == "/changes":
                self._send(
                    200,
                    {
                        "count": len(changes),
                        "min_percent": summary["min_percent"],
                        "changes": list(changes),
                    },
                )
            elif path == "/series":
                self._send(200, {"count": len(series), "series": list(series)})
            elif path == "/summary":
                self._send(200, summary)
            elif path == "/schema":
                self._send(200, schema)
            elif path == "/comps":
                if comps_result is None:
                    self._send(404, {"error": "comps_not_loaded"})
                else:
                    data = comps_result
                    if comp_records is not None and any(
                        key in query for key in ("bedrooms", "lease_months", "subject_sqft")
                    ):
                        try:
                            bedrooms_value = float(query["bedrooms"][0]) if "bedrooms" in query else None
                            lease_value = float(query["lease_months"][0]) if "lease_months" in query else None
                            subject_value = float(query["subject_sqft"][0]) if "subject_sqft" in query else None
                            data = analyze_comps(
                                comp_records,
                                subject_sqft=subject_value,
                                bedrooms=bedrooms_value,
                                lease_months=lease_value,
                            )
                        except (ValueError, InputError) as exc:
                            self._send(400, {"error": "invalid_query", "detail": str(exc)})
                            return
                    self._send(200, data)
            elif path == "/duplicates":
                if comps_result is None:
                    self._send(404, {"error": "comps_not_loaded"})
                else:
                    self._send(
                        200,
                        {
                            "count": len(comps_result["duplicates"]),
                            "duplicates": list(comps_result["duplicates"]),
                        },
                    )
            elif path == "/yield":
                if yield_result is None:
                    self._send(404, {"error": "yield_not_loaded"})
                else:
                    self._send(200, yield_result)
            elif path.startswith("/yield/"):
                if yield_result is None:
                    self._send(404, {"error": "yield_not_loaded"})
                    return
                property_id = unquote(path.split("/", 2)[2])
                row = yield_by_id.get(property_id)
                if row is None:
                    self._send(404, {"error": "property_not_found", "id": property_id})
                else:
                    self._send(200, row)
            elif path.startswith("/comps/"):
                if comps_result is None:
                    self._send(404, {"error": "comps_not_loaded"})
                    return
                comp_id = unquote(path.split("/", 2)[2])
                row = comps_by_id.get(comp_id)
                if row is None:
                    self._send(404, {"error": "comp_not_found", "id": comp_id})
                else:
                    self._send(200, row)
            elif path.startswith("/observations/"):
                observation_id = unquote(path.split("/", 2)[2])
                if observation_id in by_id:
                    rows = by_id[observation_id]
                    self._send(200, {"id": observation_id, "count": len(rows), "observations": rows})
                else:
                    self._send(404, {"error": "observation_not_found", "id": observation_id})
            else:
                self._send(404, {"error": "not_found", "path": parsed.path})

        def _send(self, status: int, payload: Any) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: Any) -> None:
            return

    return Handler


def build_server(
    csv_path: Path,
    host: str = "127.0.0.1",
    port: int = 8765,
    min_percent: float = DEFAULT_MIN_PERCENT,
    comps_path: Optional[Path] = None,
    yield_path: Optional[Path] = None,
    subject_sqft: Optional[float] = None,
    days_per_month: float = DEFAULT_DAYS_PER_MONTH,
    max_rent_to_revenue_pct: float = DEFAULT_MAX_RENT_TO_REVENUE,
) -> Tuple[ThreadingHTTPServer, Dict[str, Any]]:
    fieldnames, records = load_rows(csv_path)
    review_result = review_records(fieldnames, records, min_percent)
    comps_result: Optional[Dict[str, Any]] = None
    comp_records: Optional[Sequence[Dict[str, Any]]] = None
    if comps_path is not None:
        _, comp_records = load_rows(comps_path)
        comps_result = analyze_comps(comp_records, subject_sqft=subject_sqft)
    yield_result: Optional[Dict[str, Any]] = None
    if yield_path is not None:
        yield_records = load_yield_rows(yield_path)
        yield_result = underwrite_records(
            yield_records,
            days_per_month=days_per_month,
            max_rent_to_revenue_pct=max_rent_to_revenue_pct,
        )
    server = ThreadingHTTPServer(
        (host, port),
        make_handler(review_result, comps_result, yield_result, comp_records),
    )
    return server, {
        "review": review_result,
        "comps": comps_result,
        "yield": yield_result,
    }


def _positive_float(value: str) -> float:
    try:
        number = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError("must be a number") from None
    if not (number > 0 and number < float("inf")):
        raise argparse.ArgumentTypeError("must be greater than 0")
    return number


def _nonnegative_float(value: str) -> float:
    try:
        number = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError("must be a number") from None
    if not (number >= 0 and number < float("inf")):
        raise argparse.ArgumentTypeError("must be 0 or greater")
    return number


SCAFFOLD_README = """# Rental comps review workspace

1. Replace `rental_readings.csv`, `rental_comps.csv` and `yield_inputs.csv` with your own data.
2. Review consecutive rent readings and flag changes of 10 percent or more:

   python3 rental_comps_ops.py review rental_readings.csv --min-percent 10 --csv reports/review.csv --md reports/summary.md

3. Compute rent-per-square-foot comp ranges and target rents:

   python3 rental_comps_ops.py comps rental_comps.csv --subject-sqft 850 --bedrooms 2 --lease-months 12

4. Underwrite short-term rental yield:

   python3 rental_comps_ops.py yield yield_inputs.csv --days-per-month 30 --max-rent-to-revenue 30

5. Serve the same rows locally on a read-only JSON API:

   python3 rental_comps_ops.py serve rental_readings.csv --comps rental_comps.csv --yield yield_inputs.csv --port 8765

Required reading columns: id, entity_name, metric_value, currency, captured_at.
Comps rows need area_sqft for rent per square foot.
"""


def scaffold(dest: Path, force: bool = False) -> List[Path]:
    if dest.exists() and any(dest.iterdir()) and not force:
        raise InputError(f"{dest} is not empty; pass --force to overwrite the starter files")
    dest.mkdir(parents=True, exist_ok=True)
    base = Path(__file__).resolve().parent / "examples"
    mapping = (
        ("rental_readings.csv", "rental_readings.csv"),
        ("rental_comps.csv", "rental_comps.csv"),
        ("yield_inputs.csv", "yield_inputs.csv"),
    )
    created: List[Path] = []
    for source_name, target_name in mapping:
        source = base / source_name
        if not source.is_file():
            raise InputError(f"Bundled example not found: {source}")
        target = dest / target_name
        target.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        created.append(target)
    readme_dest = dest / "README.md"
    readme_dest.write_text(SCAFFOLD_README, encoding="utf-8")
    created.append(readme_dest)
    return created


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rental_comps_ops.py",
        description="Review multi-portal rental comp readings, rent per sqft ranges and short-term rental yield.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    review_p = sub.add_parser("review", help="Review rent readings and flag material changes.")
    review_p.add_argument("csv_path", type=Path, help="Rent readings CSV to review.")
    review_p.add_argument(
        "--min-percent",
        dest="min_percent",
        type=_positive_float,
        default=DEFAULT_MIN_PERCENT,
        help="Absolute percent change that counts as material, default 10.",
    )
    review_p.add_argument("--csv", dest="csv_out", type=Path, help="Write the enriched CSV.")
    review_p.add_argument("--md", dest="md_out", type=Path, help="Write the Markdown summary.")
    review_p.add_argument("--json", dest="json_out", type=Path, help="Write the review as JSON.")
    review_p.add_argument("--quiet", action="store_true", help="Do not print the Markdown summary.")

    comps_p = sub.add_parser("comps", help="Deduplicate comps and compute rent-per-sqft ranges.")
    comps_p.add_argument("csv_path", type=Path, help="Rental comps CSV with area_sqft.")
    comps_p.add_argument(
        "--subject-sqft",
        dest="subject_sqft",
        type=_positive_float,
        default=None,
        help="Subject unit area in square feet for target rents.",
    )
    comps_p.add_argument("--bedrooms", type=_nonnegative_float, default=None, help="Keep this bedroom count.")
    comps_p.add_argument(
        "--lease-months", dest="lease_months", type=_positive_float, default=None, help="Keep this lease length."
    )
    comps_p.add_argument("--csv", dest="csv_out", type=Path, help="Write comps rows as CSV.")
    comps_p.add_argument("--md", dest="md_out", type=Path, help="Write the Markdown comps table.")
    comps_p.add_argument("--json", dest="json_out", type=Path, help="Write the comps result as JSON.")
    comps_p.add_argument("--quiet", action="store_true", help="Do not print the Markdown table.")

    yield_p = sub.add_parser("yield", help="Underwrite short-term rental yield from nightly rate and occupancy.")
    yield_p.add_argument("csv_path", type=Path, help="Yield inputs CSV.")
    yield_p.add_argument(
        "--days-per-month",
        dest="days_per_month",
        type=_positive_float,
        default=DEFAULT_DAYS_PER_MONTH,
        help="Days per month used for revenue, default 30.",
    )
    yield_p.add_argument(
        "--max-rent-to-revenue",
        dest="max_rent_to_revenue",
        type=_positive_float,
        default=DEFAULT_MAX_RENT_TO_REVENUE,
        help="Rent-to-revenue ratio above which a property is flagged, default 30.",
    )
    yield_p.add_argument("--csv", dest="csv_out", type=Path, help="Write underwriting rows as CSV.")
    yield_p.add_argument("--md", dest="md_out", type=Path, help="Write the Markdown summary.")
    yield_p.add_argument("--json", dest="json_out", type=Path, help="Write the yield result as JSON.")
    yield_p.add_argument("--quiet", action="store_true", help="Do not print the Markdown summary.")

    validate_p = sub.add_parser("validate", help="Validate a CSV without writing files.")
    validate_p.add_argument("csv_path", type=Path, help="CSV to validate.")
    validate_p.add_argument(
        "--dataset",
        choices=("review", "comps", "yield"),
        default="review",
        help="Schema to validate, default review.",
    )

    serve_p = sub.add_parser("serve", help="Serve review, comps and yield results on a local read-only JSON API.")
    serve_p.add_argument("csv_path", type=Path, help="Rent readings CSV to serve.")
    serve_p.add_argument("--comps", dest="comps_path", type=Path, default=None, help="Optional comps CSV.")
    serve_p.add_argument("--yield", dest="yield_path", type=Path, default=None, help="Optional yield inputs CSV.")
    serve_p.add_argument("--subject-sqft", dest="subject_sqft", type=_positive_float, default=None)
    serve_p.add_argument("--days-per-month", dest="days_per_month", type=_positive_float, default=DEFAULT_DAYS_PER_MONTH)
    serve_p.add_argument(
        "--max-rent-to-revenue",
        dest="max_rent_to_revenue",
        type=_positive_float,
        default=DEFAULT_MAX_RENT_TO_REVENUE,
    )
    serve_p.add_argument("--host", default="127.0.0.1", help="Bind host, default 127.0.0.1.")
    serve_p.add_argument("--port", type=int, default=8765, help="Port, default 8765.")
    serve_p.add_argument(
        "--min-percent",
        dest="min_percent",
        type=_positive_float,
        default=DEFAULT_MIN_PERCENT,
        help="Absolute percent change that counts as material, default 10.",
    )

    scaffold_p = sub.add_parser("scaffold", help="Create a starter workspace with the example CSVs.")
    scaffold_p.add_argument("dest", type=Path, help="Directory for the workspace.")
    scaffold_p.add_argument("--force", action="store_true", help="Overwrite starter files in a non-empty directory.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    return parser


def _write_rows_csv(path: Path, rows: Sequence[Dict[str, Any]]) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            out: Dict[str, Any] = {}
            for key in fields:
                value = row.get(key)
                if isinstance(value, list):
                    out[key] = ",".join(str(item) for item in value)
                elif isinstance(value, float):
                    out[key] = _format_number(value)
                else:
                    out[key] = "" if value is None else value
            writer.writerow(out)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))

    if args.command == "serve":
        try:
            server, results = build_server(
                args.csv_path,
                host=args.host,
                port=args.port,
                min_percent=args.min_percent,
                comps_path=args.comps_path,
                yield_path=args.yield_path,
                subject_sqft=args.subject_sqft,
                days_per_month=args.days_per_month,
                max_rent_to_revenue_pct=args.max_rent_to_revenue,
            )
        except InputError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        host, port = server.server_address[:2]
        print(
            f"Serving {results['review']['summary']['observations']} observations on http://{host}:{port}",
            flush=True,
        )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
        return 0

    if args.command == "scaffold":
        try:
            created = scaffold(args.dest, force=args.force)
        except (InputError, OSError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        for path in created:
            print(f"created {path}")
        return 0

    if args.command == "validate":
        try:
            if args.dataset == "yield":
                records = load_yield_rows(args.csv_path)
                result = underwrite_records(records)
                print(
                    f"Valid: {result['summary']['properties']} yield properties, "
                    f"currencies {', '.join(result['summary']['currencies'])}"
                )
            elif args.dataset == "comps":
                _, records = load_rows(args.csv_path)
                result = analyze_comps(records)
                print(
                    f"Valid: {result['summary']['comps']} comps, "
                    f"{result['summary']['duplicates_dropped']} duplicates, "
                    f"currency {result['summary']['currency']}"
                )
            else:
                fieldnames, records = load_rows(args.csv_path)
                result = review_records(fieldnames, records, DEFAULT_MIN_PERCENT)
                print(
                    f"Valid: {result['summary']['observations']} observations, "
                    f"{result['summary']['series']} series, "
                    f"currencies {', '.join(result['summary']['currencies'])}, "
                    f"{result['summary']['date_range']['start']} to {result['summary']['date_range']['end']}"
                )
        except InputError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        return 0

    if args.command == "review":
        try:
            fieldnames, records = load_rows(args.csv_path)
            result = review_records(fieldnames, records, args.min_percent)
        except InputError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        markdown = render_review_markdown(result["summary"])
        try:
            if args.csv_out is not None:
                write_csv(args.csv_out, fieldnames, result["observations"])
            if args.md_out is not None:
                write_text(args.md_out, markdown)
            if args.json_out is not None:
                write_json(args.json_out, result)
        except OSError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        if not args.quiet:
            print(markdown, end="")
        return 0

    if args.command == "comps":
        try:
            _, records = load_rows(args.csv_path)
            result = analyze_comps(
                records,
                subject_sqft=args.subject_sqft,
                bedrooms=args.bedrooms,
                lease_months=args.lease_months,
            )
        except InputError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        markdown = render_comps_markdown(result)
        try:
            if args.csv_out is not None:
                _write_rows_csv(args.csv_out, result["comps"])
            if args.md_out is not None:
                write_text(args.md_out, markdown)
            if args.json_out is not None:
                write_json(args.json_out, result)
        except OSError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        if not args.quiet:
            print(markdown, end="")
        return 0

    if args.command == "yield":
        try:
            records = load_yield_rows(args.csv_path)
            result = underwrite_records(
                records,
                days_per_month=args.days_per_month,
                max_rent_to_revenue_pct=args.max_rent_to_revenue,
            )
        except InputError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        markdown = render_yield_markdown(result)
        try:
            if args.csv_out is not None:
                _write_rows_csv(args.csv_out, result["properties"])
            if args.md_out is not None:
                write_text(args.md_out, markdown)
            if args.json_out is not None:
                write_json(args.json_out, result)
        except OSError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        if not args.quiet:
            print(markdown, end="")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
