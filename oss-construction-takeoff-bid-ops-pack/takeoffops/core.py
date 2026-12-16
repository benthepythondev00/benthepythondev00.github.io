"""CSV parsing, validation, pipeline, deadline and takeoff calculations for takeoffops."""

from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Optional

REQUIRED_COLUMNS = ("id", "entity_name", "metric_value", "currency", "captured_at")
OPTIONAL_COLUMNS = (
    "stage",
    "due_date",
    "probability_pct",
    "estimator",
    "takeoff_qty",
    "unit",
    "unit_cost",
    "notes",
)
STAGES = ("invited", "takeoff", "submitted", "awarded", "lost")
ACTIVE_STAGES = ("invited", "takeoff", "submitted")

DEFAULT_CONFIG = {
    "stage_probabilities": {
        "invited": 10,
        "takeoff": 25,
        "submitted": 50,
        "awarded": 100,
        "lost": 0,
    },
    "due_soon_days": 7,
    "critical_days": 3,
}


class ValidationError(ValueError):
    """Raised when the bid log does not match the takeoffops schema."""

    def __init__(self, errors: List[str]):
        self.errors = errors
        super().__init__("; ".join(errors))


@dataclass(frozen=True)
class Bid:
    id: str
    entity_name: str
    metric_value: float
    currency: str
    captured_at: date
    stage: str = "invited"
    due_date: Optional[date] = None
    probability_pct: Optional[float] = None
    estimator: str = ""
    takeoff_qty: Optional[float] = None
    unit: str = ""
    unit_cost: Optional[float] = None
    notes: str = ""
    row_number: int = 0

    @property
    def active(self) -> bool:
        return self.stage in ACTIVE_STAGES

    @property
    def takeoff_cost(self) -> Optional[float]:
        if self.takeoff_qty is None or self.unit_cost is None:
            return None
        return round(self.takeoff_qty * self.unit_cost, 2)


def _parse_date(value: str, field: str, errors: List[str]) -> Optional[date]:
    try:
        return date.fromisoformat(value)
    except ValueError:
        errors.append(f"{field}: expected YYYY-MM-DD, got {value!r}")
        return None


def _parse_captured_at(value: str, field: str, errors: List[str]) -> Optional[date]:
    text = value.strip()
    if not text:
        errors.append(f"{field}: captured_at is required")
        return None
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(text).date()
    except ValueError:
        try:
            return date.fromisoformat(text)
        except ValueError:
            errors.append(f"{field}: expected ISO 8601 timestamp, got {value!r}")
            return None


def _parse_float(
    value: str, field: str, errors: List[str], *, minimum: float = 0.0, maximum: Optional[float] = None
) -> Optional[float]:
    try:
        number = float(value)
    except ValueError:
        errors.append(f"{field}: expected a number, got {value!r}")
        return None
    if not math.isfinite(number) or number < minimum or (maximum is not None and number > maximum):
        bound = f">= {minimum}" if maximum is None else f"between {minimum} and {maximum}"
        errors.append(f"{field}: expected a finite number {bound}, got {value!r}")
        return None
    return number


def _optional(value: Optional[str]) -> str:
    return (value or "").strip()


def load_config(path: Optional[Path] = None) -> Dict[str, object]:
    if path is None:
        return json.loads(json.dumps(DEFAULT_CONFIG))
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValidationError([f"config: file not found: {path}"]) from exc
    except json.JSONDecodeError as exc:
        raise ValidationError([f"config: invalid JSON: {exc}"]) from exc
    if not isinstance(raw, dict):
        raise ValidationError(["config: expected a JSON object"])
    errors: List[str] = []
    unknown = sorted(set(raw) - set(DEFAULT_CONFIG))
    if unknown:
        errors.append(f"config: unknown keys: {', '.join(unknown)}")
    config = json.loads(json.dumps(DEFAULT_CONFIG))
    probabilities = raw.get("stage_probabilities")
    if probabilities is not None:
        if not isinstance(probabilities, dict):
            errors.append("config: stage_probabilities must be an object")
        else:
            unknown_stages = sorted(set(probabilities) - set(STAGES))
            if unknown_stages:
                errors.append(f"config: unknown stages: {', '.join(unknown_stages)}")
            missing_stages = sorted(set(STAGES) - set(probabilities))
            if missing_stages:
                errors.append(f"config: missing stage probabilities: {', '.join(missing_stages)}")
            for stage in STAGES:
                if stage not in probabilities:
                    continue
                value = probabilities[stage]
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 100:
                    errors.append(f"config: stage_probabilities.{stage} must be a number between 0 and 100")
                else:
                    config["stage_probabilities"][stage] = float(value)
    for key in ("due_soon_days", "critical_days"):
        if key not in raw:
            continue
        value = raw[key]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            errors.append(f"config: {key} must be a whole number >= 0")
        else:
            config[key] = value
    if (
        isinstance(config["critical_days"], int)
        and isinstance(config["due_soon_days"], int)
        and config["critical_days"] > config["due_soon_days"]
    ):
        errors.append("config: critical_days must be <= due_soon_days")
    if errors:
        raise ValidationError(errors)
    return config


def read_bids(path: Path, as_of: Optional[date] = None) -> List[Bid]:
    try:
        with Path(path).open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            headers = [h.strip() for h in (reader.fieldnames or [])]
            rows = list(reader)
    except FileNotFoundError as exc:
        raise ValidationError([f"file: not found: {path}"]) from exc
    if not headers:
        raise ValidationError(["file: CSV has no header row"])
    errors: List[str] = []
    missing = [column for column in REQUIRED_COLUMNS if column not in headers]
    if missing:
        raise ValidationError([f"header: missing required column(s): {', '.join(missing)}"])
    if not rows:
        raise ValidationError(["file: CSV has no data rows"])
    bids: List[Bid] = []
    seen_ids: Dict[str, int] = {}
    currencies: Dict[str, int] = {}
    for index, raw in enumerate(rows, start=2):
        row = {(key or "").strip(): (value or "").strip() for key, value in raw.items() if key is not None}
        row_errors: List[str] = []
        bid_id = row.get("id", "")
        if not bid_id:
            row_errors.append("id is required")
        elif bid_id in seen_ids:
            row_errors.append(f"id: duplicate id {bid_id!r} (first on row {seen_ids[bid_id]})")
        else:
            seen_ids[bid_id] = index
        entity_name = row.get("entity_name", "")
        if not entity_name:
            row_errors.append("entity_name is required")
        metric_value = _parse_float(row.get("metric_value", ""), "metric_value", row_errors)
        currency = row.get("currency", "").upper()
        if not currency or len(currency) != 3 or not currency.isalpha():
            row_errors.append(f"currency: expected a 3-letter code, got {row.get('currency', '')!r}")
        else:
            currencies.setdefault(currency, index)
        captured_at = _parse_captured_at(row.get("captured_at", ""), "captured_at", row_errors)
        if captured_at and as_of and captured_at > as_of:
            row_errors.append(f"captured_at: {captured_at.isoformat()} is after as-of {as_of.isoformat()}")
        stage = (row.get("stage") or "invited").lower()
        if stage not in STAGES:
            row_errors.append(f"stage: expected one of {', '.join(STAGES)}, got {stage!r}")
            stage = "invited"
        due_raw = row.get("due_date", "")
        due_date = _parse_date(due_raw, "due_date", row_errors) if due_raw else None
        if "due_date" in headers and stage in ACTIVE_STAGES and not due_raw:
            row_errors.append(f"due_date: required for stage {stage!r}")
        probability_raw = row.get("probability_pct", "")
        probability = (
            _parse_float(probability_raw, "probability_pct", row_errors, minimum=0.0, maximum=100.0)
            if probability_raw
            else None
        )
        qty_raw = row.get("takeoff_qty", "")
        cost_raw = row.get("unit_cost", "")
        takeoff_qty = _parse_float(qty_raw, "takeoff_qty", row_errors) if qty_raw else None
        unit_cost = _parse_float(cost_raw, "unit_cost", row_errors) if cost_raw else None
        if bool(qty_raw) != bool(cost_raw):
            row_errors.append("takeoff_qty and unit_cost must both be set or both be blank")
        if row_errors:
            errors.extend(f"row {index} ({bid_id or 'no id'}): {message}" for message in row_errors)
            continue
        bids.append(
            Bid(
                id=bid_id,
                entity_name=entity_name,
                metric_value=metric_value if metric_value is not None else 0.0,
                currency=currency,
                captured_at=captured_at,
                stage=stage,
                due_date=due_date,
                probability_pct=probability,
                estimator=row.get("estimator", ""),
                takeoff_qty=takeoff_qty,
                unit=row.get("unit", ""),
                unit_cost=unit_cost,
                notes=row.get("notes", ""),
                row_number=index,
            )
        )
    if len(currencies) > 1:
        details = ", ".join(f"{code} (row {row})" for code, row in sorted(currencies.items()))
        errors.append(f"currency: mixed currencies are not supported in one file: {details}")
    if errors:
        raise ValidationError(errors)
    return bids


def _probability(bid: Bid, config: Dict[str, object]) -> float:
    if bid.probability_pct is not None:
        return float(bid.probability_pct)
    return float(config["stage_probabilities"][bid.stage])


def _round_money(value: float) -> float:
    return round(float(value) + 1e-9, 2)


def pipeline(bids: List[Bid], as_of: date, config: Dict[str, object]) -> Dict[str, object]:
    if not bids:
        raise ValidationError(["file: CSV has no data rows"])
    currency = bids[0].currency
    active = [bid for bid in bids if bid.active]
    awarded = [bid for bid in bids if bid.stage == "awarded"]
    lost = [bid for bid in bids if bid.stage == "lost"]
    due_soon_days = int(config["due_soon_days"])
    due_soon = [
        bid
        for bid in active
        if bid.due_date is not None and 0 <= (bid.due_date - as_of).days <= due_soon_days
    ]
    overdue = [bid for bid in active if bid.due_date is not None and bid.due_date < as_of]
    stage_breakdown = []
    for stage in STAGES:
        rows = [bid for bid in bids if bid.stage == stage]
        stage_breakdown.append(
            {
                "stage": stage,
                "count": len(rows),
                "value": _round_money(sum(bid.metric_value for bid in rows)),
            }
        )
    decided = len(awarded) + len(lost)
    win_rate = _round_money(len(awarded) / decided * 100.0) if decided else None
    return {
        "as_of": as_of.isoformat(),
        "currency": currency,
        "stage_breakdown": stage_breakdown,
        "active_bids": len(active),
        "active_value": _round_money(sum(bid.metric_value for bid in active)),
        "weighted_pipeline": _round_money(
            sum(bid.metric_value * _probability(bid, config) / 100.0 for bid in active)
        ),
        "due_soon_days": due_soon_days,
        "due_soon_count": len(due_soon),
        "due_soon_value": _round_money(sum(bid.metric_value for bid in due_soon)),
        "overdue_count": len(overdue),
        "overdue_value": _round_money(sum(bid.metric_value for bid in overdue)),
        "awarded_count": len(awarded),
        "awarded_value": _round_money(sum(bid.metric_value for bid in awarded)),
        "lost_count": len(lost),
        "lost_value": _round_money(sum(bid.metric_value for bid in lost)),
        "win_rate_pct": win_rate,
        "missing_takeoff_count": sum(1 for bid in active if bid.takeoff_cost is None),
    }


def deadline_rows(
    bids: List[Bid], as_of: date, config: Dict[str, object], days: int = 30
) -> Dict[str, object]:
    if days < 0:
        raise ValidationError(["--days: expected a whole number >= 0"])
    critical_days = int(config["critical_days"])
    due_soon_days = int(config["due_soon_days"])
    rows = []
    for bid in bids:
        if not bid.active or bid.due_date is None:
            continue
        days_left = (bid.due_date - as_of).days
        if days_left < 0 or days_left <= days:
            if days_left < 0:
                urgency = "overdue"
            elif days_left <= critical_days:
                urgency = "critical"
            elif days_left <= due_soon_days:
                urgency = "soon"
            else:
                urgency = "scheduled"
            rows.append(
                {
                    "id": bid.id,
                    "entity_name": bid.entity_name,
                    "stage": bid.stage,
                    "due_date": bid.due_date.isoformat(),
                    "days_left": days_left,
                    "urgency": urgency,
                    "metric_value": _round_money(bid.metric_value),
                    "currency": bid.currency,
                    "estimator": bid.estimator,
                    "probability_pct": _probability(bid, config),
                }
            )
    rows.sort(key=lambda row: (row["due_date"], row["id"]))
    currency = bids[0].currency if bids else "USD"
    return {
        "as_of": as_of.isoformat(),
        "currency": currency,
        "window_days": days,
        "count": len(rows),
        "value": _round_money(sum(row["metric_value"] for row in rows)),
        "rows": rows,
    }


def takeoff_rows(bids: List[Bid]) -> Dict[str, object]:
    rows = []
    covered_value = 0.0
    covered_cost = 0.0
    negative = 0
    missing = 0
    for bid in bids:
        cost = bid.takeoff_cost
        if cost is None:
            missing += 1
            flag = "missing_breakdown"
            margin = None
            margin_pct = None
        else:
            covered_value += bid.metric_value
            covered_cost += cost
            margin = _round_money(bid.metric_value - cost)
            margin_pct = _round_money(margin / bid.metric_value * 100.0) if bid.metric_value > 0 else None
            if cost > bid.metric_value:
                negative += 1
                flag = "negative_margin"
            else:
                flag = "ok"
        rows.append(
            {
                "id": bid.id,
                "entity_name": bid.entity_name,
                "stage": bid.stage,
                "metric_value": _round_money(bid.metric_value),
                "currency": bid.currency,
                "takeoff_qty": bid.takeoff_qty,
                "unit": bid.unit,
                "unit_cost": bid.unit_cost,
                "takeoff_cost": cost,
                "margin": margin,
                "margin_pct": margin_pct,
                "flag": flag,
            }
        )
    order = {"negative_margin": 0, "missing_breakdown": 1, "ok": 2}
    rows.sort(key=lambda row: (order[row["flag"]], row["id"]))
    margin_total = _round_money(covered_value - covered_cost)
    return {
        "currency": bids[0].currency if bids else "USD",
        "covered_count": len(bids) - missing,
        "missing_count": missing,
        "negative_margin_count": negative,
        "covered_estimated_value": _round_money(covered_value),
        "total_takeoff_cost": _round_money(covered_cost),
        "total_margin": margin_total,
        "margin_pct": _round_money(margin_total / covered_value * 100.0) if covered_value > 0 else None,
        "rows": rows,
    }
