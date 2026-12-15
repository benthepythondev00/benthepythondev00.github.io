#!/usr/bin/env python3
"""ugc-rate-ops: local UGC sponsorship rate-card quote, campaign audit and ROI CLI.

Standard library only. Reads local files or stdin and never calls the network.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

VERSION = "1.0.0"
PACK_URL = "https://benthepythondev.gumroad.com/l/scekld"

DELIVERABLE_MULTIPLIERS = {
    "video": Decimal("1.00"),
    "story": Decimal("0.25"),
    "photo": Decimal("0.40"),
    "carousel": Decimal("0.60"),
    "blog": Decimal("0.80"),
}
DELIVERABLE_ALIASES = {
    "reel": "video",
    "reels": "video",
    "tiktok": "video",
    "short": "video",
    "shorts": "video",
    "ugc_video": "video",
    "image": "photo",
    "images": "photo",
    "flat_lay": "photo",
    "stories": "story",
    "post": "photo",
}

STATUS_ALIASES = {
    "quoted": "quoted", "quote": "quoted", "prospecting": "quoted", "lead": "quoted",
    "pitch": "quoted", "pitched": "quoted", "pending": "quoted", "draft": "quoted", "new": "quoted",
    "negotiating": "negotiating", "negotiation": "negotiating", "in_talks": "negotiating",
    "talks": "negotiating", "review": "negotiating",
    "contracted": "contracted", "confirmed": "contracted", "approved": "contracted",
    "signed": "contracted", "booked": "contracted", "accepted": "contracted",
    "in_production": "in_production", "production": "in_production", "filming": "in_production",
    "editing": "in_production", "in_progress": "in_production", "working": "in_production",
    "delivered": "delivered", "submitted": "delivered", "sent": "delivered",
    "awaiting_approval": "delivered",
    "posted": "posted", "live": "posted", "published": "posted", "went_live": "posted",
    "paid": "paid", "completed": "paid", "closed": "paid", "settled": "paid",
    "declined": "declined", "rejected": "declined", "passed": "declined", "lost": "declined",
    "canceled": "canceled", "cancelled": "canceled", "withdrawn": "canceled",
    "terminated": "canceled",
}
UNBILLED_STATUSES = {"declined", "canceled"}

FIELD_ALIASES = {
    "campaign_id": ["campaign_id", "id", "deal_id", "order_id"],
    "creator_name": ["creator_name", "entity_name", "creator", "name", "handle", "creator_handle"],
    "platform": ["platform", "channel", "network"],
    "deliverable": ["deliverable", "deliverable_type", "format", "content_type"],
    "followers": ["followers", "follower_count", "audience_size"],
    "avg_views": ["avg_views", "average_views", "views", "avg_view_count"],
    "engagement_rate": ["engagement_rate", "er", "engagement"],
    "fee": ["fee", "quoted_fee", "rate", "metric_value", "amount", "price"],
    "currency": ["currency", "curr"],
    "status": ["status", "stage", "deliverable_status", "state"],
    "due_date": ["due_date", "due", "deadline", "captured_at", "date", "post_date"],
    "paid_amount": ["paid_amount", "paid", "amount_paid", "invoice_paid"],
}

CURRENCY_RE = re.compile(r"^[A-Z]{3}$")


def money(value: Decimal) -> str:
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def dec(value) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def parse_decimal(raw):
    if raw is None:
        return None
    text = str(raw).strip().replace(",", "")
    if not text:
        return None
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    if not value.is_finite():
        return None
    return value


def parse_int(raw):
    value = parse_decimal(raw)
    if value is None:
        return None
    if value != value.to_integral_value():
        return None
    return int(value)


def normalize_header(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(name).strip().lower()).strip("_")


def build_header_map(headers):
    mapping = {}
    for canonical, aliases in FIELD_ALIASES.items():
        for header in headers:
            if normalize_header(header) in aliases:
                mapping[canonical] = header
                break
    return mapping


def normalize_date(raw):
    text = str(raw or "").strip()
    if not text:
        return None
    candidate = text[:-1] + "+00:00" if text.endswith(("Z", "z")) else text
    try:
        if len(candidate) == 10 and re.match(r"^\d{4}-\d{2}-\d{2}$", candidate):
            datetime.strptime(candidate, "%Y-%m-%d")
            return candidate
        parsed = datetime.fromisoformat(candidate)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    parsed = parsed.astimezone(timezone.utc)
    return parsed.strftime("%Y-%m-%dT%H:%M:%SZ")


def load_rows(path: str):
    if path == "-":
        text = sys.stdin.read()
        name = "stdin"
    else:
        file_path = Path(path)
        text = file_path.read_text(encoding="utf-8")
        name = file_path.name
    stripped = text.lstrip()
    if stripped.startswith("[") or stripped.startswith("{"):
        data = json.loads(text)
        if isinstance(data, dict):
            for key in ("rows", "campaigns", "items", "data"):
                if isinstance(data.get(key), list):
                    data = data[key]
                    break
            else:
                raise SystemExit("JSON input must be a list or an object with rows, campaigns, items or data")
        if not isinstance(data, list):
            raise SystemExit("JSON input must contain a list of objects")
        return data, name
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        raise SystemExit("CSV input has no header row")
    return list(reader), name


def parse_deliverables(specs):
    items = []
    for spec in specs or ["video=1"]:
        if "=" in spec:
            name, qty_raw = spec.split("=", 1)
            qty = parse_int(qty_raw)
            if qty is None or qty < 1:
                raise SystemExit(f"deliverable quantity must be a positive integer: {spec}")
        else:
            name, qty = spec, 1
        key = normalize_header(name)
        key = DELIVERABLE_ALIASES.get(key, key)
        if key not in DELIVERABLE_MULTIPLIERS:
            allowed = ", ".join(sorted(DELIVERABLE_MULTIPLIERS))
            raise SystemExit(f"unknown deliverable type {name!r}; use one of: {allowed}")
        items.append((key, qty))
    return items


def cmd_quote(args):
    deliverables = parse_deliverables(args.deliverable)
    base_fee = dec(args.base_fee) if args.base_fee is not None else None
    derived = base_fee is None
    if derived:
        avg_views = parse_int(args.avg_views) if args.avg_views is not None else 10000
        if avg_views is None or avg_views < 0:
            raise SystemExit("--avg-views must be a non-negative integer")
        cpm = parse_decimal(args.cpm)
        if cpm is None or cpm < 0:
            raise SystemExit("--cpm must be a non-negative number")
        base_fee = dec(Decimal(avg_views) / Decimal(1000) * cpm)
    elif base_fee < 0:
        raise SystemExit("--base-fee must be non-negative")

    usage_days = max(0, args.usage_days)
    exclusivity_days = max(0, args.exclusivity_days)
    deposit_pct = parse_decimal(args.deposit_pct)
    discount_pct = parse_decimal(args.discount_pct)
    markup_pct = parse_decimal(args.agency_markup_pct)
    for label, pct in (("--deposit-pct", deposit_pct), ("--discount-pct", discount_pct), ("--agency-markup-pct", markup_pct)):
        if pct is None or pct < 0 or pct > 100:
            raise SystemExit(f"{label} must be between 0 and 100")

    deliverable_rows = []
    deliverables_total = Decimal("0.00")
    for name, qty in deliverables:
        multiplier = DELIVERABLE_MULTIPLIERS[name]
        amount = dec(base_fee * multiplier * Decimal(qty))
        deliverables_total += amount
        deliverable_rows.append({
            "type": name,
            "quantity": qty,
            "multiplier": money(multiplier),
            "amount": money(amount),
        })
    deliverables_total = dec(deliverables_total)

    usage_blocks = (usage_days + 29) // 30 if usage_days else 0
    usage_rate = min(Decimal("1.00"), Decimal("0.25") * Decimal(usage_blocks))
    usage_fee = dec(deliverables_total * usage_rate)

    exclusivity_blocks = (exclusivity_days + 29) // 30 if exclusivity_days else 0
    exclusivity_rate = min(Decimal("1.00"), Decimal("0.25") * Decimal(exclusivity_blocks))
    exclusivity_fee = dec(deliverables_total * exclusivity_rate)

    subtotal = dec(deliverables_total + usage_fee + exclusivity_fee)
    rush_fee = dec(subtotal * Decimal("0.20")) if args.rush else Decimal("0.00")
    discount_amount = dec(subtotal * discount_pct / Decimal(100))
    after_discount = dec(subtotal + rush_fee - discount_amount)
    markup_amount = dec(after_discount * markup_pct / Decimal(100))
    total = dec(after_discount + markup_amount)
    deposit_due = dec(total * deposit_pct / Decimal(100))
    balance_due = dec(total - deposit_due)

    result = {
        "generated_by": f"ugc-rate-ops {VERSION}",
        "currency": args.currency.upper(),
        "base_fee": money(base_fee),
        "base_fee_source": "avg_views_x_cpm" if derived else "explicit",
        "avg_views": (parse_int(args.avg_views) if args.avg_views is not None else 10000) if derived else None,
        "cpm": money(parse_decimal(args.cpm) if args.cpm is not None else Decimal("25")) if derived else None,
        "deliverables": deliverable_rows,
        "deliverables_total": money(deliverables_total),
        "usage_days": usage_days,
        "usage_blocks": usage_blocks,
        "usage_rate": money(usage_rate * 100),
        "usage_fee": money(usage_fee),
        "exclusivity_days": exclusivity_days,
        "exclusivity_blocks": exclusivity_blocks,
        "exclusivity_rate": money(exclusivity_rate * 100),
        "exclusivity_fee": money(exclusivity_fee),
        "subtotal": money(subtotal),
        "rush_fee": money(rush_fee),
        "discount_pct": money(discount_pct),
        "discount_amount": money(discount_amount),
        "agency_markup_pct": money(markup_pct),
        "agency_markup": money(markup_amount),
        "total": money(total),
        "deposit_pct": money(deposit_pct),
        "deposit_due": money(deposit_due),
        "balance_due": money(balance_due),
    }

    if args.out:
        out_dir = Path(args.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "quote.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        lines = [
            f"# UGC sponsorship quote ({result['currency']})",
            "",
            f"Base video fee: {result['base_fee']} {result['currency']}"
            + (f" ({result['avg_views']} avg views at {result['cpm']} CPM)" if derived else ""),
            "",
            "| Line | Quantity | Rate / multiplier | Amount |",
            "| --- | ---: | --- | ---: |",
        ]
        for row in deliverable_rows:
            lines.append(f"| {row['type']} | {row['quantity']} | x{row['multiplier']} | {row['amount']} |")
        if usage_fee:
            lines.append(f"| Paid usage ({usage_days} days) | {usage_blocks} x 30 days | {result['usage_rate']}% of deliverables | {result['usage_fee']} |")
        if exclusivity_fee:
            lines.append(f"| Exclusivity ({exclusivity_days} days) | {exclusivity_blocks} x 30 days | {result['exclusivity_rate']}% of deliverables | {result['exclusivity_fee']} |")
        if rush_fee:
            lines.append(f"| Rush delivery | 1 | 20% of subtotal | {result['rush_fee']} |")
        if discount_amount:
            lines.append(f"| Volume discount | 1 | -{result['discount_pct']}% of subtotal | -{result['discount_amount']} |")
        if markup_amount:
            lines.append(f"| Agency markup | 1 | {result['agency_markup_pct']}% | {result['agency_markup']} |")
        lines += [
            "",
            f"Subtotal: {result['subtotal']} {result['currency']}",
            f"Total: {result['total']} {result['currency']}",
            f"Deposit due ({result['deposit_pct']}%): {result['deposit_due']} {result['currency']}",
            f"Balance due on delivery: {result['balance_due']} {result['currency']}",
            "",
            "Usage and exclusivity are priced per started 30-day block. Organic use on the brand's own channels is included in the deliverables.",
            "",
        ]
        (out_dir / "rate-card.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(result, sort_keys=True))
    return 0


def normalize_record(row, header_map, row_number):
    warnings = []
    raw = lambda key: row.get(header_map[key], "") if key in header_map else ""

    campaign_id = str(raw("campaign_id") or "").strip()
    if not campaign_id:
        campaign_id = f"ROW-{row_number:04d}"

    creator_name = str(raw("creator_name") or "").strip()
    if not creator_name:
        warnings.append({"row": row_number, "code": "missing_creator"})

    platform = str(raw("platform") or "").strip().lower() or "unspecified"
    deliverable = str(raw("deliverable") or "").strip().lower() or "video"

    followers = None
    if str(raw("followers") or "").strip():
        followers = parse_int(raw("followers"))
        if followers is None or followers < 0:
            warnings.append({"row": row_number, "code": "invalid_followers"})
            followers = None

    avg_views = None
    if str(raw("avg_views") or "").strip():
        avg_views = parse_int(raw("avg_views"))
        if avg_views is None or avg_views < 0:
            warnings.append({"row": row_number, "code": "invalid_views"})
            avg_views = None

    engagement_rate = None
    if str(raw("engagement_rate") or "").strip():
        er = parse_decimal(raw("engagement_rate"))
        if er is None or er < 0 or er > 100:
            warnings.append({"row": row_number, "code": "invalid_engagement_rate"})
        else:
            engagement_rate = money(er)

    fee = None
    fee_raw = str(raw("fee") or "").strip()
    if not fee_raw:
        warnings.append({"row": row_number, "code": "missing_fee"})
    else:
        parsed_fee = parse_decimal(fee_raw)
        if parsed_fee is None or parsed_fee < 0:
            warnings.append({"row": row_number, "code": "invalid_fee"})
        else:
            fee = dec(parsed_fee)

    currency_raw = str(raw("currency") or "").strip().upper() or "USD"
    if not CURRENCY_RE.match(currency_raw):
        warnings.append({"row": row_number, "code": "invalid_currency"})
    currency = currency_raw

    status_raw = str(raw("status") or "").strip()
    status_key = normalize_header(status_raw) if status_raw else "quoted"
    status = STATUS_ALIASES.get(status_key, "unknown")
    if status == "unknown":
        warnings.append({"row": row_number, "code": "unknown_status"})

    due_raw = str(raw("due_date") or "").strip()
    due_date = normalize_date(due_raw) if due_raw else None
    if due_raw and due_date is None:
        warnings.append({"row": row_number, "code": "invalid_due_date"})

    paid_amount = None
    paid_raw = str(raw("paid_amount") or "").strip()
    if paid_raw:
        parsed_paid = parse_decimal(paid_raw)
        if parsed_paid is None or parsed_paid < 0:
            warnings.append({"row": row_number, "code": "invalid_paid"})
        else:
            paid_amount = dec(parsed_paid)

    if fee is not None and paid_amount is not None and paid_amount > fee:
        warnings.append({"row": row_number, "code": "paid_exceeds_fee"})

    cpm = None
    if fee is not None and avg_views:
        cpm = money(fee / (Decimal(avg_views) / Decimal(1000)))

    record = {
        "campaign_id": campaign_id,
        "creator_name": creator_name or None,
        "platform": platform,
        "deliverable": deliverable,
        "followers": followers,
        "avg_views": avg_views,
        "engagement_rate": engagement_rate,
        "fee": money(fee) if fee is not None else None,
        "currency": currency,
        "status": status,
        "status_raw": status_raw or None,
        "due_date": due_date,
        "paid_amount": money(paid_amount) if paid_amount is not None else None,
        "fee_per_1k_views": cpm,
    }
    return record, warnings


def cmd_audit(args):
    rows, _ = load_rows(args.input)
    header_map = build_header_map(list(rows[0].keys())) if rows else {}
    accepted = []
    duplicates = []
    warnings = []
    seen_ids = {}
    seen_composite = {}

    for index, row in enumerate(rows, start=1):
        record, row_warnings = normalize_record(row, header_map, index)
        warnings.extend(row_warnings)
        key_id = record["campaign_id"].lower()
        composite = (
            (record["creator_name"] or "").lower(),
            record["platform"],
            record["deliverable"],
            record["due_date"] or "",
        )
        duplicate_of = seen_ids.get(key_id) if not record["campaign_id"].startswith("ROW-") else None
        reason = "campaign_id"
        if duplicate_of is None:
            duplicate_of = seen_composite.get(composite)
            reason = "creator_platform_deliverable_due"
        if duplicate_of is not None:
            duplicates.append({
                "row": index,
                "campaign_id": record["campaign_id"],
                "duplicate_of": duplicate_of,
                "reason": reason,
                "creator_name": record["creator_name"],
                "platform": record["platform"],
            })
            continue
        if not record["campaign_id"].startswith("ROW-"):
            seen_ids.setdefault(key_id, record["campaign_id"])
        seen_composite.setdefault(composite, record["campaign_id"])
        accepted.append(record)

    status_counts = {}
    platform_counts = {}
    currency_counts = {}
    currency_totals = {}

    for record in accepted:
        status_counts[record["status"]] = status_counts.get(record["status"], 0) + 1
        platform_counts[record["platform"]] = platform_counts.get(record["platform"], 0) + 1
        currency = record["currency"]
        currency_counts[currency] = currency_counts.get(currency, 0) + 1
        bucket = currency_totals.setdefault(currency, {"fee_total": Decimal("0.00"), "paid_total": Decimal("0.00"), "outstanding_total": Decimal("0.00")})
        if record["fee"] is not None:
            fee = dec(record["fee"])
            paid = dec(record["paid_amount"]) if record["paid_amount"] is not None else Decimal("0.00")
            bucket["fee_total"] += fee
            bucket["paid_total"] += paid
            if record["status"] not in UNBILLED_STATUSES:
                bucket["outstanding_total"] += fee - paid

    currency_totals_out = {
        code: {k: money(v) for k, v in totals.items()}
        for code, totals in sorted(currency_totals.items())
    }
    warning_counts = {}
    for warning in warnings:
        warning_counts[warning["code"]] = warning_counts.get(warning["code"], 0) + 1

    report = {
        "generated_by": f"ugc-rate-ops {VERSION}",
        "rows_read": len(rows),
        "accepted": len(accepted),
        "duplicates": len(duplicates),
        "warnings_count": len(warnings),
        "status_counts": dict(sorted(status_counts.items())),
        "platform_counts": dict(sorted(platform_counts.items())),
        "currency_counts": dict(sorted(currency_counts.items())),
        "currency_totals": currency_totals_out,
        "warning_counts": dict(sorted(warning_counts.items())),
        "warnings": warnings,
    }

    if args.out:
        out_dir = Path(args.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        lines = []
        for record in accepted:
            normalized = dict(record)
            for key in ("followers", "avg_views", "engagement_rate", "fee", "paid_amount", "fee_per_1k_views"):
                if normalized[key] is None:
                    normalized[key] = None
            lines.append(json.dumps(normalized, sort_keys=True))
        (out_dir / "campaigns.jsonl").write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")

        notion_path = out_dir / "notion.csv"
        with notion_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(["Campaign ID", "Creator", "Platform", "Deliverable", "Fee", "Currency", "Status", "Due Date", "Paid Amount", "Fee per 1k views"])
            for record in accepted:
                writer.writerow([
                    record["campaign_id"], record["creator_name"] or "", record["platform"], record["deliverable"],
                    record["fee"] or "", record["currency"], record["status"], record["due_date"] or "",
                    record["paid_amount"] or "", record["fee_per_1k_views"] or "",
                ])

        duplicates_path = out_dir / "duplicates.csv"
        with duplicates_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(["row", "campaign_id", "duplicate_of", "reason", "creator_name", "platform"])
            for item in duplicates:
                writer.writerow([item["row"], item["campaign_id"], item["duplicate_of"], item["reason"], item["creator_name"] or "", item["platform"]])

        (out_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    summary = {
        "accepted": len(accepted),
        "duplicates": len(duplicates),
        "out": str(args.out) if args.out else None,
        "rows_read": len(rows),
        "warnings_count": len(warnings),
    }
    if not args.out:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(json.dumps(summary, sort_keys=True))
    if args.strict and (warnings or duplicates):
        return 1
    return 0


def cmd_roi(args):
    spend = parse_decimal(args.spend)
    revenue = parse_decimal(args.revenue)
    margin = parse_decimal(args.margin)
    if spend is None or spend <= 0:
        raise SystemExit("--spend must be a positive number")
    if revenue is None or revenue < 0:
        raise SystemExit("--revenue must be a non-negative number")
    if margin is None or margin < 0 or margin > 1:
        raise SystemExit("--margin must be between 0 and 1 (for example 0.6 for 60%)")
    spend = dec(spend)
    revenue = dec(revenue)
    gross_profit = dec(revenue * margin)
    net_profit = dec(gross_profit - spend)
    roas = dec(revenue / spend)
    roi_pct = dec(net_profit / spend * Decimal(100))
    breakeven_revenue = dec(spend / margin) if margin > 0 else None

    views = None
    cpm = None
    if args.views is not None:
        views = parse_int(args.views)
        if views is None or views < 0:
            raise SystemExit("--views must be a non-negative integer")
        if views > 0:
            cpm = dec(spend / (Decimal(views) / Decimal(1000)))

    conversions = None
    cpa = None
    if args.conversions is not None:
        conversions = parse_int(args.conversions)
        if conversions is None or conversions < 0:
            raise SystemExit("--conversions must be a non-negative integer")
        if conversions > 0:
            cpa = dec(spend / Decimal(conversions))

    result = {
        "generated_by": f"ugc-rate-ops {VERSION}",
        "currency": args.currency.upper(),
        "spend": money(spend),
        "revenue": money(revenue),
        "margin": str(margin.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
        "gross_profit": money(gross_profit),
        "net_profit": money(net_profit),
        "roas": money(roas),
        "roi_pct": money(roi_pct),
        "breakeven_revenue": money(breakeven_revenue) if breakeven_revenue is not None else None,
        "views": views,
        "cpm": money(cpm) if cpm is not None else None,
        "conversions": conversions,
        "cpa": money(cpa) if cpa is not None else None,
    }

    if args.out:
        out_dir = Path(args.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "roi.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        markdown = [
            f"# UGC campaign ROI ({result['currency']})",
            "",
            f"- Spend: {result['spend']}",
            f"- Revenue: {result['revenue']}",
            f"- Contribution margin: {result['margin']}",
            f"- Gross profit: {result['gross_profit']}",
            f"- Net profit after spend: {result['net_profit']}",
            f"- ROAS: {result['roas']}x",
            f"- ROI: {result['roi_pct']}%",
            f"- Break-even revenue: {result['breakeven_revenue']}",
            f"- CPM: {result['cpm']}" if cpm is not None else "- CPM: not calculated (pass --views)",
            f"- CPA: {result['cpa']}" if cpa is not None else "- CPA: not calculated (pass --conversions)",
            "",
        ]
        (out_dir / "roi.md").write_text("\n".join(markdown), encoding="utf-8")
    print(json.dumps(result, sort_keys=True))
    return 0


def cmd_payback(args):
    hours = parse_decimal(args.hours_saved_weekly)
    rate = parse_decimal(args.hourly_rate)
    saas = parse_decimal(args.saas_monthly)
    pack = parse_decimal(args.pack_price)
    for label, value in (("--hours-saved-weekly", hours), ("--hourly-rate", rate), ("--saas-monthly", saas), ("--pack-price", pack)):
        if value is None or value < 0:
            raise SystemExit(f"{label} must be a non-negative number")
    hours = max(Decimal("0.5"), hours)
    rate = max(Decimal("10"), rate)
    saas = max(Decimal("0"), saas)
    pack = max(Decimal("0"), pack)
    weekly_time_value = hours * rate
    monthly_time_value = weekly_time_value * Decimal("4.33")
    monthly_value = monthly_time_value + saas
    denominator = max(Decimal("1"), weekly_time_value + saas / Decimal("4.33"))
    payback_weeks = pack / denominator
    year1_net = monthly_value * Decimal("12") - pack
    result = {
        "generated_by": f"ugc-rate-ops {VERSION}",
        "hours_saved_weekly": str(hours),
        "hourly_rate": money(rate),
        "saas_monthly": money(saas),
        "pack_price": money(pack),
        "monthly_time_value": money(monthly_time_value),
        "monthly_value": money(monthly_value),
        "payback_weeks": money(payback_weeks),
        "year1_net": money(year1_net),
        "pack_url": PACK_URL,
    }
    if args.out:
        out_dir = Path(args.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "payback.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))
    return 0


def cmd_scaffold(args):
    out_dir = Path(args.directory)
    if out_dir.exists() and not args.force:
        raise SystemExit(f"{out_dir} already exists; pass --force to overwrite campaigns.csv and quote.json")
    out_dir.mkdir(parents=True, exist_ok=True)
    campaigns = [
        ["campaign_id", "creator_name", "platform", "deliverable", "followers", "avg_views", "engagement_rate", "fee", "currency", "status", "due_date", "paid_amount"],
        ["C-0001", "@example_creator", "instagram", "video", "25000", "9000", "3.5", "300", "USD", "quoted", "2026-12-20", "0"],
        ["C-0002", "@example_creator_2", "tiktok", "story", "12000", "4000", "4.1", "90", "USD", "contracted", "2026-12-22", "45"],
    ]
    with (out_dir / "campaigns.csv").open("w", encoding="utf-8", newline="") as handle:
        csv.writer(handle, lineterminator="\n").writerows(campaigns)
    quote = {
        "deliverables": [{"type": "video", "quantity": 1, "multiplier": "1.00", "amount": "250.00"}],
        "usage_days": 30,
        "exclusivity_days": 0,
        "rush": False,
        "discount_pct": 0,
        "agency_markup_pct": 0,
        "deposit_pct": 50,
    }
    (out_dir / "quote.json").write_text(json.dumps(quote, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(out_dir), "files": ["campaigns.csv", "quote.json"]}, sort_keys=True))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="ugc-rate-ops", description="UGC sponsorship rate-card quote, campaign audit and ROI CLI.")
    parser.add_argument("--version", action="version", version=f"ugc-rate-ops {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    quote = sub.add_parser("quote", help="build an itemized sponsorship quote and optional Markdown rate card")
    quote.add_argument("--base-fee", dest="base_fee", help="base fee for one video deliverable")
    quote.add_argument("--avg-views", dest="avg_views", help="average views used to derive the base fee when --base-fee is absent")
    quote.add_argument("--cpm", default="25", help="USD CPM used with --avg-views (default 25)")
    quote.add_argument("--deliverable", action="append", help="TYPE or TYPE=QTY; repeatable (video, story, photo, carousel, blog)")
    quote.add_argument("--usage-days", type=int, default=0, help="paid usage days, billed as 25%% of deliverables per started 30 days, capped at 100%%")
    quote.add_argument("--exclusivity-days", type=int, default=0, help="exclusivity days, billed as 25%% of deliverables per started 30 days, capped at 100%%")
    quote.add_argument("--rush", action="store_true", help="add a 20%% rush fee on the subtotal")
    quote.add_argument("--discount-pct", default="0", help="volume discount percent on the subtotal")
    quote.add_argument("--agency-markup-pct", default="0", help="agency markup percent after rush and discount")
    quote.add_argument("--deposit-pct", default="50", help="deposit percent of total (default 50)")
    quote.add_argument("--currency", default="USD", help="currency label (default USD)")
    quote.add_argument("--out", help="directory to write quote.json and rate-card.md")
    quote.set_defaults(func=cmd_quote)

    audit = sub.add_parser("audit", help="validate a sponsorship or campaign CSV/JSON export")
    audit.add_argument("input", help="CSV or JSON file, or - for stdin")
    audit.add_argument("--out", help="directory to write campaigns.jsonl, notion.csv, duplicates.csv and report.json")
    audit.add_argument("--strict", action="store_true", help="exit 1 when there are duplicates or warnings")
    audit.set_defaults(func=cmd_audit)

    roi = sub.add_parser("roi", help="calculate campaign ROAS, ROI, CPM, CPA and break-even revenue")
    roi.add_argument("--spend", required=True, help="campaign spend")
    roi.add_argument("--revenue", required=True, help="attributed revenue")
    roi.add_argument("--margin", default="1", help="contribution margin between 0 and 1 (default 1)")
    roi.add_argument("--views", help="delivered views used for CPM")
    roi.add_argument("--conversions", help="attributed conversions used for CPA")
    roi.add_argument("--currency", default="USD", help="currency label (default USD)")
    roi.add_argument("--out", help="directory to write roi.json and roi.md")
    roi.set_defaults(func=cmd_roi)

    payback = sub.add_parser("payback", help="model the pack payback with the same defaults as the browser calculator")
    payback.add_argument("--hours-saved-weekly", default="4.0")
    payback.add_argument("--hourly-rate", default="70")
    payback.add_argument("--saas-monthly", default="199")
    payback.add_argument("--pack-price", default="59")
    payback.add_argument("--out", help="directory to write payback.json")
    payback.set_defaults(func=cmd_payback)

    scaffold = sub.add_parser("scaffold", help="write starter campaigns.csv and quote.json files")
    scaffold.add_argument("directory")
    scaffold.add_argument("--force", action="store_true")
    scaffold.set_defaults(func=cmd_scaffold)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
