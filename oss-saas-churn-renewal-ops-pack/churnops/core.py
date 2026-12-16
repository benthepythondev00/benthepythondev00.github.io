"""Core parsing, validation, metrics and renewal risk scoring for churnops."""

from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple

REQUIRED_COLUMNS = ("customer_id", "mrr", "status", "started_at")
OPTIONAL_COLUMNS = (
    "customer_name",
    "plan",
    "renews_at",
    "churned_at",
    "previous_mrr",
    "usage_score",
    "support_tickets_30d",
    "payment_failures_30d",
    "days_since_login",
    "contract_months",
)
VALID_STATUSES = ("active", "churned")

DEFAULT_CONFIG = {
    "weights": {
        "payment_failure": 35,
        "payment_failure_extra": 10,
        "usage_low": 20,
        "usage_mid": 10,
        "login_stale": 20,
        "login_warm": 10,
        "support_heavy": 15,
        "support_mid": 10,
        "month_to_month": 10,
        "new_account": 10,
    },
    "thresholds": {
        "usage_low": 25,
        "usage_mid": 50,
        "login_stale_days": 60,
        "login_warm_days": 30,
        "support_heavy": 5,
        "support_mid": 3,
        "new_account_days": 90,
    },
    "bands": {
        "high": 60,
        "medium": 30,
    },
}


class ValidationError(ValueError):
    """Raised when the subscription file does not match the churnops schema."""

    def __init__(self, errors: List[str]):
        self.errors = errors
        super().__init__("; ".join(errors))


@dataclass(frozen=True)
class Subscription:
    customer_id: str
    mrr: float
    status: str
    started_at: date
    customer_name: str = ""
    plan: str = ""
    renews_at: Optional[date] = None
    churned_at: Optional[date] = None
    previous_mrr: float = 0.0
    usage_score: Optional[float] = None
    support_tickets_30d: Optional[int] = None
    payment_failures_30d: Optional[int] = None
    days_since_login: Optional[int] = None
    contract_months: Optional[int] = None
    row_number: int = 0


def _parse_date(value: str, field: str, errors: List[str]) -> Optional[date]:
    try:
        return date.fromisoformat(value)
    except ValueError:
        errors.append(f"{field}: expected YYYY-MM-DD, got {value!r}")
        return None


def _parse_float(value: str, field: str, errors: List[str], *, minimum: float = 0.0) -> Optional[float]:
    try:
        number = float(value)
    except ValueError:
        errors.append(f"{field}: expected a number, got {value!r}")
        return None
    if not math.isfinite(number) or number < minimum:
        errors.append(f"{field}: expected a finite number >= {minimum}, got {value!r}")
        return None
    return number


def _parse_int(value: str, field: str, errors: List[str], *, minimum: int = 0) -> Optional[int]:
    try:
        number = int(value)
    except ValueError:
        errors.append(f"{field}: expected a whole number, got {value!r}")
        return None
    if number < minimum:
        errors.append(f"{field}: expected an integer >= {minimum}, got {value!r}")
        return None
    return number


def _optional(value: Optional[str]) -> str:
    return (value or "").strip()


def read_subscriptions(path: Path, as_of: Optional[date] = None) -> List[Subscription]:
    errors: List[str] = []
    try:
        handle = path.open(newline="", encoding="utf-8-sig")
    except OSError as exc:
        raise ValidationError([f"file: cannot read {path}: {exc}"]) from exc

    with handle:
        reader = csv.DictReader(handle)
        headers = [h.strip() for h in (reader.fieldnames or [])]
        missing = [c for c in REQUIRED_COLUMNS if c not in headers]
        if missing:
            raise ValidationError([f"header: missing required column(s): {', '.join(missing)}"])

        rows: List[Subscription] = []
        seen: Dict[str, int] = {}
        for line_no, raw in enumerate(reader, start=2):
            errors_before = len(errors)
            row = {key.strip(): _optional(value) for key, value in raw.items() if key is not None}
            prefix = f"row {line_no}"

            customer_id = row.get("customer_id", "")
            if not customer_id:
                errors.append(f"{prefix}: customer_id is empty")
            elif customer_id in seen:
                errors.append(f"{prefix}: duplicate customer_id {customer_id!r} (first on row {seen[customer_id]})")
            else:
                seen[customer_id] = line_no

            status = row.get("status", "").lower()
            if status not in VALID_STATUSES:
                errors.append(f"{prefix}: status must be active or churned, got {row.get('status', '')!r}")

            mrr = _parse_float(row.get("mrr", ""), f"{prefix} mrr", errors)
            started_at = _parse_date(row.get("started_at", ""), f"{prefix} started_at", errors)
            if started_at and as_of and started_at > as_of:
                errors.append(f"{prefix}: started_at {started_at.isoformat()} is after as_of {as_of.isoformat()}")

            renews_at = _parse_date(row["renews_at"], f"{prefix} renews_at", errors) if row.get("renews_at") else None
            churned_at = _parse_date(row["churned_at"], f"{prefix} churned_at", errors) if row.get("churned_at") else None

            if status == "active" and not renews_at:
                errors.append(f"{prefix}: active subscription needs renews_at")
            if status == "churned" and not churned_at:
                errors.append(f"{prefix}: churned subscription needs churned_at")
            if status == "active" and row.get("churned_at"):
                errors.append(f"{prefix}: active subscription must not have churned_at")
            if status == "churned" and churned_at and as_of and churned_at > as_of:
                errors.append(f"{prefix}: churned_at {churned_at.isoformat()} is after as_of {as_of.isoformat()}")

            previous_mrr = mrr if mrr is not None else 0.0
            if row.get("previous_mrr"):
                parsed_prev = _parse_float(row["previous_mrr"], f"{prefix} previous_mrr", errors)
                if parsed_prev is not None:
                    previous_mrr = parsed_prev

            usage_score: Optional[float] = None
            if row.get("usage_score"):
                usage_score = _parse_float(row["usage_score"], f"{prefix} usage_score", errors)
                if usage_score is not None and usage_score > 100:
                    errors.append(f"{prefix}: usage_score must be between 0 and 100, got {score_text(usage_score)}")
                    usage_score = None

            support_tickets = _parse_int(row["support_tickets_30d"], f"{prefix} support_tickets_30d", errors) if row.get("support_tickets_30d") else None
            payment_failures = _parse_int(row["payment_failures_30d"], f"{prefix} payment_failures_30d", errors) if row.get("payment_failures_30d") else None
            days_since_login = _parse_int(row["days_since_login"], f"{prefix} days_since_login", errors) if row.get("days_since_login") else None
            contract_months = _parse_int(row["contract_months"], f"{prefix} contract_months", errors) if row.get("contract_months") else None

            if len(errors) > errors_before:
                # Keep parsing so the caller gets every problem in one run, but skip constructing a broken row.
                continue

            rows.append(
                Subscription(
                    customer_id=customer_id,
                    mrr=mrr if mrr is not None else 0.0,
                    status=status,
                    started_at=started_at if started_at is not None else date.min,
                    customer_name=row.get("customer_name", ""),
                    plan=row.get("plan", ""),
                    renews_at=renews_at,
                    churned_at=churned_at,
                    previous_mrr=previous_mrr,
                    usage_score=usage_score,
                    support_tickets_30d=support_tickets,
                    payment_failures_30d=payment_failures,
                    days_since_login=days_since_login,
                    contract_months=contract_months,
                    row_number=line_no,
                )
            )

    if errors:
        raise ValidationError(errors)
    return rows


def score_text(score: float) -> str:
    return f"{score:g}"


def load_config(path: Optional[Path] = None) -> Dict[str, Dict[str, float]]:
    config = {
        "weights": dict(DEFAULT_CONFIG["weights"]),
        "thresholds": dict(DEFAULT_CONFIG["thresholds"]),
        "bands": dict(DEFAULT_CONFIG["bands"]),
    }
    if path is None:
        return config
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValidationError([f"config: cannot read {path}: {exc}"]) from exc
    if not isinstance(raw, dict):
        raise ValidationError(["config: top-level value must be an object"])
    for section, defaults in config.items():
        if section not in raw:
            continue
        supplied = raw[section]
        if not isinstance(supplied, dict):
            raise ValidationError([f"config: {section} must be an object"])
        unknown = sorted(set(supplied) - set(defaults))
        if unknown:
            raise ValidationError([f"config: unknown {section} key(s): {', '.join(unknown)}"])
        for key, value in supplied.items():
            if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
                raise ValidationError([f"config: {section}.{key} must be a finite number"])
            if value < 0:
                raise ValidationError([f"config: {section}.{key} must be >= 0"])
            defaults[key] = float(value)
    return config


def _round_money(value: float) -> float:
    return round(float(value), 2)


def _round_rate(value: float) -> float:
    return round(float(value), 2)


def _renewal_days(sub: Subscription, as_of: date) -> Optional[int]:
    if sub.renews_at is None:
        return None
    return (sub.renews_at - as_of).days


def compute_metrics(
    subscriptions: List[Subscription],
    as_of: date,
    config: Optional[Dict[str, Dict[str, float]]] = None,
) -> Dict[str, object]:
    window = as_of - timedelta(days=30)
    active = [s for s in subscriptions if s.status == "active" and s.started_at <= as_of]
    churned_in_window = [
        s for s in subscriptions
        if s.status == "churned" and s.churned_at is not None and window <= s.churned_at <= as_of
    ]

    active_mrr = sum(s.mrr for s in active)
    churned_mrr = sum(s.mrr for s in churned_in_window)
    revenue_base = active_mrr + churned_mrr
    logo_base = len(active) + len(churned_in_window)

    base = [
        s for s in subscriptions
        if s.started_at <= window and (
            s.status == "active"
            or (s.status == "churned" and s.churned_at is not None and window <= s.churned_at <= as_of)
        )
    ]
    starting_mrr = sum(s.previous_mrr for s in base)
    expansion = sum(max(s.mrr - s.previous_mrr, 0.0) for s in base if s.status == "active")
    contraction = sum(max(s.previous_mrr - s.mrr, 0.0) for s in base if s.status == "active")
    churned_base_mrr = sum(s.previous_mrr for s in base if s.status == "churned")

    nrr = None
    grr = None
    if starting_mrr > 0:
        nrr = _round_rate((starting_mrr + expansion - contraction - churned_base_mrr) / starting_mrr * 100.0)
        grr = _round_rate((starting_mrr - contraction - churned_base_mrr) / starting_mrr * 100.0)

    metrics: Dict[str, object] = {
        "active_customers": len(active),
        "active_mrr": _round_money(active_mrr),
        "arr": _round_money(active_mrr * 12.0),
        "churned_customers_30d": len(churned_in_window),
        "churned_mrr_30d": _round_money(churned_mrr),
        "gross_revenue_churn_rate_pct": _round_rate(churned_mrr / revenue_base * 100.0) if revenue_base > 0 else 0.0,
        "logo_churn_rate_pct": _round_rate(len(churned_in_window) / logo_base * 100.0) if logo_base > 0 else 0.0,
        "nrr_pct": nrr,
        "grr_pct": grr,
    }
    for days in (30, 60, 90):
        due = [
            s for s in active
            if s.renews_at is not None and 0 <= (s.renews_at - as_of).days <= days
        ]
        metrics[f"renewals_due_{days}d"] = {
            "customers": len(due),
            "mrr": _round_money(sum(s.mrr for s in due)),
        }

    if config is None:
        config = load_config()
    risks = risk_rows(subscriptions, as_of, config=config, days=None, min_band="low")
    high = [r for r in risks if r["risk_band"] == "high"]
    metrics["high_risk_customers"] = len(high)
    metrics["high_risk_mrr"] = _round_money(sum(r["mrr"] for r in high))
    return metrics


def _signal(reason: str, points: float) -> Dict[str, object]:
    return {"reason": reason, "points": points}


def score_subscription(sub: Subscription, as_of: date, config: Dict[str, Dict[str, float]]) -> Tuple[int, str, str, List[Dict[str, object]]]:
    weights = config["weights"]
    thresholds = config["thresholds"]
    bands = config["bands"]
    signals: List[Dict[str, object]] = []
    score = 0.0

    if sub.payment_failures_30d and sub.payment_failures_30d >= 1:
        points = weights["payment_failure"] + weights["payment_failure_extra"] * (sub.payment_failures_30d - 1)
        signals.append(_signal(f"{sub.payment_failures_30d} failed payment(s) in 30d", points))
        score += points

    if sub.usage_score is not None:
        if sub.usage_score < thresholds["usage_low"]:
            signals.append(_signal(f"usage score {score_text(sub.usage_score)} below {score_text(thresholds['usage_low'])}", weights["usage_low"]))
            score += weights["usage_low"]
        elif sub.usage_score < thresholds["usage_mid"]:
            signals.append(_signal(f"usage score {score_text(sub.usage_score)} below {score_text(thresholds['usage_mid'])}", weights["usage_mid"]))
            score += weights["usage_mid"]

    if sub.days_since_login is not None:
        if sub.days_since_login > thresholds["login_stale_days"]:
            signals.append(_signal(f"no login for {sub.days_since_login} days", weights["login_stale"]))
            score += weights["login_stale"]
        elif sub.days_since_login > thresholds["login_warm_days"]:
            signals.append(_signal(f"no login for {sub.days_since_login} days", weights["login_warm"]))
            score += weights["login_warm"]

    if sub.support_tickets_30d is not None:
        if sub.support_tickets_30d >= thresholds["support_heavy"]:
            signals.append(_signal(f"{sub.support_tickets_30d} support tickets in 30d", weights["support_heavy"]))
            score += weights["support_heavy"]
        elif sub.support_tickets_30d >= thresholds["support_mid"]:
            signals.append(_signal(f"{sub.support_tickets_30d} support tickets in 30d", weights["support_mid"]))
            score += weights["support_mid"]

    if sub.contract_months is not None and sub.contract_months <= 1:
        signals.append(_signal("month-to-month contract", weights["month_to_month"]))
        score += weights["month_to_month"]

    tenure_days = (as_of - sub.started_at).days
    if tenure_days < thresholds["new_account_days"]:
        signals.append(_signal(f"new account ({tenure_days} days)", weights["new_account"]))
        score += weights["new_account"]

    score_int = int(min(100, round(score)))
    if score_int >= bands["high"]:
        band = "high"
    elif score_int >= bands["medium"]:
        band = "medium"
    else:
        band = "low"

    days = _renewal_days(sub, as_of)
    if sub.payment_failures_30d and sub.payment_failures_30d >= 1:
        next_step = "Payment recovery: confirm card and retry charge"
    elif days is not None and days < 0 and band in ("high", "medium"):
        next_step = "Overdue renewal: escalate now"
    elif band == "high" and days is not None and 0 <= days <= 30:
        next_step = "Executive renewal review this week"
    elif band == "high":
        next_step = "CSM health review before renewal"
    elif band == "medium":
        next_step = "Check in on usage and open tickets"
    else:
        next_step = "Standard renewal touch"
    return score_int, band, next_step, signals


def risk_rows(
    subscriptions: List[Subscription],
    as_of: date,
    *,
    config: Dict[str, Dict[str, float]],
    days: Optional[int] = None,
    min_band: str = "low",
) -> List[Dict[str, object]]:
    order = {"low": 0, "medium": 1, "high": 2}
    minimum = order[min_band]
    out: List[Dict[str, object]] = []
    for sub in subscriptions:
        if sub.status != "active" or sub.started_at > as_of:
            continue
        days_to_renewal = _renewal_days(sub, as_of)
        if days is not None:
            if days_to_renewal is None or days_to_renewal < 0 or days_to_renewal > days:
                continue
        score, band, next_step, signals = score_subscription(sub, as_of, config)
        if order[band] < minimum:
            continue
        out.append(
            {
                "customer_id": sub.customer_id,
                "customer_name": sub.customer_name,
                "plan": sub.plan,
                "mrr": _round_money(sub.mrr),
                "renews_at": sub.renews_at.isoformat() if sub.renews_at else "",
                "days_to_renewal": days_to_renewal,
                "risk_score": score,
                "risk_band": band,
                "next_step": next_step,
                "signals": signals,
            }
        )
    out.sort(key=lambda r: (-int(r["risk_score"]), r["days_to_renewal"] if r["days_to_renewal"] is not None else 10**6, str(r["customer_id"])))
    return out


def renewal_rows(
    subscriptions: List[Subscription],
    as_of: date,
    *,
    config: Dict[str, Dict[str, float]],
    days: int = 30,
) -> List[Dict[str, object]]:
    active = [s for s in subscriptions if s.status == "active" and s.started_at <= as_of and s.renews_at is not None]
    due = [s for s in active if 0 <= (s.renews_at - as_of).days <= days]
    due.sort(key=lambda s: (s.renews_at, s.customer_id))
    out: List[Dict[str, object]] = []
    for sub in due:
        score, band, next_step, signals = score_subscription(sub, as_of, config)
        out.append(
            {
                "customer_id": sub.customer_id,
                "customer_name": sub.customer_name,
                "plan": sub.plan,
                "mrr": _round_money(sub.mrr),
                "renews_at": sub.renews_at.isoformat() if sub.renews_at else "",
                "days_to_renewal": _renewal_days(sub, as_of),
                "risk_score": score,
                "risk_band": band,
                "next_step": next_step,
                "signals": signals,
            }
        )
    return out


def analyze(subscriptions: List[Subscription], as_of: date, *, config: Dict[str, Dict[str, float]], top: int = 5) -> Dict[str, object]:
    metrics = compute_metrics(subscriptions, as_of, config)
    risks = risk_rows(subscriptions, as_of, config=config, days=None, min_band="low")
    return {
        "as_of": as_of.isoformat(),
        "metrics": metrics,
        "top_risk_accounts": risks[:top],
        "risk_rule_version": "weights-v1",
    }
