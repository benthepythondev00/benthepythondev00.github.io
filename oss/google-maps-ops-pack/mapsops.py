#!/usr/bin/env python3
"""Google Maps Ops free starter: audit a Google Maps business snapshot CSV.

Zero-dependency Python 3.9+ CLI and local read-only JSON API. Reads a Google
Maps business export, validates every row, computes a profile completeness
score, category-and-city review and rating medians, review tiers, a screening
opportunity score, a next action and data-quality flags, then writes an
enriched CSV, a Markdown summary or JSON.

The paid Google Maps Ops Pack adds a START-HERE ZIP with an inactive 3-node
n8n change-review workflow for direction requests, 450 synthetic observations,
expected flags, a review worksheet, a time budget calculator and a setup guide.
The original archive remains as reference with empty workflow settings:
https://benthepythondev.gumroad.com/l/boyksz
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

VERSION = "1.0.0"
GUMROAD = "https://benthepythondev.gumroad.com/l/boyksz"
REPO = "https://github.com/benthepythondev00/google-maps-ops-pack-starter"
DOCS = "https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md"

REQUIRED_COLUMNS = ("place_id", "name", "city", "category", "rating", "review_count")
OPTIONAL_COLUMNS = ("state", "phone", "website", "address", "has_hours", "latitude", "longitude", "captured_at")

FLAG_ORDER = (
    "missing_phone",
    "missing_website",
    "missing_address",
    "missing_hours",
    "missing_coordinates",
    "missing_rating",
    "low_reviews",
    "no_reviews",
    "below_market_reviews",
    "rating_risk",
    "below_market_rating",
    "duplicate_phone",
    "duplicate_website",
)

PROFILE_POINTS = {
    "category": 10,
    "phone": 15,
    "website": 15,
    "address": 15,
    "has_hours": 10,
    "coordinates": 10,
    "state": 5,
    "rating": 10,
    "reviews": 10,
}

OPPORTUNITY_POINTS = {
    "missing_phone": 15,
    "missing_website": 15,
    "missing_address": 5,
    "missing_hours": 5,
    "missing_coordinates": 5,
    "no_reviews": 15,
    "low_reviews": 10,
    "below_market_reviews": 10,
    "rating_risk": 15,
    "below_market_rating": 5,
}

INPUT_SCHEMA = {
    "type": "object",
    "required": list(REQUIRED_COLUMNS),
    "properties": {
        "place_id": {"type": "string", "description": "Unique Google Maps place identifier. Duplicates are rejected."},
        "name": {"type": "string", "description": "Business name."},
        "city": {"type": "string", "description": "City name. Used with category for medians."},
        "category": {"type": "string", "description": "Primary Google Maps category. Used with city for medians."},
        "rating": {"type": ["number", "null"], "minimum": 1, "maximum": 5, "description": "Google Maps rating from 1.0 to 5.0. Blank when the place has no rating."},
        "review_count": {"type": "integer", "minimum": 0, "description": "Number of Google reviews."},
        "state": {"type": "string", "description": "State code or name. Optional."},
        "phone": {"type": "string", "description": "Phone number. Optional; blank adds missing_phone."},
        "website": {"type": "string", "description": "Website URL or host. Optional; blank adds missing_website."},
        "address": {"type": "string", "description": "Street address. Optional; blank adds missing_address."},
        "has_hours": {"type": "string", "description": "yes or no. Optional; anything other than yes adds missing_hours."},
        "latitude": {"type": "number", "minimum": -90, "maximum": 90, "description": "Latitude. Optional."},
        "longitude": {"type": "number", "minimum": -180, "maximum": 180, "description": "Longitude. Optional."},
        "captured_at": {"type": "string", "format": "date", "description": "Snapshot date (YYYY-MM-DD). Optional."},
    },
    "additionalProperties": True,
}

OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "Scored Google Maps business row",
    "type": "object",
    "required": list(REQUIRED_COLUMNS) + [
        "profile_score",
        "opportunity_score",
        "review_tier",
        "next_action",
        "flags",
    ],
    "properties": {
        "place_id": {"type": "string"},
        "name": {"type": "string"},
        "city": {"type": "string"},
        "category": {"type": "string"},
        "rating": {"type": ["number", "null"]},
        "review_count": {"type": "integer"},
        "state": {"type": ["string", "null"]},
        "phone": {"type": ["string", "null"]},
        "website": {"type": ["string", "null"]},
        "address": {"type": ["string", "null"]},
        "has_hours": {"type": "boolean"},
        "latitude": {"type": ["number", "null"]},
        "longitude": {"type": ["number", "null"]},
        "captured_at": {"type": ["string", "null"]},
        "category_city_median_reviews": {"type": "number"},
        "category_city_median_rating": {"type": ["number", "null"]},
        "profile_score": {"type": "integer", "minimum": 0, "maximum": 100},
        "reviews_gap": {"type": "number"},
        "rating_gap": {"type": ["number", "null"]},
        "review_tier": {"type": "string", "enum": ["none", "low", "building", "established", "authority"]},
        "opportunity_score": {"type": "integer", "minimum": 0, "maximum": 100},
        "next_action": {"type": "string", "enum": ["complete_profile", "reputation_response", "request_first_reviews", "grow_reviews", "monitor"]},
        "flags": {"type": "array", "items": {"type": "string"}},
    },
    "additionalProperties": True,
}

SCORED_COLUMNS = list(REQUIRED_COLUMNS) + list(OPTIONAL_COLUMNS) + [
    "category_city_median_reviews",
    "category_city_median_rating",
    "profile_score",
    "reviews_gap",
    "rating_gap",
    "review_tier",
    "opportunity_score",
    "next_action",
    "flags",
]


class ValidationError(ValueError):
    """Input CSV failed validation. line is the 1-based file line or None."""

    def __init__(self, message: str, line: int | None = None):
        self.line = line
        super().__init__(f"line {line}: {message}" if line else message)


def _round(value: Decimal, places: str) -> Decimal:
    return value.quantize(Decimal(places), rounding=ROUND_HALF_UP)


def _fmt(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, Decimal):
        value = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if value == value.to_integral_value():
            return str(int(value))
        return format(value.normalize(), "f")
    return str(value)


def _json_number(value, places: str = "0.01"):
    if value is None:
        return None
    if isinstance(value, Decimal):
        value = _round(value, places)
        if value == value.to_integral_value():
            return int(value)
        return float(value)
    return value


def _parse_decimal(raw, column: str, line: int, allow_blank: bool = False):
    text = ("" if raw is None else str(raw)).strip()
    if not text:
        if allow_blank:
            return None
        raise ValidationError(f"{column} is required", line)
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise ValidationError(f"{column} is not a number: {raw!r}", line) from None
    if not value.is_finite():
        raise ValidationError(f"{column} is not a finite number: {raw!r}", line)
    return value


def _parse_rating(raw, line: int):
    value = _parse_decimal(raw, "rating", line, allow_blank=True)
    if value is None:
        return None
    if value < Decimal("1") or value > Decimal("5"):
        raise ValidationError(f"rating must be between 1 and 5: {raw!r}", line)
    return value


def _parse_review_count(raw, line: int) -> int:
    value = _parse_decimal(raw, "review_count", line)
    if value < 0 or value != value.to_integral_value():
        raise ValidationError(f"review_count must be a non-negative integer: {raw!r}", line)
    return int(value)


def _parse_bool(raw, column: str, line: int) -> bool:
    text = ("" if raw is None else str(raw)).strip().lower()
    if text in ("yes", "y", "true", "1"):
        return True
    if text in ("", "no", "n", "false", "0"):
        return False
    raise ValidationError(f"{column} must be yes or no: {raw!r}", line)


def _parse_date(raw, column: str, line: int):
    text = ("" if raw is None else str(raw)).strip()
    if not text:
        return None
    try:
        from datetime import date

        date.fromisoformat(text)
    except ValueError:
        raise ValidationError(f"{column} must be YYYY-MM-DD: {raw!r}", line) from None
    if len(text) != 10:
        raise ValidationError(f"{column} must be YYYY-MM-DD: {raw!r}", line)
    return text


def _normalize_phone(raw: str) -> str:
    return re.sub(r"\D", "", raw)


def _normalize_website(raw: str, line: int) -> str:
    text = raw.strip()
    candidate = text if "://" in text else "https://" + text
    host = urlparse(candidate).hostname
    if not host or "." not in host:
        raise ValidationError(f"website is not a valid URL or host: {raw!r}", line)
    host = host.lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def parse_rows(reader: csv.DictReader) -> list[dict]:
    """Validate and normalize raw CSV rows. Raises ValidationError on the first bad row."""
    if not reader.fieldnames:
        raise ValidationError("CSV is missing a header row")
    fields = [str(f).strip() for f in reader.fieldnames]
    missing = [c for c in REQUIRED_COLUMNS if c not in fields]
    if missing:
        raise ValidationError("missing required column(s): " + ", ".join(missing))
    rows: list[dict] = []
    seen = set()
    for line_no, raw in enumerate(reader, start=2):
        if raw is None:
            continue
        row = {str(k).strip(): ("" if v is None else str(v).strip()) for k, v in raw.items() if k is not None}
        if not any(row.values()):
            continue
        place_id = row.get("place_id", "").strip()
        if not place_id:
            raise ValidationError("place_id is required", line_no)
        if place_id in seen:
            raise ValidationError(f"duplicate place_id: {place_id}", line_no)
        seen.add(place_id)
        for col in ("name", "city", "category"):
            if not row.get(col, "").strip():
                raise ValidationError(f"{col} is required", line_no)
        rating = _parse_rating(row.get("rating"), line_no)
        review_count = _parse_review_count(row.get("review_count"), line_no)
        has_hours = _parse_bool(row.get("has_hours"), "has_hours", line_no)
        latitude = _parse_decimal(row.get("latitude"), "latitude", line_no, allow_blank=True)
        longitude = _parse_decimal(row.get("longitude"), "longitude", line_no, allow_blank=True)
        if latitude is not None and (latitude < Decimal("-90") or latitude > Decimal("90")):
            raise ValidationError(f"latitude must be between -90 and 90: {row.get('latitude')!r}", line_no)
        if longitude is not None and (longitude < Decimal("-180") or longitude > Decimal("180")):
            raise ValidationError(f"longitude must be between -180 and 180: {row.get('longitude')!r}", line_no)
        phone = row.get("phone", "").strip() or None
        if phone is not None and len(_normalize_phone(phone)) < 7:
            raise ValidationError(f"phone must contain at least 7 digits: {row.get('phone')!r}", line_no)
        website = row.get("website", "").strip() or None
        website_host = _normalize_website(website, line_no) if website else None
        captured_at = _parse_date(row.get("captured_at"), "captured_at", line_no)
        rows.append({
            "raw": row,
            "line": line_no,
            "place_id": place_id,
            "name": row["name"].strip(),
            "city": row["city"].strip(),
            "category": row["category"].strip(),
            "rating": rating,
            "review_count": review_count,
            "state": row.get("state", "").strip() or None,
            "phone": phone,
            "website": website,
            "website_host": website_host,
            "address": row.get("address", "").strip() or None,
            "has_hours": has_hours,
            "latitude": latitude,
            "longitude": longitude,
            "captured_at": captured_at,
        })
    if not rows:
        raise ValidationError("CSV has no data rows")
    return rows


def _review_tier(count: int) -> str:
    if count == 0:
        return "none"
    if count < 10:
        return "low"
    if count < 50:
        return "building"
    if count < 200:
        return "established"
    return "authority"


def _median(values: list[Decimal]):
    if not values:
        return None
    return Decimal(statistics.median(values))


def score_rows(rows: list[dict], *, low_reviews: int = 10, rating_risk: Decimal = Decimal("4.0")) -> tuple[list[dict], dict]:
    """Compute medians, scores, flags, next action and the summary."""
    group_reviews: dict[tuple[str, str], list[Decimal]] = {}
    group_ratings: dict[tuple[str, str], list[Decimal]] = {}
    phone_counts: dict[str, int] = {}
    website_counts: dict[str, int] = {}
    for r in rows:
        key = (r["category"].lower(), r["city"].lower())
        group_reviews.setdefault(key, []).append(Decimal(r["review_count"]))
        if r["rating"] is not None:
            group_ratings.setdefault(key, []).append(r["rating"])
        if r["phone"]:
            norm = _normalize_phone(r["phone"])
            phone_counts[norm] = phone_counts.get(norm, 0) + 1
        if r["website_host"]:
            website_counts[r["website_host"]] = website_counts.get(r["website_host"], 0) + 1

    median_reviews = {key: _median(values) for key, values in group_reviews.items()}
    median_ratings = {key: _median(values) for key, values in group_ratings.items()}

    scored: list[dict] = []
    for r in rows:
        key = (r["category"].lower(), r["city"].lower())
        med_reviews = median_reviews[key]
        med_rating = median_ratings.get(key)
        reviews_gap = Decimal(r["review_count"]) - med_reviews
        rating_gap = None
        if r["rating"] is not None and med_rating is not None:
            rating_gap = r["rating"] - med_rating

        missing_phone = not r["phone"]
        missing_website = not r["website"]
        missing_address = not r["address"]
        missing_hours = not r["has_hours"]
        has_coords = r["latitude"] is not None and r["longitude"] is not None
        missing_coordinates = not has_coords
        missing_rating = r["rating"] is None
        no_reviews = r["review_count"] == 0
        low_reviews_flag = r["review_count"] < low_reviews
        below_market_reviews = Decimal(r["review_count"]) < med_reviews
        rating_risk_flag = r["rating"] is not None and r["rating"] < rating_risk and r["review_count"] >= 5
        below_market_rating = r["rating"] is not None and med_rating is not None and r["rating"] < med_rating
        duplicate_phone = bool(r["phone"]) and phone_counts[_normalize_phone(r["phone"])] > 1
        duplicate_website = bool(r["website_host"]) and website_counts[r["website_host"]] > 1

        flags: list[str] = []
        if missing_phone:
            flags.append("missing_phone")
        if missing_website:
            flags.append("missing_website")
        if missing_address:
            flags.append("missing_address")
        if missing_hours:
            flags.append("missing_hours")
        if missing_coordinates:
            flags.append("missing_coordinates")
        if missing_rating:
            flags.append("missing_rating")
        if low_reviews_flag:
            flags.append("low_reviews")
        if no_reviews:
            flags.append("no_reviews")
        if below_market_reviews:
            flags.append("below_market_reviews")
        if rating_risk_flag:
            flags.append("rating_risk")
        if below_market_rating:
            flags.append("below_market_rating")
        if duplicate_phone:
            flags.append("duplicate_phone")
        if duplicate_website:
            flags.append("duplicate_website")
        flags = [f for f in FLAG_ORDER if f in flags]

        profile_score = 0
        if r["category"]:
            profile_score += PROFILE_POINTS["category"]
        if r["phone"]:
            profile_score += PROFILE_POINTS["phone"]
        if r["website"]:
            profile_score += PROFILE_POINTS["website"]
        if r["address"]:
            profile_score += PROFILE_POINTS["address"]
        if r["has_hours"]:
            profile_score += PROFILE_POINTS["has_hours"]
        if has_coords:
            profile_score += PROFILE_POINTS["coordinates"]
        if r["state"]:
            profile_score += PROFILE_POINTS["state"]
        if r["rating"] is not None:
            profile_score += PROFILE_POINTS["rating"]
        if r["review_count"] > 0:
            profile_score += PROFILE_POINTS["reviews"]

        opportunity_score = 0
        for flag in flags:
            opportunity_score += OPPORTUNITY_POINTS.get(flag, 0)
        opportunity_score = min(opportunity_score, 100)

        if missing_phone or missing_website or missing_address or missing_hours or missing_coordinates:
            next_action = "complete_profile"
        elif rating_risk_flag:
            next_action = "reputation_response"
        elif no_reviews:
            next_action = "request_first_reviews"
        elif low_reviews_flag or below_market_reviews:
            next_action = "grow_reviews"
        else:
            next_action = "monitor"

        out = dict(r["raw"])
        out.update({
            "place_id": r["place_id"],
            "name": r["name"],
            "city": r["city"],
            "category": r["category"],
            "rating": "" if r["rating"] is None else _fmt(r["rating"]),
            "review_count": str(r["review_count"]),
            "state": r["state"] or "",
            "phone": r["phone"] or "",
            "website": r["website"] or "",
            "address": r["address"] or "",
            "has_hours": "yes" if r["has_hours"] else "no",
            "latitude": "" if r["latitude"] is None else _fmt(r["latitude"]),
            "longitude": "" if r["longitude"] is None else _fmt(r["longitude"]),
            "captured_at": r["captured_at"] or "",
            "category_city_median_reviews": _fmt(med_reviews),
            "category_city_median_rating": _fmt(med_rating),
            "profile_score": str(profile_score),
            "reviews_gap": _fmt(reviews_gap),
            "rating_gap": _fmt(rating_gap),
            "review_tier": _review_tier(r["review_count"]),
            "opportunity_score": str(opportunity_score),
            "next_action": next_action,
            "flags": ",".join(flags),
        })
        scored.append({
            "csv": out,
            "json": {
                "place_id": r["place_id"],
                "name": r["name"],
                "city": r["city"],
                "category": r["category"],
                "rating": _json_number(r["rating"]),
                "review_count": r["review_count"],
                "state": r["state"],
                "phone": r["phone"],
                "website": r["website"],
                "address": r["address"],
                "has_hours": r["has_hours"],
                "latitude": _json_number(r["latitude"]),
                "longitude": _json_number(r["longitude"]),
                "captured_at": r["captured_at"],
                "category_city_median_reviews": _json_number(med_reviews),
                "category_city_median_rating": _json_number(med_rating),
                "profile_score": profile_score,
                "reviews_gap": _json_number(reviews_gap),
                "rating_gap": _json_number(rating_gap),
                "review_tier": _review_tier(r["review_count"]),
                "opportunity_score": opportunity_score,
                "next_action": next_action,
                "flags": flags,
            },
        })

    flag_counts = {flag: 0 for flag in FLAG_ORDER}
    for s in scored:
        for flag in s["json"]["flags"]:
            flag_counts[flag] += 1
    flag_counts = {k: v for k, v in flag_counts.items() if v}

    ratings = [r["rating"] for r in rows if r["rating"] is not None]
    review_values = [Decimal(r["review_count"]) for r in rows]
    profile_scores = [s["json"]["profile_score"] for s in scored]

    groups = []
    for key in sorted(group_reviews):
        group_rows = [s["json"] for s in scored if (s["json"]["category"].lower(), s["json"]["city"].lower()) == key]
        group_med_rating = median_ratings.get(key)
        groups.append({
            "category": group_rows[0]["category"],
            "city": group_rows[0]["city"],
            "businesses": len(group_rows),
            "median_reviews": _json_number(median_reviews[key]),
            "median_rating": _json_number(group_med_rating),
            "average_profile_score": round(sum(r["profile_score"] for r in group_rows) / len(group_rows), 1),
        })

    opportunities = sorted(
        (s["json"] for s in scored if s["json"]["opportunity_score"] > 0),
        key=lambda s: (-s["opportunity_score"], s["place_id"]),
    )
    top_opportunities = [
        {
            "place_id": s["place_id"],
            "name": s["name"],
            "city": s["city"],
            "category": s["category"],
            "opportunity_score": s["opportunity_score"],
            "next_action": s["next_action"],
            "flags": s["flags"],
        }
        for s in opportunities[:5]
    ]

    summary = {
        "businesses_scored": len(scored),
        "cities": len({r["city"].lower() for r in rows}),
        "categories": len({r["category"].lower() for r in rows}),
        "average_rating": round(float(sum(ratings) / len(ratings)), 2) if ratings else None,
        "total_reviews": int(sum(r["review_count"] for r in rows)),
        "median_reviews": _json_number(_median(review_values)),
        "average_profile_score": round(sum(profile_scores) / len(profile_scores), 1),
        "flag_counts": flag_counts,
        "group_summary": groups,
        "top_opportunities": top_opportunities,
    }
    return scored, summary


def _fmt_rating(value) -> str:
    return "n/a" if value is None else f"{float(value):.2f}"


def render_markdown(summary: dict) -> str:
    avg_rating = "n/a" if summary["average_rating"] is None else f"{summary['average_rating']:.2f}"
    lines = [
        "# Google Maps business snapshot summary",
        "",
        f"- Businesses scored: {summary['businesses_scored']}",
        f"- Cities covered: {summary['cities']}",
        f"- Categories covered: {summary['categories']}",
        f"- Average rating: {avg_rating}",
        f"- Total reviews: {summary['total_reviews']}",
        f"- Median reviews per business: {_fmt(Decimal(str(summary['median_reviews'])))}",
        f"- Average profile score: {summary['average_profile_score']:.1f}",
        "",
        "## Flags",
        "",
    ]
    if summary["flag_counts"]:
        for flag, count in summary["flag_counts"].items():
            lines.append(f"- {flag}: {count}")
    else:
        lines.append("- None at the current thresholds.")
    lines += ["", "## Category and city groups", ""]
    lines.append("| Category | City | Businesses | Median reviews | Median rating | Avg profile score |")
    lines.append("| --- | --- | ---: | ---: | ---: | ---: |")
    for g in summary["group_summary"]:
        lines.append(
            f"| {g['category']} | {g['city']} | {g['businesses']} | "
            f"{_fmt(Decimal(str(g['median_reviews'])))} | {_fmt_rating(g['median_rating'])} | "
            f"{g['average_profile_score']:.1f} |"
        )
    if summary["top_opportunities"]:
        lines += ["", "## Top opportunities", ""]
        for s in summary["top_opportunities"]:
            flags = ", ".join(s["flags"]) if s["flags"] else "none"
            lines.append(
                f"- {s['place_id']} ({s['name']}, {s['city']}): score {s['opportunity_score']}, "
                f"next {s['next_action']} [{flags}]"
            )
    lines += ["", "Rows are scored from the CSV you supplied. Sample rows are fictional."]
    return "\n".join(lines) + "\n"


def load_csv(path: str | Path, **opts):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        rows = parse_rows(reader)
    return score_rows(rows, **opts)


def write_csv(path: str | Path, scored: list[dict]) -> None:
    p = Path(path)
    if p.parent and str(p.parent) not in ("", "."):
        p.parent.mkdir(parents=True, exist_ok=True)
    columns = list(SCORED_COLUMNS)
    extras = []
    for s in scored:
        for key in s["csv"]:
            if key not in columns and key not in extras:
                extras.append(key)
    columns += extras
    with open(p, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for s in scored:
            writer.writerow(s["csv"])


def write_text(path: str | Path, text: str) -> None:
    p = Path(path)
    if p.parent and str(p.parent) not in ("", "."):
        p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def build_json(scored: list[dict], summary: dict) -> dict:
    return {"summary": summary, "count": len(scored), "businesses": [s["json"] for s in scored]}


def make_handler(scored: list[dict], summary: dict):
    class Handler(BaseHTTPRequestHandler):
        server_version = "google-maps-ops/" + VERSION

        def log_message(self, fmt, *args):  # keep normal server output quiet
            return

        def _send(self, status: int, payload: dict) -> None:
            body = json.dumps(payload, indent=2).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):  # noqa: N802
            path = urlparse(self.path).path.rstrip("/") or "/"
            if path == "/health":
                return self._send(200, {"status": "ok", "service": "google-maps-ops", "version": VERSION})
            if path == "/schema":
                return self._send(200, {"input_schema": INPUT_SCHEMA, "output_schema": OUTPUT_SCHEMA})
            if path == "/summary":
                return self._send(200, summary)
            if path == "/businesses":
                return self._send(200, {"count": len(scored), "businesses": [s["json"] for s in scored]})
            if path.startswith("/businesses/"):
                place_id = unquote(path[len("/businesses/"):])
                for s in scored:
                    if s["json"]["place_id"] == place_id:
                        return self._send(200, s["json"])
                return self._send(404, {"error": "not_found", "place_id": place_id})
            return self._send(404, {"error": "not_found", "path": path})

    return Handler


def serve_csv(path: str | Path, host: str = "127.0.0.1", port: int = 8765, **opts):
    scored, summary = load_csv(path, **opts)
    server = ThreadingHTTPServer((host, port), make_handler(scored, summary))
    print(f"Serving {len(scored)} businesses on http://{host}:{port} (Ctrl+C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def _opts(args) -> dict:
    return {
        "low_reviews": int(args.low_reviews),
        "rating_risk": Decimal(str(args.rating_risk)),
    }


def _threshold_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--low-reviews", type=int, default=10, help="Review count below which a row gets low_reviews (default 10)")
    parser.add_argument("--rating-risk", default="4.0", help="Rating below which a rated row with 5+ reviews gets rating_risk (default 4.0)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mapsops.py",
        description="Audit a Google Maps business snapshot CSV: profile completeness, category and city medians, review tiers, next action and flags. Run 'mapsops.py serve <csv>' for the local HTTP API.",
    )
    parser.add_argument("csv_path", nargs="?", help="Google Maps business snapshot CSV to audit")
    parser.add_argument("--csv", dest="csv_out", help="Write the enriched business table")
    parser.add_argument("--md", dest="md_out", help="Write the Markdown summary")
    parser.add_argument("--json", dest="json_out", help="Write scored rows and summary as JSON")
    _threshold_args(parser)
    parser.add_argument("--quiet", action="store_true", help="Do not print the Markdown summary")
    return parser


def build_serve_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mapsops.py serve", description="Serve scored Google Maps businesses from a local read-only HTTP API.")
    parser.add_argument("csv_path", help="Google Maps business snapshot CSV to serve")
    parser.add_argument("--port", type=int, default=8765, help="Port (default 8765)")
    parser.add_argument("--host", default="127.0.0.1", help="Bind address (default 127.0.0.1)")
    _threshold_args(parser)
    return parser


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "serve":
        args = build_serve_parser().parse_args(argv[1:])
        try:
            serve_csv(args.csv_path, host=args.host, port=args.port, **_opts(args))
        except ValidationError as exc:
            print(f"Invalid CSV: {exc}", file=sys.stderr)
            return 2
        except OSError as exc:
            print(f"Cannot serve: {exc}", file=sys.stderr)
            return 1
        return 0
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.csv_path:
        parser.print_help(sys.stderr)
        return 2
    try:
        scored, summary = load_csv(args.csv_path, **_opts(args))
    except ValidationError as exc:
        print(f"Invalid CSV: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Cannot read CSV: {exc}", file=sys.stderr)
        return 2
    if args.csv_out:
        write_csv(args.csv_out, scored)
    if args.json_out:
        write_text(args.json_out, json.dumps(build_json(scored, summary), indent=2) + "\n")
    md = render_markdown(summary)
    if args.md_out:
        write_text(args.md_out, md)
    if not args.quiet:
        sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
