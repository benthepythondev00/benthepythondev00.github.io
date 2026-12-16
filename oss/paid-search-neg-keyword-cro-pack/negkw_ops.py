#!/usr/bin/env python3
"""negkw-ops: local paid search negative keyword and landing page CRO CLI.

Standard library only. Reads local Google Ads search term exports (CSV or
JSON), recommends exact and phrase negative keywords from wasteful rows,
deduplicates against an existing negative list, audits a landing page HTML
file against a ten point CRO checklist, and models payback for the paid pack.

No network calls, no account, no API key.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser
from pathlib import Path

VERSION = "1.0.0"
FREE_TOOL_URL = "https://benthepythondev00.github.io/oss/paid-search-neg-keyword-cro-pack/"
PAID_PACK_URL = "https://benthepythondev.gumroad.com/l/bdogoth"
BUYER_GUIDE_URL = "https://listingrail.com/packs/paid-search-negative-keyword-cro-pack/"
ATTRIBUTION_QUERY = "utm_source=github_oss&utm_medium=cli&utm_campaign=factory_bundles"

STOP_WORDS = {
    "a", "an", "the", "and", "or", "for", "to", "of", "in", "on", "at",
    "my", "your", "me", "how", "is", "are", "with",
}

ALIASES: dict[str, set[str]] = {
    "search_term": {
        "searchterm", "searchquery", "query", "term", "keyword", "entityname",
    },
    "campaign": {"campaign", "campaignname"},
    "ad_group": {"adgroup", "adgroupname"},
    "match_type": {"matchtype"},
    "impressions": {"impressions", "impr", "impression"},
    "clicks": {"clicks", "click"},
    "cost": {
        "cost", "spend", "costusd", "costeur", "amountspent", "costgbp",
        "metricvalue",
    },
    "conversions": {"conversions", "conv", "conversion"},
    "currency": {"currency", "currencycode", "curr"},
}


def _norm_header(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


HEADER_TO_FIELD: dict[str, str] = {
    alias: field for field, names in ALIASES.items() for alias in names
}


def _parse_decimal(raw) -> tuple[Decimal | None, bool]:
    """Return (value, invalid). Blank values are None without being invalid."""
    if raw is None:
        return None, False
    text = str(raw).strip().replace(",", "").replace("$", "").replace("%", "")
    if text == "":
        return None, False
    try:
        return Decimal(text), False
    except InvalidOperation:
        return None, True


def _fmt_money(value: Decimal | None) -> str:
    if value is None:
        return ""
    return f"{value.quantize(Decimal('0.01'))}"


def _fmt_num(value: Decimal | None) -> str:
    if value is None:
        return ""
    if value == value.to_integral_value():
        return str(int(value))
    return format(value.normalize(), "f")


def _read_input(path: str) -> list[dict[str, str]]:
    if path == "-":
        text = sys.stdin.read()
    else:
        text = Path(path).read_text(encoding="utf-8-sig")
    stripped = text.lstrip()
    if not stripped:
        return []
    if path.lower().endswith(".json") or stripped[0] in "[{":
        data = json.loads(text)
        if isinstance(data, dict):
            for key in ("rows", "search_terms", "terms", "items", "data"):
                if isinstance(data.get(key), list):
                    data = data[key]
                    break
        if not isinstance(data, list):
            raise ValueError("JSON input must be a list of objects or an object with a rows array")
        rows: list[dict[str, str]] = []
        for item in data:
            if not isinstance(item, dict):
                raise ValueError("every JSON row must be an object")
            row: dict[str, str] = {}
            for key, value in item.items():
                field = HEADER_TO_FIELD.get(_norm_header(str(key)))
                if field and field not in row:
                    row[field] = "" if value is None else str(value)
            rows.append(row)
        if rows and not any("search_term" in row for row in rows):
            raise ValueError(
                "JSON input needs a search term field (search_term, query, term or keyword)"
            )
        return rows
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        return []
    mapped = [
        (name, HEADER_TO_FIELD.get(_norm_header(name), ""))
        for name in reader.fieldnames
    ]
    if not any(field == "search_term" for _, field in mapped):
        raise ValueError(
            "input needs a search term column (search_term, search term, query, term or keyword)"
        )
    rows = []
    for raw in reader:
        row: dict[str, str] = {}
        for name, field in mapped:
            if field and field not in row:
                row[field] = raw.get(name) or ""
        rows.append(row)
    return rows


def _clean_term(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lower())


def _tokens(value: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", value.lower()) if t not in STOP_WORDS]


def _contains_tokens(haystack: list[str], needle: list[str]) -> bool:
    if not needle or len(needle) > len(haystack):
        return False
    size = len(needle)
    return any(haystack[i:i + size] == needle for i in range(len(haystack) - size + 1))


def _load_existing(path: str | None) -> list[str]:
    if not path:
        return []
    entries: list[str] = []
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        text = line.strip()
        if not text or text.startswith("#"):
            continue
        entries.append(_clean_term(text))
    return entries


def analyze(
    path: str,
    existing_path: str | None = None,
    min_cost: Decimal = Decimal("25"),
    max_cpa: Decimal = Decimal("100"),
    min_impressions: Decimal = Decimal("1000"),
) -> dict:
    raw_rows = _read_input(path)
    warnings: list[dict] = []
    accepted: list[dict] = []

    for index, raw in enumerate(raw_rows, start=1):
        term = _clean_term(raw.get("search_term", ""))
        if not term:
            warnings.append({
                "row": index,
                "code": "missing_search_term",
                "field": "search_term",
                "value": raw.get("search_term", ""),
            })
            continue

        record: dict = {
            "row": index,
            "search_term": term,
            "campaign": (raw.get("campaign") or "").strip(),
            "ad_group": (raw.get("ad_group") or "").strip(),
            "match_type": (raw.get("match_type") or "").strip(),
        }

        for field in ("impressions", "clicks", "cost", "conversions"):
            value, invalid = _parse_decimal(raw.get(field))
            if invalid:
                warnings.append({
                    "row": index,
                    "code": f"invalid_{field}",
                    "field": field,
                    "value": raw.get(field, ""),
                })
                value = None
            elif value is not None and value < 0:
                warnings.append({
                    "row": index,
                    "code": f"negative_{field}",
                    "field": field,
                    "value": raw.get(field, ""),
                })
                value = None
            record[field] = value

        currency_raw = (raw.get("currency") or "").strip()
        if currency_raw and not re.fullmatch(r"[A-Za-z]{3}", currency_raw):
            warnings.append({
                "row": index,
                "code": "invalid_currency",
                "field": "currency",
                "value": currency_raw,
            })
        record["currency"] = currency_raw.upper() if currency_raw else "USD"
        accepted.append(record)

    flagged: list[dict] = []
    clean: list[dict] = []
    for rec in accepted:
        cost = rec["cost"]
        conversions = rec["conversions"]
        impressions = rec["impressions"]
        clicks = rec["clicks"]
        reasons: list[str] = []
        cpa = None
        if cost is not None and conversions is not None:
            if conversions > 0:
                cpa = (cost / conversions).quantize(Decimal("0.01"))
            if cost >= min_cost and conversions == 0:
                reasons.append("cost_no_conversions")
            elif cost >= min_cost and conversions > 0 and cpa is not None and cpa > max_cpa:
                reasons.append("cpa_above_target")
        if (
            impressions is not None
            and clicks is not None
            and impressions >= min_impressions
            and clicks == 0
        ):
            reasons.append("no_clicks")
        rec["cpa"] = cpa
        rec["reasons"] = reasons
        if reasons:
            flagged.append(rec)
        else:
            clean.append(rec)

    existing = _load_existing(existing_path)
    exact_candidates: list[dict] = []
    covered: list[dict] = []
    for rec in flagged:
        term_tokens = _tokens(rec["search_term"])
        match = next(
            (entry for entry in existing if _contains_tokens(term_tokens, _tokens(entry))),
            None,
        )
        candidate = {
            "negative": rec["search_term"],
            "match_type": "Exact",
            "reason": ";".join(rec["reasons"]),
            "wasted_cost": rec["cost"] or Decimal("0"),
            "terms_count": 1,
            "evidence_terms": rec["search_term"],
        }
        if match is not None:
            covered.append({
                "negative": candidate["negative"],
                "match_type": "Exact",
                "covered_by": match,
            })
        else:
            exact_candidates.append(candidate)

    ngrams: dict[tuple[str, ...], set[int]] = {}
    by_index = {rec["row"]: rec for rec in flagged}
    for rec in flagged:
        tokens = _tokens(rec["search_term"])
        for size in (2, 3):
            for start in range(0, max(0, len(tokens) - size + 1)):
                gram = tuple(tokens[start:start + size])
                ngrams.setdefault(gram, set()).add(rec["row"])

    phrase_candidates: list[dict] = []
    for gram, rows in ngrams.items():
        if len(rows) < 2:
            continue
        if len(gram) == 3:
            sub_sets = [
                ngrams.get(gram[:2], set()),
                ngrams.get(gram[1:], set()),
            ]
            if any(sub == rows for sub in sub_sets):
                continue
        phrase = " ".join(gram)
        phrase_tokens = list(gram)
        match = next(
            (entry for entry in existing if _contains_tokens(phrase_tokens, _tokens(entry))),
            None,
        )
        wasted = sum((by_index[r]["cost"] or Decimal("0")) for r in rows)
        candidate = {
            "negative": phrase,
            "match_type": "Phrase",
            "reason": "repeat_wasted_phrase",
            "wasted_cost": wasted,
            "terms_count": len(rows),
            "evidence_terms": "; ".join(
                sorted(by_index[r]["search_term"] for r in rows)
            ),
        }
        if match is not None:
            covered.append({
                "negative": phrase,
                "match_type": "Phrase",
                "covered_by": match,
            })
        else:
            phrase_candidates.append(candidate)

    def sort_key(item: dict):
        return (
            0 if item["match_type"] == "Exact" else 1,
            -item["wasted_cost"],
            item["negative"],
        )

    recommended = sorted(exact_candidates + phrase_candidates, key=sort_key)
    for item in recommended:
        item["wasted_cost"] = float(item["wasted_cost"].quantize(Decimal("0.01")))

    totals = {
        "impressions": sum((r["impressions"] or Decimal(0)) for r in accepted) if accepted else Decimal(0),
        "clicks": sum((r["clicks"] or Decimal(0)) for r in accepted) if accepted else Decimal(0),
        "cost": sum((r["cost"] or Decimal(0)) for r in accepted) if accepted else Decimal(0),
        "conversions": sum((r["conversions"] or Decimal(0)) for r in accepted) if accepted else Decimal(0),
    }
    wasted_cost = sum((r["cost"] or Decimal(0)) for r in flagged) if flagged else Decimal(0)
    warning_counts: dict[str, int] = {}
    for warning in warnings:
        warning_counts[warning["code"]] = warning_counts.get(warning["code"], 0) + 1

    report = {
        "generated_by": f"negkw-ops {VERSION}",
        "rows_read": len(raw_rows),
        "rows_accepted": len(accepted),
        "rows_skipped": len(raw_rows) - len(accepted),
        "flagged_rows": len(flagged),
        "clean_rows": len(clean),
        "warnings_count": len(warnings),
        "warning_counts": dict(sorted(warning_counts.items())),
        "warnings": warnings,
        "totals": {
            "impressions": _fmt_num(totals["impressions"]),
            "clicks": _fmt_num(totals["clicks"]),
            "cost": _fmt_money(totals["cost"]),
            "conversions": _fmt_num(totals["conversions"]),
        },
        "wasted_cost": _fmt_money(wasted_cost),
        "thresholds": {
            "min_cost": float(min_cost),
            "max_cpa": float(max_cpa),
            "min_impressions": float(min_impressions),
        },
        "exact_recommendations": len(exact_candidates),
        "phrase_recommendations": len(phrase_candidates),
        "already_covered": sorted(
            covered, key=lambda c: (c["match_type"], c["negative"])
        ),
        "recommended_negatives": recommended,
        "attribution": {
            "free_tool": FREE_TOOL_URL,
            "paid_pack": f"{PAID_PACK_URL}?{ATTRIBUTION_QUERY}",
            "buyer_guide": BUYER_GUIDE_URL,
        },
    }
    return {
        "report": report,
        "accepted": accepted,
        "flagged": flagged,
        "clean": clean,
        "recommended": recommended,
    }


def _term_row(rec: dict, with_reason: bool = True) -> dict:
    row = {
        "row": rec["row"],
        "search_term": rec["search_term"],
        "campaign": rec["campaign"],
        "ad_group": rec["ad_group"],
        "match_type": rec["match_type"],
        "impressions": _fmt_num(rec["impressions"]),
        "clicks": _fmt_num(rec["clicks"]),
        "cost": _fmt_money(rec["cost"]),
        "conversions": _fmt_num(rec["conversions"]),
        "cpa": _fmt_money(rec["cpa"]),
        "currency": rec["currency"],
    }
    if with_reason:
        row["reason"] = ";".join(rec["reasons"])
    return row


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def write_negative_outputs(result: dict, out_dir: str) -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    term_fields = [
        "row", "search_term", "campaign", "ad_group", "match_type",
        "impressions", "clicks", "cost", "conversions", "cpa", "currency",
    ]
    _write_csv(
        out / "flagged_terms.csv",
        term_fields + ["reason"],
        [_term_row(r) for r in result["flagged"]],
    )
    _write_csv(
        out / "clean_terms.csv",
        term_fields,
        [_term_row(r, with_reason=False) for r in result["clean"]],
    )
    _write_csv(
        out / "recommended_negatives.csv",
        ["negative", "match_type", "reason", "wasted_cost", "terms_count", "evidence_terms"],
        result["recommended"],
    )
    (out / "report.json").write_text(
        json.dumps(result["report"], indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    report = result["report"]
    summary = {
        "accepted": report["rows_accepted"],
        "exact_candidates": report["exact_recommendations"],
        "flagged": report["flagged_rows"],
        "out": out_dir,
        "phrase_candidates": report["phrase_recommendations"],
        "rows_read": report["rows_read"],
        "warnings_count": report["warnings_count"],
    }
    return summary


class _PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.in_title = False
        self.meta: dict[str, str] = {}
        self.h1 = 0
        self.h2 = 0
        self.form_fields = 0
        self.buttons = 0
        self.links: list[tuple[str, str, str]] = []
        self.images: list[str | None] = []
        self.has_jsonld = False
        self.body_chunks: list[str] = []
        self._anchor_href: str | None = None
        self._anchor_text: list[str] = []
        self._anchor_hooks: str = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = {k.lower(): (v or "") for k, v in attrs}
        if tag == "title":
            self.in_title = True
        elif tag == "meta":
            key = (data.get("name") or data.get("property") or "").lower()
            if key:
                self.meta[key] = data.get("content", "")
        elif tag == "h1":
            self.h1 += 1
        elif tag == "h2":
            self.h2 += 1
        elif tag == "form":
            pass
        elif tag in ("input", "select", "textarea"):
            input_type = data.get("type", "text").lower()
            if tag != "input" or input_type not in (
                "hidden", "submit", "button", "reset", "image",
            ):
                self.form_fields += 1
        elif tag == "button":
            self.buttons += 1
        elif tag == "a":
            self._anchor_href = data.get("href", "")
            self._anchor_text = []
            self._anchor_hooks = " ".join(
                part for part in (data.get("class", ""), data.get("id", "")) if part
            )
        elif tag == "img":
            self.images.append(data.get("alt") if "alt" in data else None)
        elif tag == "script":
            if "ld+json" in data.get("type", "").lower():
                self.has_jsonld = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        elif tag == "a" and self._anchor_href is not None:
            self.links.append((
                self._anchor_href,
                "".join(self._anchor_text).strip(),
                self._anchor_hooks,
            ))
            self._anchor_href = None
            self._anchor_text = []
            self._anchor_hooks = ""

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title += data
        if self._anchor_href is not None:
            self._anchor_text.append(data)
        self.body_chunks.append(data)


CTA_RE = re.compile(
    r"\b(get started|start|buy|book|order|shop|try|download|subscribe|sign up|"
    r"contact|request|call now|add to cart|checkout|quote|schedule|enquire|inquire)\b",
    re.I,
)
CTA_HOOK_RE = re.compile(
    r"\b(cta|btn-primary|primary-cta|call-to-action|cta-button|button-primary)\b",
    re.I,
)
TRUST_RE = re.compile(
    r"\b(guarantee|refund|testimonial|review|secure|ssl|privacy|terms|trusted|"
    r"cancel anytime|money back|licensed|insured)\b",
    re.I,
)


def cro_audit(path: str) -> dict:
    html = Path(path).read_text(encoding="utf-8", errors="replace")
    parser = _PageParser()
    parser.feed(html)
    text = " ".join(parser.body_chunks)
    title = re.sub(r"\s+", " ", parser.title).strip()
    description = parser.meta.get("description", "").strip()
    viewport = parser.meta.get("viewport", "").strip()
    links = parser.links
    cta_hits = []
    for href, label, hooks in links:
        if CTA_RE.search(label) or CTA_RE.search(href) or CTA_HOOK_RE.search(hooks):
            cta_hits.append(label or href)
    if parser.buttons:
        cta_hits.append(f"{parser.buttons} button(s)")
    contact = any(
        href.lower().startswith(("mailto:", "tel:"))
        or re.search(r"contact|support", href, re.I)
        or re.search(r"contact|support", label, re.I)
        for href, label, _hooks in links
    )
    missing_alts = sum(1 for alt in parser.images if not (alt or "").strip())
    checks = [
        {
            "name": "title",
            "passed": 10 <= len(title) <= 60,
            "detail": f"{len(title)} characters: {title[:80]}" if title else "missing title",
        },
        {
            "name": "meta_description",
            "passed": 50 <= len(description) <= 160,
            "detail": f"{len(description)} characters" if description else "missing meta description",
        },
        {
            "name": "single_h1",
            "passed": parser.h1 == 1,
            "detail": f"{parser.h1} h1 heading(s)",
        },
        {
            "name": "primary_cta",
            "passed": bool(cta_hits),
            "detail": ", ".join(cta_hits[:3]) if cta_hits else "no button or call to action link found",
        },
        {
            "name": "short_form",
            "passed": parser.form_fields <= 5,
            "detail": f"{parser.form_fields} form field(s)",
        },
        {
            "name": "trust_signals",
            "passed": bool(TRUST_RE.search(text)),
            "detail": "trust wording found" if TRUST_RE.search(text) else "no guarantee, review or privacy wording found",
        },
        {
            "name": "mobile_viewport",
            "passed": "width=device-width" in viewport.lower(),
            "detail": viewport or "missing viewport meta",
        },
        {
            "name": "image_alts",
            "passed": missing_alts == 0,
            "detail": f"{missing_alts} image(s) without alt" if parser.images else "no images to check",
        },
        {
            "name": "contact_link",
            "passed": contact,
            "detail": "contact link found" if contact else "no mailto, tel or contact link found",
        },
        {
            "name": "structured_data",
            "passed": parser.has_jsonld,
            "detail": "JSON-LD found" if parser.has_jsonld else "no JSON-LD script found",
        },
    ]
    passed = sum(1 for check in checks if check["passed"])
    score = passed * 10
    if score >= 80:
        status = "strong"
    elif score >= 50:
        status = "needs_work"
    else:
        status = "weak"
    return {
        "generated_by": f"negkw-ops {VERSION}",
        "page": str(path),
        "score": score,
        "passed": passed,
        "total": len(checks),
        "status": status,
        "checks": checks,
        "findings": [check["name"] for check in checks if not check["passed"]],
    }


def payback(
    hours_saved_monthly: Decimal = Decimal("14"),
    hourly_rate_usd: Decimal = Decimal("65"),
    replaced_saas_monthly_usd: Decimal = Decimal("0"),
    pack_price_usd: Decimal = Decimal("69"),
) -> dict:
    monthly_time_value = (hours_saved_monthly * hourly_rate_usd).quantize(Decimal("0.01"))
    monthly_benefit = (monthly_time_value + replaced_saas_monthly_usd).quantize(Decimal("0.01"))
    payback_days = (
        (pack_price_usd * Decimal("30.4375") / monthly_benefit).quantize(Decimal("0.01"))
        if monthly_benefit > 0
        else None
    )
    first_year_net = (monthly_benefit * 12 - pack_price_usd).quantize(Decimal("0.01"))
    return {
        "hours_saved_monthly": float(hours_saved_monthly),
        "hourly_rate_usd": float(hourly_rate_usd),
        "replaced_saas_monthly_usd": float(replaced_saas_monthly_usd),
        "pack_price_usd": float(pack_price_usd),
        "monthly_time_value_usd": float(monthly_time_value),
        "monthly_benefit_usd": float(monthly_benefit),
        "payback_days": float(payback_days) if payback_days is not None else None,
        "first_year_net_usd": float(first_year_net),
    }


def _emit(payload: dict) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="negkw-ops",
        description="Local paid search negative keyword and landing page CRO CLI.",
    )
    parser.add_argument("--version", action="version", version=f"negkw-ops {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_analysis_args(cmd: argparse.ArgumentParser) -> None:
        cmd.add_argument("input", help="search term CSV or JSON file, or - for stdin")
        cmd.add_argument("--existing", help="text file of existing negative keywords, one per line")
        cmd.add_argument("--min-cost", type=Decimal, default=Decimal("25"))
        cmd.add_argument("--max-cpa", type=Decimal, default=Decimal("100"))
        cmd.add_argument("--min-impressions", type=Decimal, default=Decimal("1000"))
        cmd.add_argument("--strict", action="store_true", help="exit 1 when warnings or flagged rows remain")

    p_neg = sub.add_parser("negatives", help="write negative keyword recommendations and reports")
    add_analysis_args(p_neg)
    p_neg.add_argument("--out", required=True, help="output directory")

    p_audit = sub.add_parser("audit", help="print the negative keyword report without writing files")
    add_analysis_args(p_audit)

    p_cro = sub.add_parser("cro", help="audit a local landing page HTML file")
    p_cro.add_argument("page", help="HTML file path")
    p_cro.add_argument("--out", help="write the JSON report to this file")
    p_cro.add_argument("--strict", action="store_true", help="exit 1 when any check fails")

    p_payback = sub.add_parser("payback", help="model monthly value and payback days")
    p_payback.add_argument("--hours-saved-monthly", type=Decimal, default=Decimal("14"))
    p_payback.add_argument("--hourly-rate", type=Decimal, default=Decimal("65"))
    p_payback.add_argument("--saas-monthly", type=Decimal, default=Decimal("0"))
    p_payback.add_argument("--pack-price", type=Decimal, default=Decimal("69"))

    args = parser.parse_args(argv)

    if args.command in ("negatives", "audit"):
        try:
            result = analyze(
                args.input,
                existing_path=args.existing,
                min_cost=args.min_cost,
                max_cpa=args.max_cpa,
                min_impressions=args.min_impressions,
            )
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        if args.command == "negatives":
            summary = write_negative_outputs(result, args.out)
            print(json.dumps(summary, sort_keys=True))
        else:
            _emit(result["report"])
        report = result["report"]
        if args.strict and (report["warnings_count"] or report["flagged_rows"]):
            return 1
        return 0

    if args.command == "cro":
        try:
            report = cro_audit(args.page)
        except OSError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        if args.out:
            Path(args.out).write_text(
                json.dumps(report, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
        _emit(report)
        if args.strict and report["findings"]:
            return 1
        return 0

    payload = payback(
        args.hours_saved_monthly,
        args.hourly_rate,
        args.saas_monthly,
        args.pack_price,
    )
    _emit(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
