"""Parsing, validation and margin recovery calculations for returnops."""

from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ORDER_REQUIRED = ("order_id", "sku", "units_sold", "gross_revenue", "shipped_at")
RETURN_REQUIRED = (
    "return_id",
    "order_id",
    "sku",
    "reason",
    "requested_at",
    "received_at",
    "quantity",
    "refund_amount",
    "return_shipping",
    "restocking_fee",
    "resale_value",
    "disposition",
)
DISPOSITIONS = ("pending", "restock", "refurbish", "liquidate", "scrap")
DEFAULT_CONFIG = {
    "high_return_rate_pct": 10.0,
    "high_leak_ratio_pct": 10.0,
    "aging_days": 7,
}
CENT = Decimal("0.01")


class ValidationError(ValueError):
    """Raised when one of the CSV files does not match the returnops schema."""

    def __init__(self, errors: List[str]):
        self.errors = errors
        super().__init__("; ".join(errors))


@dataclass(frozen=True)
class OrderLine:
    order_id: str
    sku: str
    product_name: str
    units_sold: int
    gross_revenue: Decimal
    shipped_at: date
    row_number: int


@dataclass(frozen=True)
class ReturnRecord:
    return_id: str
    order_id: str
    sku: str
    reason: str
    requested_at: date
    received_at: Optional[date]
    quantity: int
    refund_amount: Decimal
    return_shipping: Decimal
    restocking_fee: Decimal
    resale_value: Decimal
    disposition: str
    row_number: int


@dataclass
class Dataset:
    orders: List[OrderLine]
    returns: List[ReturnRecord]
    errors: List[str]
    warnings: List[str]


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def pct(numerator: Decimal, denominator: Decimal) -> Decimal:
    if denominator == 0:
        return Decimal("0.00")
    return (numerator / denominator * Decimal(100)).quantize(CENT, rounding=ROUND_HALF_UP)


def _dec(value: str, field: str, errors: List[str], *, minimum: Decimal = Decimal("0")) -> Optional[Decimal]:
    text = (value or "").strip()
    try:
        number = Decimal(text)
    except Exception:
        errors.append(f"{field}: expected a number, got {value!r}")
        return None
    if not number.is_finite() or number < minimum:
        errors.append(f"{field}: expected a finite number >= {minimum}, got {value!r}")
        return None
    return money(number)


def _int(value: str, field: str, errors: List[str], *, minimum: int = 1) -> Optional[int]:
    text = (value or "").strip()
    try:
        number = int(text)
    except ValueError:
        errors.append(f"{field}: expected a whole number, got {value!r}")
        return None
    if number < minimum:
        errors.append(f"{field}: expected an integer >= {minimum}, got {value!r}")
        return None
    return number


def _date(value: str, field: str, errors: List[str]) -> Optional[date]:
    text = (value or "").strip()
    if not text:
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        errors.append(f"{field}: expected YYYY-MM-DD, got {value!r}")
        return None


def _read_csv(path: Path, label: str, errors: List[str]) -> Tuple[List[Dict[str, str]], List[str]]:
    try:
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            fieldnames = [name.strip() for name in (reader.fieldnames or [])]
            rows = []
            for raw in reader:
                rows.append({(key or "").strip(): (value or "").strip() for key, value in raw.items()})
            return rows, fieldnames
    except OSError as exc:
        errors.append(f"{label}: cannot read {path}: {exc}")
        return [], []


def load_config(path: Optional[Path] = None) -> Dict[str, float]:
    if path is None:
        return dict(DEFAULT_CONFIG)
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValidationError([f"config: cannot read {path}: {exc}"]) from exc
    except json.JSONDecodeError as exc:
        raise ValidationError([f"config: invalid JSON: {exc}"]) from exc
    if not isinstance(data, dict):
        raise ValidationError(["config: expected a JSON object"])
    unknown = sorted(set(data) - set(DEFAULT_CONFIG))
    if unknown:
        raise ValidationError([f"config: unknown key(s): {', '.join(unknown)}"])
    config = dict(DEFAULT_CONFIG)
    for key, value in data.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValidationError([f"config: {key} must be a non-negative number, got {value!r}"])
        config[key] = float(value)
    if int(config["aging_days"]) != config["aging_days"]:
        raise ValidationError(["config: aging_days must be a whole number"])
    return config


def read_dataset(orders_path: Path, returns_path: Path, as_of: Optional[date] = None) -> Dataset:
    if as_of is None:
        as_of = date.today()
    errors: List[str] = []
    warnings: List[str] = []

    order_rows, order_fields = _read_csv(Path(orders_path), "orders.csv", errors)
    missing = [name for name in ORDER_REQUIRED if name not in order_fields]
    if missing and order_fields:
        errors.append(f"orders.csv: missing required column(s): {', '.join(missing)}")
    elif not order_fields and not errors:
        errors.append("orders.csv: file is empty")

    return_rows, return_fields = _read_csv(Path(returns_path), "returns.csv", errors)
    missing = [name for name in RETURN_REQUIRED if name not in return_fields]
    if missing and return_fields:
        errors.append(f"returns.csv: missing required column(s): {', '.join(missing)}")
    elif not return_fields and not errors:
        errors.append("returns.csv: file is empty")

    orders: List[OrderLine] = []
    seen_orders: Dict[str, OrderLine] = {}
    for index, row in enumerate(order_rows, start=2):
        prefix = f"orders.csv row {index}"
        order_id = row.get("order_id", "")
        sku = row.get("sku", "")
        if not order_id:
            errors.append(f"{prefix}: order_id is empty")
        elif order_id in seen_orders:
            errors.append(f"{prefix}: duplicate order_id {order_id!r}")
        if not sku:
            errors.append(f"{prefix}: sku is empty")
        units = _int(row.get("units_sold", ""), f"{prefix}: units_sold", errors)
        revenue = _dec(row.get("gross_revenue", ""), f"{prefix}: gross_revenue", errors)
        shipped = _date(row.get("shipped_at", ""), f"{prefix}: shipped_at", errors)
        if shipped is None and row.get("shipped_at", ""):
            pass
        elif shipped is None:
            errors.append(f"{prefix}: shipped_at is empty")
        elif shipped > as_of:
            errors.append(f"{prefix}: shipped_at {shipped.isoformat()} is after as-of {as_of.isoformat()}")
        if order_id and sku and units is not None and revenue is not None and shipped is not None:
            line = OrderLine(
                order_id=order_id,
                sku=sku,
                product_name=row.get("product_name", ""),
                units_sold=units,
                gross_revenue=revenue,
                shipped_at=shipped,
                row_number=index,
            )
            orders.append(line)
            seen_orders[order_id] = line

    returns: List[ReturnRecord] = []
    seen_returns = set()
    for index, row in enumerate(return_rows, start=2):
        prefix = f"returns.csv row {index}"
        return_id = row.get("return_id", "")
        order_id = row.get("order_id", "")
        sku = row.get("sku", "")
        if not return_id:
            errors.append(f"{prefix}: return_id is empty")
        elif return_id in seen_returns:
            errors.append(f"{prefix}: duplicate return_id {return_id!r}")
        if return_id:
            seen_returns.add(return_id)
        order = seen_orders.get(order_id)
        if not order_id:
            errors.append(f"{prefix}: order_id is empty")
        elif order is None:
            errors.append(f"{prefix}: unknown order_id {order_id!r}")
        elif sku and sku != order.sku:
            errors.append(f"{prefix}: sku {sku!r} does not match order {order_id} sku {order.sku!r}")
        if not sku:
            errors.append(f"{prefix}: sku is empty")
        reason = row.get("reason", "") or "unspecified"
        requested = _date(row.get("requested_at", ""), f"{prefix}: requested_at", errors)
        if requested is None and not row.get("requested_at", ""):
            errors.append(f"{prefix}: requested_at is empty")
        elif requested is not None and requested > as_of:
            errors.append(f"{prefix}: requested_at {requested.isoformat()} is after as-of {as_of.isoformat()}")
        received_text = row.get("received_at", "")
        received = _date(received_text, f"{prefix}: received_at", errors)
        if received_text and received is None:
            pass
        elif received is not None:
            if received > as_of:
                errors.append(f"{prefix}: received_at {received.isoformat()} is after as-of {as_of.isoformat()}")
            if requested is not None and received < requested:
                errors.append(f"{prefix}: received_at {received.isoformat()} is before requested_at {requested.isoformat()}")
        if requested is not None and order is not None and requested < order.shipped_at:
            errors.append(
                f"{prefix}: requested_at {requested.isoformat()} is before order shipped_at {order.shipped_at.isoformat()}"
            )
        quantity = _int(row.get("quantity", ""), f"{prefix}: quantity", errors)
        refund = _dec(row.get("refund_amount", ""), f"{prefix}: refund_amount", errors)
        ship = _dec(row.get("return_shipping", ""), f"{prefix}: return_shipping", errors)
        restock = _dec(row.get("restocking_fee", ""), f"{prefix}: restocking_fee", errors)
        resale = _dec(row.get("resale_value", ""), f"{prefix}: resale_value", errors)
        disposition = row.get("disposition", "")
        if disposition not in DISPOSITIONS:
            errors.append(f"{prefix}: disposition must be one of {', '.join(DISPOSITIONS)}, got {disposition!r}")
        if not received_text and disposition != "pending":
            errors.append(f"{prefix}: disposition {disposition!r} requires received_at")
        if (
            return_id
            and order_id
            and sku
            and requested is not None
            and quantity is not None
            and refund is not None
            and ship is not None
            and restock is not None
            and resale is not None
            and disposition in DISPOSITIONS
        ):
            record = ReturnRecord(
                return_id=return_id,
                order_id=order_id,
                sku=sku,
                reason=reason,
                requested_at=requested,
                received_at=received,
                quantity=quantity,
                refund_amount=refund,
                return_shipping=ship,
                restocking_fee=restock,
                resale_value=resale,
                disposition=disposition,
                row_number=index,
            )
            returns.append(record)
            if disposition in ("restock", "refurbish") and resale == 0:
                warnings.append(
                    f"{prefix}: return {return_id} is marked {disposition} with resale_value 0.00"
                )

    return Dataset(orders=orders, returns=returns, errors=errors, warnings=warnings)


def load_dataset(orders_path: Path, returns_path: Path, as_of: Optional[date] = None) -> Tuple[List[OrderLine], List[ReturnRecord]]:
    dataset = read_dataset(orders_path, returns_path, as_of=as_of)
    if dataset.errors:
        raise ValidationError(dataset.errors)
    return dataset.orders, dataset.returns


def _return_cost(record: ReturnRecord) -> Tuple[Decimal, Decimal, Decimal]:
    gross = record.refund_amount + record.return_shipping
    recovered = record.restocking_fee + record.resale_value
    return money(gross), money(recovered), money(gross - recovered)


def _top_reason(records: List[ReturnRecord]) -> str:
    if not records:
        return ""
    counts: Dict[str, int] = {}
    for record in records:
        counts[record.reason] = counts.get(record.reason, 0) + record.quantity
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[0][0]


def _sku_rows(orders: List[OrderLine], returns: List[ReturnRecord], config: Dict[str, float]) -> List[Dict[str, object]]:
    sku_totals: Dict[str, Dict[str, object]] = {}
    for line in orders:
        entry = sku_totals.get(line.sku)
        if entry is None:
            sku_totals[line.sku] = {
                "product_name": line.product_name,
                "units_sold": line.units_sold,
                "gross_revenue": line.gross_revenue,
            }
        else:
            if not entry["product_name"] and line.product_name:
                entry["product_name"] = line.product_name
            entry["units_sold"] = int(entry["units_sold"]) + line.units_sold
            entry["gross_revenue"] = money(Decimal(entry["gross_revenue"]) + line.gross_revenue)
    returns_by_sku: Dict[str, List[ReturnRecord]] = {}
    for record in returns:
        returns_by_sku.setdefault(record.sku, []).append(record)
    rows: List[Dict[str, object]] = []
    for sku in sorted(sku_totals):
        totals = sku_totals[sku]
        units_sold = int(totals["units_sold"])
        gross_revenue = Decimal(totals["gross_revenue"])
        items = returns_by_sku.get(sku, [])
        refunded = money(sum((r.refund_amount for r in items), Decimal("0")))
        shipping = money(sum((r.return_shipping for r in items), Decimal("0")))
        restocking = money(sum((r.restocking_fee for r in items), Decimal("0")))
        resale = money(sum((r.resale_value for r in items), Decimal("0")))
        recovered = money(restocking + resale)
        net_leak = money(refunded + shipping - recovered)
        returned_units = sum(r.quantity for r in items)
        rate = pct(Decimal(returned_units), Decimal(units_sold))
        leak_ratio = pct(net_leak, gross_revenue)
        flags: List[str] = []
        if rate >= Decimal(str(config["high_return_rate_pct"])):
            flags.append("high_return")
        if leak_ratio >= Decimal(str(config["high_leak_ratio_pct"])):
            flags.append("high_leak")
        rows.append(
            {
                "sku": sku,
                "product_name": str(totals["product_name"]),
                "units_sold": units_sold,
                "gross_revenue": float(gross_revenue),
                "returns": len(items),
                "returned_units": returned_units,
                "units_return_rate_pct": float(rate),
                "refunded_amount": float(refunded),
                "recovered_total": float(recovered),
                "net_margin_leak": float(net_leak),
                "leak_ratio_pct": float(leak_ratio),
                "top_reason": _top_reason(items),
                "flags": flags,
            }
        )
    rows.sort(key=lambda row: (-row["net_margin_leak"], row["sku"]))
    return rows


def analyze(orders: List[OrderLine], returns: List[ReturnRecord], as_of: date, config: Optional[Dict[str, float]] = None) -> Dict[str, object]:
    config = config or dict(DEFAULT_CONFIG)
    units_sold = sum(order.units_sold for order in orders)
    gross_revenue = money(sum((order.gross_revenue for order in orders), Decimal("0")))
    returned_units = sum(record.quantity for record in returns)
    refunded = money(sum((record.refund_amount for record in returns), Decimal("0")))
    shipping = money(sum((record.return_shipping for record in returns), Decimal("0")))
    restocking = money(sum((record.restocking_fee for record in returns), Decimal("0")))
    resale = money(sum((record.resale_value for record in returns), Decimal("0")))
    recovered = money(restocking + resale)
    gross_cost = money(refunded + shipping)
    net_leak = money(gross_cost - recovered)
    open_returns = [r for r in returns if r.received_at is None or r.disposition == "pending"]
    open_exposure = money(
        sum((r.refund_amount + r.return_shipping for r in open_returns), Decimal("0"))
    )
    sku_rows = _sku_rows(orders, returns, config)
    reason_rows: List[Dict[str, object]] = []
    reasons = sorted({r.reason for r in returns})
    for reason in reasons:
        items = [r for r in returns if r.reason == reason]
        gross, rec, net = Decimal("0"), Decimal("0"), Decimal("0")
        for item in items:
            g, v, n = _return_cost(item)
            gross += g
            rec += v
            net += n
        reason_rows.append(
            {
                "reason": reason,
                "returns": len(items),
                "returned_units": sum(item.quantity for item in items),
                "refunded_amount": float(money(sum((item.refund_amount for item in items), Decimal("0")))),
                "recovered_total": float(money(rec)),
                "net_margin_leak": float(money(net)),
            }
        )
    reason_rows.sort(key=lambda row: (-row["net_margin_leak"], row["reason"]))
    disposition_rows: List[Dict[str, object]] = []
    for disposition in DISPOSITIONS:
        items = [r for r in returns if r.disposition == disposition]
        if not items:
            continue
        net = sum((_return_cost(item)[2] for item in items), Decimal("0"))
        rec = sum((_return_cost(item)[1] for item in items), Decimal("0"))
        disposition_rows.append(
            {
                "disposition": disposition,
                "returns": len(items),
                "returned_units": sum(item.quantity for item in items),
                "recovered_total": float(money(rec)),
                "net_margin_leak": float(money(net)),
            }
        )
    disposition_rows.sort(key=lambda row: (-row["net_margin_leak"], row["disposition"]))
    return {
        "as_of": as_of.isoformat(),
        "metrics": {
            "order_lines": len(orders),
            "units_sold": units_sold,
            "gross_revenue": float(gross_revenue),
            "returns": len(returns),
            "returned_units": returned_units,
            "units_return_rate_pct": float(pct(Decimal(returned_units), Decimal(units_sold))),
            "refunded_amount": float(refunded),
            "revenue_return_rate_pct": float(pct(refunded, gross_revenue)),
            "return_shipping": float(shipping),
            "restocking_fees": float(restocking),
            "resale_recovered": float(resale),
            "recovered_total": float(recovered),
            "gross_return_cost": float(gross_cost),
            "net_margin_leak": float(net_leak),
            "recovery_rate_pct": float(pct(recovered, gross_cost)),
            "average_net_loss_per_return": float(money(net_leak / Decimal(len(returns)))) if returns else 0.0,
            "open_returns": len(open_returns),
            "open_refund_exposure": float(open_exposure),
            "high_return_skus": sum(1 for row in sku_rows if "high_return" in row["flags"]),
            "high_leak_skus": sum(1 for row in sku_rows if "high_leak" in row["flags"]),
        },
        "by_sku": sku_rows,
        "by_reason": reason_rows,
        "by_disposition": disposition_rows,
    }


def sku_rows(orders: List[OrderLine], returns: List[ReturnRecord], config: Optional[Dict[str, float]] = None) -> List[Dict[str, object]]:
    return _sku_rows(orders, returns, config or dict(DEFAULT_CONFIG))


def queue_rows(
    orders: List[OrderLine],
    returns: List[ReturnRecord],
    as_of: date,
    config: Optional[Dict[str, float]] = None,
) -> List[Dict[str, object]]:
    config = config or dict(DEFAULT_CONFIG)
    aging_days = int(config["aging_days"])
    order_by_id = {line.order_id: line for line in orders}
    rows: List[Dict[str, object]] = []
    for record in returns:
        if record.received_at is not None and record.disposition != "pending":
            continue
        days_open = (as_of - record.requested_at).days
        exposure = money(record.refund_amount + record.return_shipping)
        priority = money(exposure + Decimal(5 * days_open))
        if record.received_at is None:
            if days_open > aging_days:
                action = "chase_return"
                next_step = f"Contact customer and carrier: no receipt after {days_open} days (window {aging_days})"
            else:
                action = "await_return"
                next_step = f"Monitor return in transit: {days_open} of {aging_days} days elapsed"
        else:
            action = "assign_disposition"
            next_step = "Inspect the item and set restock, refurbish, liquidate or scrap with resale value"
        order = order_by_id.get(record.order_id)
        rows.append(
            {
                "return_id": record.return_id,
                "order_id": record.order_id,
                "sku": record.sku,
                "product_name": order.product_name if order else "",
                "reason": record.reason,
                "requested_at": record.requested_at.isoformat(),
                "received_at": record.received_at.isoformat() if record.received_at else None,
                "days_open": days_open,
                "exposure": float(exposure),
                "priority": float(priority),
                "action": action,
                "next_step": next_step,
            }
        )
    rows.sort(key=lambda row: (-row["priority"], row["return_id"]))
    return rows
