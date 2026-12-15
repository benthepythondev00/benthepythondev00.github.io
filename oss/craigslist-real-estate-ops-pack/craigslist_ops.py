#!/usr/bin/env python3
"""cl-ops: free Craigslist real estate ops starter CLI.

Reads a CSV or JSON export of Craigslist FSBO/rental listings, maps common
header aliases, deduplicates rows, computes a neighborhood-and-bedroom median
price, flags deals and possible scam rows, scores each lead, and writes files
ready for n8n, Notion and a spreadsheet.

Standard library only. No network calls.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

VERSION = "1.0.0"
PACK_URL = (
    "https://benthepythondev.gumroad.com/l/vsdwj"
    "?utm_source=github_oss&utm_medium=cli&utm_campaign=factory_bundles"
)
PACK_PRICE_USD = Decimal("99.00")
MIN_COMPS = 5
RENTAL_FLOOR_USD = Decimal("300")
SALE_FLOOR_USD = Decimal("25000")
DEFAULT_DEAL_THRESHOLD_PCT = -20.0
SCAM_THRESHOLD_PCT = -50.0

FIELD_ALIASES = {
    "listing_id": ["listingid", "id", "postid", "clid", "craigslistid"],
    "title": ["title", "entityname", "name", "headline", "posttitle", "listingtitle"],
    "url": ["url", "link", "posturl", "listingurl", "listinglink"],
    "price": ["price", "metricvalue", "rent", "amount", "monthlyrent", "rentamount"],
    "bedrooms": ["bedrooms", "beds", "bedroomcount", "br", "bedsbaths", "bedroomsbathrooms"],
    "neighborhood": ["neighborhood", "area", "district", "community", "locale"],
    "city": ["city", "location", "site", "craigslistcity", "region"],
    "category": ["category", "type", "listingtype", "section", "posttype"],
    "posted_at": ["postedat", "capturedat", "posted", "date", "createdat", "timestamp", "listedat"],
    "contact": ["contact", "email", "phone", "replyemail", "contactinfo"],
    "currency": ["currency", "curr"],
    "source": ["source", "channel", "origin"],
}

RENTAL_ALIASES = {
    "apa", "apartment", "apartments", "apt", "apts", "rental", "rentals", "rent",
    "roo", "room", "rooms", "sub", "sublet", "sublets", "vac", "vacation",
    "vacationrental", "housing",
}
SALE_ALIASES = {
    "rea", "re", "fsbo", "forsale", "sale", "house", "home", "condo", "condos",
    "townhome", "townhouse", "realestate",
}
OTHER_ALIASES = {"", "other", "unknown"}


def _key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value).strip().lower())


ALIAS_TO_FIELD = {}
for _field, _aliases in FIELD_ALIASES.items():
    for _alias in _aliases:
        ALIAS_TO_FIELD[_alias] = _field


def _clean_text(value) -> str:
    if value is None:
        return ""
    return str(value).strip()


def parse_price(raw):
    """Return (Decimal or None, warning code or None). Blank is not a warning."""
    text = _clean_text(raw)
    if not text:
        return None, None
    cleaned = text.lower().replace(",", "").replace("$", "")
    cleaned = re.sub(r"(per\s*month|/\s*month|/\s*mo(?:nth)?|monthly|\bmo\b)", "", cleaned)
    match = re.search(r"-?\d+(?:\.\d+)?", cleaned)
    if not match:
        return None, "invalid_price"
    try:
        value = Decimal(match.group(0))
    except InvalidOperation:
        return None, "invalid_price"
    if value <= 0:
        return None, "invalid_price"
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), None


def parse_bedrooms(raw):
    """Return (int or None, warning code or None). Blank is not a warning."""
    text = _clean_text(raw).lower()
    if not text:
        return None, None
    if "studio" in text:
        return 0, None
    match = re.match(r"^(\d+)\s*(?:bd|bds|bed|beds|br|bdr|bedroom|bedrooms)?(?:\b.*)?$", text)
    if match:
        return int(match.group(1)), None
    return None, "invalid_bedrooms"


def map_category(raw):
    """Return (canonical category, warning code or None)."""
    text = _key(_clean_text(raw))
    if text in RENTAL_ALIASES:
        return "rental", None
    if text in SALE_ALIASES:
        return "sale", None
    if text in OTHER_ALIASES:
        return "other", None
    return "other", "unknown_category"


def parse_timestamp(raw):
    """Return (ISO UTC string or None, warning code or None). Blank is not a warning."""
    text = _clean_text(raw)
    if not text:
        return None, None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None, "invalid_timestamp"
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    parsed = parsed.astimezone(timezone.utc)
    return parsed.strftime("%Y-%m-%dT%H:%M:%SZ"), None


def parse_currency(raw):
    text = _clean_text(raw).upper()
    if not text:
        return "USD", None
    if re.fullmatch(r"[A-Z]{3}", text):
        return text, None
    return "USD", "invalid_currency"


def url_key(raw: str) -> str:
    value = _clean_text(raw).lower().split("#", 1)[0]
    value = re.sub(r"^https?://", "", value)
    return value.rstrip("/")


def read_rows(path: str):
    if path == "-":
        text = sys.stdin.read()
    else:
        text = Path(path).read_text(encoding="utf-8")
    stripped = text.lstrip()
    if stripped.startswith("[") or stripped.startswith("{"):
        data = json.loads(text)
        if isinstance(data, dict):
            for key in ("rows", "listings", "items", "data"):
                if isinstance(data.get(key), list):
                    data = data[key]
                    break
            else:
                raise ValueError("JSON object must contain a rows, listings, items or data array")
        if not isinstance(data, list):
            raise ValueError("JSON input must be a list of objects")
        return [row if isinstance(row, dict) else {} for row in data]
    reader = csv.DictReader(io.StringIO(text))
    return [dict(row) for row in reader]


def normalize_row(raw: dict) -> dict:
    mapped = {}
    for header, value in raw.items():
        field = ALIAS_TO_FIELD.get(_key(header))
        if field and field not in mapped:
            mapped[field] = value
    return mapped


def median_decimal(values):
    ordered = sorted(values)
    count = len(ordered)
    middle = count // 2
    if count % 2 == 1:
        result = ordered[middle]
    else:
        result = (ordered[middle - 1] + ordered[middle]) / Decimal(2)
    return result.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def pct_vs_median(price: Decimal, median: Decimal) -> float:
    pct = (price - median) / median * Decimal(100)
    return float(pct.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def lead_score(pct, contact: str, url: str, bedrooms, neighborhood: str, posted_at, title: str, category: str) -> int:
    score = 0
    if pct is not None:
        if pct <= -35:
            score += 40
        elif pct <= -20:
            score += 30
        elif pct <= -10:
            score += 20
        elif pct < 0:
            score += 12
        else:
            score += 5
    if contact:
        score += 15
    if url:
        score += 10
    if bedrooms is not None:
        score += 10
    if neighborhood:
        score += 10
    if posted_at:
        score += 10
    if title:
        score += 5
    if category in ("rental", "sale"):
        score += 5
    return min(score, 100)


def _is_eligible_comp(category: str, price: Decimal) -> bool:
    if category == "rental":
        return price >= RENTAL_FLOOR_USD
    if category == "sale":
        return price >= SALE_FLOOR_USD
    return False


def build_report_and_records(rows, deal_threshold: float):
    accepted = []
    duplicates = []
    warnings = []
    seen_urls = {}
    seen_ids = {}
    seen_fallbacks = {}

    for index, raw in enumerate(rows, start=1):
        mapped = normalize_row(raw)
        listing_id = _clean_text(mapped.get("listing_id"))
        title = _clean_text(mapped.get("title"))
        url = _clean_text(mapped.get("url"))
        neighborhood = _clean_text(mapped.get("neighborhood"))
        city = _clean_text(mapped.get("city"))
        price, price_warning = parse_price(mapped.get("price"))
        category, category_warning = map_category(mapped.get("category"))

        duplicate_of = None
        reason = None
        if url and url_key(url) in seen_urls:
            duplicate_of, reason = seen_urls[url_key(url)], "url"
        elif listing_id and listing_id.lower() in seen_ids:
            duplicate_of, reason = seen_ids[listing_id.lower()], "listing_id"
        elif not url and not listing_id:
            fallback_key = (title.lower(), neighborhood.lower(), str(price), category)
            if fallback_key in seen_fallbacks:
                duplicate_of, reason = seen_fallbacks[fallback_key], "title_price"

        if duplicate_of is not None:
            duplicates.append({
                "row": index,
                "listing_id": listing_id or None,
                "duplicate_of": duplicate_of,
                "reason": reason,
                "url": url or None,
                "title": title or None,
            })
            continue
        kept_id = listing_id or f"ROW-{index:04d}"
        if url:
            seen_urls[url_key(url)] = kept_id
        if listing_id:
            seen_ids[listing_id.lower()] = kept_id
        if not url and not listing_id:
            seen_fallbacks[(title.lower(), neighborhood.lower(), str(price), category)] = kept_id

        bedrooms, bedroom_warning = parse_bedrooms(mapped.get("bedrooms"))
        posted_at, timestamp_warning = parse_timestamp(mapped.get("posted_at"))
        currency, currency_warning = parse_currency(mapped.get("currency"))
        contact = _clean_text(mapped.get("contact"))
        source = _clean_text(mapped.get("source")) or "import"

        for code in (price_warning, bedroom_warning, category_warning, timestamp_warning, currency_warning):
            if code:
                warnings.append({"row": index, "code": code})

        accepted.append({
            "listing_id": listing_id or f"ROW-{index:04d}",
            "title": title or None,
            "url": url or None,
            "price": price,
            "currency": currency,
            "bedrooms": bedrooms,
            "neighborhood": neighborhood or None,
            "city": city or None,
            "category": category,
            "posted_at": posted_at,
            "contact": contact or None,
            "source": source,
            "_row": index,
        })

    neighborhood_groups = defaultdict(list)
    city_groups = defaultdict(list)
    for record in accepted:
        price = record["price"]
        if price is None or record["bedrooms"] is None:
            continue
        if not _is_eligible_comp(record["category"], price):
            continue
        if record["neighborhood"] and record["city"]:
            neighborhood_groups[(record["city"].lower(), record["neighborhood"].lower(), record["bedrooms"])].append(price)
        if record["city"]:
            city_groups[(record["city"].lower(), record["bedrooms"])].append(price)

    used_groups = {}

    def group_for(record):
        price = record["price"]
        if price is None or record["bedrooms"] is None:
            return None, None
        if not _is_eligible_comp(record["category"], price):
            return None, None
        if record["neighborhood"] and record["city"]:
            key = (record["city"].lower(), record["neighborhood"].lower(), record["bedrooms"])
            values = neighborhood_groups.get(key, [])
            if len(values) >= MIN_COMPS:
                label = f"{record['neighborhood']}, {record['city']} | {record['bedrooms']} bd"
                used_groups[label] = values
                return label, median_decimal(values)
        if record["city"]:
            key = (record["city"].lower(), record["bedrooms"])
            values = city_groups.get(key, [])
            if len(values) >= MIN_COMPS:
                label = f"{record['city']} | {record['bedrooms']} bd"
                used_groups[label] = values
                return label, median_decimal(values)
        return None, None

    listings = []
    for record in accepted:
        group, median = group_for(record)
        pct = None
        if record["price"] is not None and median is not None:
            pct = pct_vs_median(record["price"], median)
        possible_scam = pct is not None and pct <= SCAM_THRESHOLD_PCT
        is_deal = pct is not None and pct <= deal_threshold and not possible_scam
        score = lead_score(
            pct,
            record["contact"] or "",
            record["url"] or "",
            record["bedrooms"],
            record["neighborhood"] or "",
            record["posted_at"],
            record["title"] or "",
            record["category"],
        )
        listings.append({
            "listing_id": record["listing_id"],
            "title": record["title"],
            "url": record["url"],
            "price": f"{record['price']:.2f}" if record["price"] is not None else None,
            "currency": record["currency"],
            "bedrooms": record["bedrooms"],
            "neighborhood": record["neighborhood"],
            "city": record["city"],
            "category": record["category"],
            "posted_at": record["posted_at"],
            "contact": record["contact"],
            "source": record["source"],
            "median_group": group,
            "group_median": f"{median:.2f}" if median is not None else None,
            "price_vs_median_pct": pct,
            "possible_scam": possible_scam,
            "is_deal": is_deal,
            "lead_score": score,
        })

    warning_counts = Counter(w["code"] for w in warnings)
    report = {
        "generated_by": f"cl-ops {VERSION}",
        "rows_read": len(rows),
        "accepted": len(listings),
        "duplicates": len(duplicates),
        "warnings_count": len(warnings),
        "warning_counts": dict(sorted(warning_counts.items())),
        "warnings": warnings,
        "category_counts": dict(sorted(Counter(r["category"] for r in listings).items())),
        "currency_counts": dict(sorted(Counter(r["currency"] for r in listings).items())),
        "deal_count": sum(1 for r in listings if r["is_deal"]),
        "scam_flag_count": sum(1 for r in listings if r["possible_scam"]),
        "median_groups": {
            label: {"median": f"{median_decimal(values):.2f}", "comps": len(values)}
            for label, values in sorted(used_groups.items())
        },
        "attribution": {
            "pack_url": PACK_URL,
            "pack_price_usd": f"{PACK_PRICE_USD:.2f}",
        },
    }
    return listings, duplicates, report


def write_outputs(out_dir: Path, listings, duplicates, report, deal_threshold: float):
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "listings.jsonl").open("w", encoding="utf-8") as handle:
        for listing in listings:
            handle.write(json.dumps(listing, sort_keys=True, ensure_ascii=False) + "\n")

    deals = [r for r in listings if r["is_deal"]]
    deals.sort(key=lambda r: (-r["lead_score"], r["listing_id"]))
    webhook = {
        "generated_by": f"cl-ops {VERSION}",
        "deal_threshold_pct": deal_threshold,
        "count": len(deals),
        "deals": deals,
    }
    (out_dir / "n8n_webhook.json").write_text(
        json.dumps(webhook, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    notion_headers = [
        "Listing ID", "Title", "Price", "Currency", "Bedrooms", "Neighborhood",
        "Category", "Price vs Median %", "Lead Score", "Deal", "Possible Scam",
        "Posted At", "URL",
    ]
    with (out_dir / "notion.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(notion_headers)
        for record in listings:
            writer.writerow([
                record["listing_id"],
                record["title"] or "",
                record["price"] or "",
                record["currency"],
                "" if record["bedrooms"] is None else record["bedrooms"],
                record["neighborhood"] or "",
                record["category"],
                "" if record["price_vs_median_pct"] is None else record["price_vs_median_pct"],
                record["lead_score"],
                "yes" if record["is_deal"] else "no",
                "yes" if record["possible_scam"] else "no",
                record["posted_at"] or "",
                record["url"] or "",
            ])

    with (out_dir / "duplicates.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["Row", "Listing ID", "Duplicate Of", "Reason", "URL", "Title"])
        for record in duplicates:
            writer.writerow([
                record["row"],
                record["listing_id"] or "",
                record["duplicate_of"] or "",
                record["reason"],
                record["url"] or "",
                record["title"] or "",
            ])

    (out_dir / "report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def payback_report(hours_saved_weekly: Decimal, hourly_rate: Decimal, pack_price: Decimal) -> dict:
    weeks_per_year = Decimal(52)
    weekly = hours_saved_weekly * hourly_rate
    monthly = weekly * weeks_per_year / Decimal(12)
    payback_days = pack_price / (weekly / Decimal(7))
    first_year_net = weekly * weeks_per_year - pack_price
    return {
        "assumptions": {
            "hours_saved_weekly": str(hours_saved_weekly.normalize()),
            "hourly_rate_usd": f"{hourly_rate:.2f}",
            "pack_price_usd": f"{pack_price:.2f}",
            "weeks_per_year": 52,
        },
        "weekly_time_value_usd": f"{weekly.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):.2f}",
        "monthly_time_value_usd": f"{monthly.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):.2f}",
        "payback_days": f"{payback_days.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):.2f}",
        "first_year_net_usd": f"{first_year_net.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):.2f}",
    }


def build_parser():
    parser = argparse.ArgumentParser(prog="craigslist_ops.py", description="Craigslist real estate ops starter CLI")
    parser.add_argument("--version", action="version", version=f"cl-ops {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    normalize = sub.add_parser("normalize", help="Normalize listings and write output files")
    normalize.add_argument("input", help="CSV or JSON file, or - for stdin")
    normalize.add_argument("--out", required=True, help="Output directory")
    normalize.add_argument("--deal-threshold", type=float, default=DEFAULT_DEAL_THRESHOLD_PCT,
                           help="Keep rows at or below this percent vs median (default -20)")
    normalize.add_argument("--strict", action="store_true", help="Exit 1 when there are duplicates or warnings")

    audit = sub.add_parser("audit", help="Print the report as JSON and write nothing")
    audit.add_argument("input", help="CSV or JSON file, or - for stdin")
    audit.add_argument("--deal-threshold", type=float, default=DEFAULT_DEAL_THRESHOLD_PCT)
    audit.add_argument("--strict", action="store_true", help="Exit 1 when there are duplicates or warnings")

    payback = sub.add_parser("payback", help="Model time saved against the $99 pack price")
    payback.add_argument("--hours-saved-weekly", default="5")
    payback.add_argument("--hourly-rate", default="75")
    payback.add_argument("--pack-price", default="99")

    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.command in ("normalize", "audit"):
        try:
            rows = read_rows(args.input)
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        listings, duplicates, report = build_report_and_records(rows, args.deal_threshold)
        if args.command == "normalize":
            out_dir = Path(args.out)
            write_outputs(out_dir, listings, duplicates, report, args.deal_threshold)
            summary = {
                "accepted": report["accepted"],
                "deals": report["deal_count"],
                "duplicates": report["duplicates"],
                "out": str(out_dir),
                "rows_read": report["rows_read"],
                "scam_flags": report["scam_flag_count"],
                "warnings_count": report["warnings_count"],
            }
            print(json.dumps(summary, sort_keys=True))
        else:
            print(json.dumps(report, indent=2, sort_keys=True))
        if args.strict and (report["duplicates"] or report["warnings_count"]):
            return 1
        return 0

    try:
        hours = Decimal(args.hours_saved_weekly)
        rate = Decimal(args.hourly_rate)
        price = Decimal(args.pack_price)
    except InvalidOperation:
        print("error: payback inputs must be numbers", file=sys.stderr)
        return 2
    if hours <= 0 or rate <= 0 or price <= 0:
        print("error: payback inputs must be positive", file=sys.stderr)
        return 2
    print(json.dumps(payback_report(hours, rate, price), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
