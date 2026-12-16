"""Core validation, margin math and audit logic for marginop."""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence

MONEY = Decimal("0.01")
PCT = Decimal("0.1")
VALID_STATUSES = {"active", "draft", "archived"}

FIELD_ALIASES = {
    "sku": "sku",
    "variant sku": "sku",
    "product_title": "product_title",
    "title": "product_title",
    "product title": "product_title",
    "variant_title": "variant_title",
    "variant title": "variant_title",
    "option1 value": "variant_title",
    "price": "price",
    "variant price": "price",
    "unit_cost": "unit_cost",
    "cost": "unit_cost",
    "cost per item": "unit_cost",
    "quantity": "quantity",
    "variant inventory qty": "quantity",
    "inventory qty": "quantity",
    "compare_at_price": "compare_at_price",
    "variant compare at price": "compare_at_price",
    "map_price": "map_price",
    "vendor": "vendor",
    "product_type": "product_type",
    "product type": "product_type",
    "type": "product_type",
    "status": "status",
}
REQUIRED_FIELDS = ("sku", "product_title", "price", "unit_cost", "quantity")
OPTIONAL_FIELDS = (
    "variant_title",
    "compare_at_price",
    "map_price",
    "vendor",
    "product_type",
    "status",
)


class ValidationError(Exception):
    """Raised when the input CSV or config cannot be audited."""

    def __init__(self, errors: Sequence[str]):
        super().__init__("; ".join(errors))
        self.errors = list(errors)


@dataclass(frozen=True)
class Config:
    min_margin_pct: Decimal = Decimal("30")
    low_stock_threshold: int = 5
    currency_symbol: str = "$"


@dataclass(frozen=True)
class SkuRow:
    line: int
    sku: str
    product_title: str
    variant_title: str
    price: Decimal
    unit_cost: Decimal
    quantity: int
    compare_at_price: Optional[Decimal] = None
    map_price: Optional[Decimal] = None
    vendor: str = ""
    product_type: str = ""
    status: str = "active"


def money(value: Decimal) -> Decimal:
    rounded = value.quantize(MONEY, rounding=ROUND_HALF_UP)
    return abs(rounded) if rounded == 0 else rounded


def pct(value: Decimal) -> Decimal:
    return value.quantize(PCT, rounding=ROUND_HALF_UP)


def format_money(value: Decimal, symbol: str = "$") -> str:
    rounded = money(value)
    sign = "-" if rounded < 0 else ""
    whole, cents = f"{abs(rounded):.2f}".split(".")
    return f"{sign}{symbol}{int(whole):,}.{cents}"


def format_pct(value: Optional[Decimal]) -> str:
    if value is None:
        return "n/a"
    return f"{pct(value):.1f}%"


def _parse_decimal(raw: Any, field: str, line: int, *, required: bool) -> Optional[Decimal]:
    text = "" if raw is None else str(raw).strip()
    if not text:
        if required:
            raise ValueError(f"line {line}: {field} is required")
        return None
    cleaned = text.replace("$", "").replace(",", "").strip()
    try:
        value = Decimal(cleaned)
    except InvalidOperation as exc:
        raise ValueError(f"line {line}: {field} must be a number, got {text!r}") from exc
    if not value.is_finite():
        raise ValueError(f"line {line}: {field} must be a finite number")
    if value < 0:
        raise ValueError(f"line {line}: {field} must be 0 or more, got {text!r}")
    return value


def _parse_quantity(raw: Any, line: int) -> int:
    text = "" if raw is None else str(raw).strip()
    if not text:
        raise ValueError(f"line {line}: quantity is required")
    try:
        value = Decimal(text)
    except InvalidOperation as exc:
        raise ValueError(f"line {line}: quantity must be a whole number, got {text!r}") from exc
    if not value.is_finite() or value != value.to_integral_value() or value < 0:
        raise ValueError(f"line {line}: quantity must be a whole number 0 or more, got {text!r}")
    return int(value)


def _normalize_header(name: str) -> str:
    return " ".join(name.strip().lower().split())


def _header_map(fieldnames: Optional[Sequence[str]]) -> tuple[Dict[str, str], List[str]]:
    if not fieldnames:
        return {}, ["CSV has no header row"]
    mapping: Dict[str, str] = {}
    for original in fieldnames:
        canonical = FIELD_ALIASES.get(_normalize_header(original))
        if canonical and canonical not in mapping:
            mapping[canonical] = original
    errors = [f"missing required column: {field}" for field in REQUIRED_FIELDS if field not in mapping]
    return mapping, errors


def load_config(path: Optional[Path] = None) -> Config:
    if path is None:
        return Config()
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValidationError([f"config not found: {path}"]) from exc
    except json.JSONDecodeError as exc:
        raise ValidationError([f"config is not valid JSON: {exc.msg} at line {exc.lineno}"]) from exc
    if not isinstance(raw, dict):
        raise ValidationError(["config must be a JSON object"])
    allowed = {"min_margin_pct", "low_stock_threshold", "currency_symbol"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValidationError([f"unknown config key: {key}" for key in unknown])
    try:
        min_margin = Decimal(str(raw.get("min_margin_pct", "30")))
    except InvalidOperation as exc:
        raise ValidationError(["min_margin_pct must be a number"]) from exc
    if not min_margin.is_finite() or min_margin < 0 or min_margin >= 100:
        raise ValidationError(["min_margin_pct must be between 0 and 99.9"])
    low_stock = raw.get("low_stock_threshold", 5)
    if isinstance(low_stock, bool) or not isinstance(low_stock, int) or low_stock < 0:
        raise ValidationError(["low_stock_threshold must be a whole number 0 or more"])
    symbol = raw.get("currency_symbol", "$")
    if not isinstance(symbol, str) or not 1 <= len(symbol) <= 3:
        raise ValidationError(["currency_symbol must be a short text symbol"])
    return Config(min_margin_pct=min_margin, low_stock_threshold=low_stock, currency_symbol=symbol)


def read_skus(path: Path, *, config: Optional[Config] = None) -> List[SkuRow]:
    path = Path(path)
    try:
        handle = path.open("r", encoding="utf-8-sig", newline="")
    except FileNotFoundError as exc:
        raise ValidationError([f"file not found: {path}"]) from exc
    with handle:
        reader = csv.DictReader(handle)
        mapping, errors = _header_map(reader.fieldnames)
        if errors:
            raise ValidationError(errors)
        rows: List[SkuRow] = []
        seen: Dict[str, int] = {}
        for index, raw in enumerate(reader, start=2):
            if not any((value or "").strip() for value in raw.values() if isinstance(value, str)):
                continue
            try:
                sku = (raw.get(mapping["sku"], "") or "").strip()
                if not sku:
                    raise ValueError(f"line {index}: sku is required")
                product_title = (raw.get(mapping["product_title"], "") or "").strip()
                if not product_title:
                    raise ValueError(f"line {index}: product_title is required")
                price = _parse_decimal(raw.get(mapping["price"]), "price", index, required=True)
                unit_cost = _parse_decimal(raw.get(mapping["unit_cost"]), "unit_cost", index, required=True)
                quantity = _parse_quantity(raw.get(mapping["quantity"]), index)
                variant_title = (raw.get(mapping.get("variant_title", ""), "") or "").strip()
                compare_at = _parse_decimal(
                    raw.get(mapping.get("compare_at_price", "")),
                    "compare_at_price",
                    index,
                    required=False,
                )
                map_price = _parse_decimal(
                    raw.get(mapping.get("map_price", "")),
                    "map_price",
                    index,
                    required=False,
                )
                status = (raw.get(mapping.get("status", ""), "") or "active").strip().lower() or "active"
                if status not in VALID_STATUSES:
                    raise ValueError(
                        f"line {index}: status must be active, draft or archived, got {status!r}"
                    )
                assert price is not None and unit_cost is not None
                key = sku.casefold()
                if key in seen:
                    raise ValueError(f"line {index}: duplicate sku {sku!r} (first seen on line {seen[key]})")
                seen[key] = index
                if quantity == 0 and price == 0 and unit_cost == 0:
                    pass
                rows.append(
                    SkuRow(
                        line=index,
                        sku=sku,
                        product_title=product_title,
                        variant_title=variant_title,
                        price=price,
                        unit_cost=unit_cost,
                        quantity=quantity,
                        compare_at_price=compare_at,
                        map_price=map_price,
                        vendor=(raw.get(mapping.get("vendor", ""), "") or "").strip(),
                        product_type=(raw.get(mapping.get("product_type", ""), "") or "").strip(),
                        status=status,
                    )
                )
            except ValueError as exc:
                errors.append(str(exc))
        if not rows and not errors:
            errors.append("CSV has no SKU rows")
        if errors:
            raise ValidationError(errors)
    return rows


def _price_to_target(row: SkuRow, config: Config) -> Optional[Decimal]:
    if config.min_margin_pct >= 100:
        return None
    return row.unit_cost / (Decimal("1") - config.min_margin_pct / Decimal("100"))


def sku_metrics(row: SkuRow, config: Config) -> Dict[str, Any]:
    margin = row.price - row.unit_cost
    margin_pct_raw = None if row.price <= 0 else margin / row.price * Decimal("100")
    markup_pct_raw = None if row.unit_cost <= 0 else margin / row.unit_cost * Decimal("100")
    margin_pct = None if margin_pct_raw is None else pct(margin_pct_raw)
    markup_pct = None if markup_pct_raw is None else pct(markup_pct_raw)
    retail_value = money(row.price * row.quantity)
    inventory_cost = money(row.unit_cost * row.quantity)
    margin_value = money(margin * row.quantity)
    below_map = row.map_price is not None and row.price < row.map_price
    target_price = _price_to_target(row, config)
    if target_price is None:
        price_to_target = None
        target_gap = Decimal("0")
    else:
        price_to_target = money(max(target_price, row.unit_cost))
        target_gap = max(Decimal("0"), target_price - row.price)
    potential_gain = money(target_gap * row.quantity)

    if row.price <= 0:
        flag = "zero_price"
        action = "Set a price or exclude this free SKU from margin targets"
    elif margin < 0:
        flag = "negative_margin"
        action = f"Reprice or cut cost: loses {format_money(-money(margin), config.currency_symbol)} per sale"
    elif margin_pct_raw is not None and margin_pct_raw < config.min_margin_pct:
        flag = "below_target_margin"
        cost_cut = max(
            Decimal("0"),
            row.unit_cost - row.price * (Decimal("1") - config.min_margin_pct / Decimal("100")),
        )
        action = (
            f"Reach {format_money(price_to_target, config.currency_symbol)} or cut cost "
            f"{format_money(cost_cut, config.currency_symbol)}"
        )
    elif below_map:
        flag = "below_map"
        action = (
            f"Raise to MAP floor {format_money(row.map_price or Decimal('0'), config.currency_symbol)} "
            f"(short {format_money((row.map_price or Decimal('0')) - row.price, config.currency_symbol)})"
        )
    elif row.quantity == 0:
        flag = "out_of_stock"
        action = "Restock or archive; no units available to sell"
    elif row.quantity <= config.low_stock_threshold:
        flag = "low_stock"
        action = f"Low stock: {row.quantity} left, threshold {config.low_stock_threshold}"
    else:
        flag = "ok"
        action = "Hold"

    return {
        "sku": row.sku,
        "product_title": row.product_title,
        "variant_title": row.variant_title,
        "vendor": row.vendor,
        "product_type": row.product_type,
        "status": row.status,
        "price": money(row.price),
        "unit_cost": money(row.unit_cost),
        "quantity": row.quantity,
        "gross_margin_usd": money(margin),
        "gross_margin_pct": margin_pct,
        "markup_pct": markup_pct,
        "retail_value_usd": retail_value,
        "inventory_cost_usd": inventory_cost,
        "margin_value_usd": margin_value,
        "below_map": below_map,
        "map_price": None if row.map_price is None else money(row.map_price),
        "price_to_target_usd": price_to_target,
        "potential_margin_gain_usd": potential_gain,
        "flag": flag,
        "action": action,
    }


def analyze(rows: Iterable[SkuRow], config: Config, *, top: int = 10) -> Dict[str, Any]:
    ordered = list(rows)
    metrics = [sku_metrics(row, config) for row in ordered]
    total_units = sum(item["quantity"] for item in metrics)
    retail_value = money(sum((item["retail_value_usd"] for item in metrics), Decimal("0")))
    inventory_cost = money(sum((item["inventory_cost_usd"] for item in metrics), Decimal("0")))
    gross_margin_value = money(retail_value - inventory_cost)
    blended_margin_pct = None if retail_value <= 0 else gross_margin_value / retail_value * Decimal("100")
    potential_gain = money(sum((item["potential_margin_gain_usd"] for item in metrics), Decimal("0")))
    flagged = [item for item in metrics if item["flag"] != "ok"]
    flagged.sort(
        key=lambda item: (
            item["gross_margin_pct"] is None,
            item["gross_margin_pct"] if item["gross_margin_pct"] is not None else Decimal("-999"),
            item["sku"],
        )
    )
    counts: Dict[str, int] = {}
    for item in metrics:
        counts[item["flag"]] = counts.get(item["flag"], 0) + 1
    summary = {
        "total_skus": len(metrics),
        "active_skus": sum(1 for row in ordered if row.status == "active"),
        "draft_skus": sum(1 for row in ordered if row.status == "draft"),
        "archived_skus": sum(1 for row in ordered if row.status == "archived"),
        "total_units": total_units,
        "retail_value_usd": retail_value,
        "inventory_cost_usd": inventory_cost,
        "gross_margin_value_usd": gross_margin_value,
        "blended_margin_pct": blended_margin_pct,
        "negative_margin_skus": counts.get("negative_margin", 0),
        "below_target_skus": counts.get("below_target_margin", 0),
        "below_map_skus": sum(1 for item in metrics if item["below_map"]),
        "out_of_stock_skus": counts.get("out_of_stock", 0),
        "low_stock_skus": counts.get("low_stock", 0),
        "zero_price_skus": counts.get("zero_price", 0),
        "flagged_skus": len(flagged),
        "potential_margin_gain_usd": potential_gain,
        "target_margin_pct": config.min_margin_pct,
        "low_stock_threshold": config.low_stock_threshold,
    }
    return {
        "config": {
            "min_margin_pct": config.min_margin_pct,
            "low_stock_threshold": config.low_stock_threshold,
            "currency_symbol": config.currency_symbol,
        },
        "metrics": summary,
        "flagged_skus": flagged[:top] if top > 0 else flagged,
        "skus": metrics,
    }


def filter_flagged(
    metrics: Sequence[Dict[str, Any]],
    *,
    below_margin: bool = False,
    below_map: bool = False,
    out_of_stock: bool = False,
    low_stock: bool = False,
) -> List[Dict[str, Any]]:
    if not any((below_margin, below_map, out_of_stock, low_stock)):
        return list(metrics)
    out = []
    for item in metrics:
        if below_margin and item["flag"] not in {"zero_price", "negative_margin", "below_target_margin"}:
            continue
        if below_map and not item["below_map"]:
            continue
        if out_of_stock and item["quantity"] != 0:
            continue
        if low_stock and item["flag"] != "low_stock":
            continue
        out.append(item)
    return out
