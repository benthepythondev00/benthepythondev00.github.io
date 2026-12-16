#!/usr/bin/env python3
"""Free MIT-licensed CLI and local read-only JSON API for Facebook profile operations.

Normalizes a Facebook Page or profile export (CSV or JSON) into a clean worklist:
validates rows, maps header aliases, merges duplicates, scores profile completeness,
computes engagement rate and emits operational flags plus a JSON summary.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import re
import sys
import urllib.parse
from datetime import date, datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

VERSION = "1.0.0"
PRODUCT_NAME = "Facebook Profile Ops Pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/kltowm"
PRODUCT_PRICE_USD = 59

COLUMNS = [
    "profile_id",
    "profile_name",
    "username",
    "profile_url",
    "category",
    "source",
    "followers",
    "likes",
    "posts_count",
    "avg_post_reactions",
    "avg_post_comments",
    "avg_post_shares",
    "verified",
    "website",
    "contact_email",
    "phone",
    "last_post_date",
    "captured_at",
    "currency",
    "avg_interactions",
    "engagement_rate_pct",
    "days_since_last_post",
    "completeness_score",
    "grade",
    "flags",
    "notes",
]

FLAGS = [
    "missing_profile_url",
    "missing_username",
    "missing_category",
    "missing_followers",
    "missing_engagement_metrics",
    "low_engagement",
    "missing_contact",
    "no_post_date",
    "stale_profile",
    "inactive_profile",
    "unverified_profile",
    "invalid_email",
    "invalid_website",
]

WEIGHTS = {
    "profile_url": 15,
    "username": 10,
    "category": 10,
    "followers_gt_0": 10,
    "posts_count_gt_0": 5,
    "contact_channel": 15,
    "active_within_30_days": 15,
    "engagement_metrics": 10,
    "verified": 10,
}

ALIASES = {
    "profile_id": ("profile_id", "id", "page_id", "entity_id", "profile", "user_id"),
    "profile_name": ("profile_name", "name", "entity_name", "page_name", "full_name"),
    "username": ("username", "handle", "profile_username", "userhandle", "screen_name"),
    "profile_url": ("profile_url", "url", "page_url", "link", "profile_link", "fb_url"),
    "category": ("category", "page_category", "type", "industry"),
    "source": ("source", "origin", "channel", "list"),
    "followers": ("followers", "followers_count", "fans", "fan_count", "follower_count", "metric_value"),
    "likes": ("likes", "likes_count", "like_count"),
    "posts_count": ("posts_count", "posts", "post_count", "total_posts"),
    "avg_post_reactions": ("avg_post_reactions", "avg_reactions", "avg_reacts", "reactions_avg"),
    "avg_post_comments": ("avg_post_comments", "avg_comments", "comments_avg"),
    "avg_post_shares": ("avg_post_shares", "avg_shares", "shares_avg"),
    "verified": ("verified", "is_verified", "verification"),
    "website": ("website", "website_url", "site", "web_url"),
    "contact_email": ("contact_email", "email", "business_email", "email_address"),
    "phone": ("phone", "phone_number", "tel", "telephone"),
    "last_post_date": ("last_post_date", "last_posted_at", "last_post", "latest_post", "last_activity_date"),
    "captured_at": ("captured_at", "captured", "snapshot_date", "snapshot_at", "as_of_date", "date"),
    "currency": ("currency", "curr"),
    "notes": ("notes", "note", "remark", "comments"),
}

HEADER_TO_CANONICAL = {}
for canonical, aliases in ALIASES.items():
    for alias in aliases:
        HEADER_TO_CANONICAL[re.sub(r"[^a-z0-9]+", "", alias.lower())] = canonical

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


class InputError(Exception):
    pass


class RowError(Exception):
    pass


def _header_key(name):
    return re.sub(r"[^a-z0-9]+", "", str(name or "").lower())


def _parse_count(value, field, line):
    if value is None:
        return None
    text = str(value).strip().replace(",", "").replace("_", "")
    if not text:
        return None
    try:
        number = float(text)
    except ValueError:
        raise RowError(f"line {line}: invalid {field} '{value}'")
    if not math.isfinite(number) or number < 0:
        raise RowError(f"line {line}: {field} must be a non-negative number, got '{value}'")
    if abs(number - round(number)) > 1e-9:
        raise RowError(f"line {line}: {field} must be a whole number, got '{value}'")
    return int(round(number))


def _parse_number(value, field, line):
    if value is None:
        return None
    text = str(value).strip().replace(",", "").replace("_", "")
    if not text:
        return None
    try:
        number = float(text)
    except ValueError:
        raise RowError(f"line {line}: invalid {field} '{value}'")
    if not math.isfinite(number) or number < 0:
        raise RowError(f"line {line}: {field} must be a non-negative number, got '{value}'")
    return number


def _parse_date(value, field, line):
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    token = text[:10]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", token):
        raise RowError(f"line {line}: invalid {field} '{value}', expected YYYY-MM-DD")
    try:
        return date.fromisoformat(token)
    except ValueError:
        raise RowError(f"line {line}: invalid {field} '{value}', expected YYYY-MM-DD")


def _parse_verified(value):
    text = str(value or "").strip().lower()
    if text in ("yes", "y", "true", "1", "verified"):
        return "yes", False
    if text in ("", "no", "n", "false", "0", "unverified", "not verified"):
        return "no", False
    return "unknown", True


def _slug(value):
    slug = re.sub(r"[^a-z0-9]+", "-", str(value or "").strip().lower()).strip("-")
    return slug or "profile"


def normalize_profile_url(value, line):
    text = str(value or "").strip()
    if not text:
        return None
    if any(ch.isspace() for ch in text):
        raise RowError(f"line {line}: invalid profile_url '{value}'")
    if not re.match(r"^https?://", text, re.I):
        text = "https://" + text
    parts = urllib.parse.urlsplit(text)
    host = (parts.hostname or "").lower()
    if "." not in host:
        raise RowError(f"line {line}: invalid profile_url '{value}'")
    path = parts.path.rstrip("/")
    if host == "facebook.com" or host.endswith(".facebook.com"):
        host = "www.facebook.com"
        path = path.lower()
    return f"https://{host}{path}"


def _url_key(url):
    parts = urllib.parse.urlsplit(url)
    host = (parts.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return f"{host}{parts.path.rstrip('/').lower()}"


def valid_email(value):
    text = str(value or "").strip()
    return bool(text) and bool(EMAIL_RE.match(text))


def valid_website(value):
    text = str(value or "").strip()
    if not text or any(ch.isspace() for ch in text):
        return False
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", text):
        scheme = text.split("://", 1)[0].lower()
        if scheme not in ("http", "https"):
            return False
    else:
        text = "https://" + text
    parts = urllib.parse.urlsplit(text)
    host = (parts.hostname or "").lower()
    return "." in host and not host.startswith(".") and not host.endswith(".")


def grade_for(score):
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    if score >= 40:
        return "D"
    return "F"


def load_rows(path):
    if path == "-":
        text = sys.stdin.read()
        suffix = ""
    else:
        source = Path(path)
        if not source.is_file():
            raise InputError(f"input file not found: {path}")
        text = source.read_text(encoding="utf-8-sig")
        suffix = source.suffix.lower()
    if not text.strip():
        raise InputError("input is empty")
    looks_json = suffix == ".json" or text.lstrip()[:1] in ("[", "{")
    if looks_json:
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise InputError(f"invalid JSON: {exc}")
        if isinstance(data, dict):
            rows = None
            for key in ("rows", "profiles", "items", "data", "records"):
                if isinstance(data.get(key), list):
                    rows = data[key]
                    break
            if rows is None:
                raise InputError("JSON object needs a rows, profiles, items, data or records array")
        elif isinstance(data, list):
            rows = data
        else:
            raise InputError("JSON input must be a list or an object with a rows array")
        result = []
        for index, row in enumerate(rows, start=1):
            if not isinstance(row, dict):
                raise InputError(f"JSON row {index} is not an object")
            result.append((index, row))
        if not result:
            raise InputError("input has no rows")
        return result
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise InputError("CSV needs a header row")
    result = []
    for row in reader:
        if all(not str(v or "").strip() for v in row.values()):
            continue
        result.append((reader.line_num, row))
    if not result:
        raise InputError("input has no rows")
    return result


def normalize_row(raw, line, warnings):
    values = {}
    extras = {}
    for key, value in raw.items():
        if key is None:
            continue
        canonical = HEADER_TO_CANONICAL.get(_header_key(key))
        if canonical:
            values[canonical] = "" if value is None else str(value).strip()
        else:
            extras[str(key)] = "" if value is None else value
    rec = {name: values.get(name, "") for name in ALIASES}
    rec["extras"] = extras
    rec["_line"] = line
    rec["_warnings"] = []

    rec["profile_url"] = normalize_profile_url(rec["profile_url"], line) or ""
    rec["username"] = rec["username"].lstrip("@").strip()
    rec["followers"] = _parse_count(rec["followers"], "followers", line)
    rec["likes"] = _parse_count(rec["likes"], "likes", line)
    rec["posts_count"] = _parse_count(rec["posts_count"], "posts_count", line)
    rec["avg_post_reactions"] = _parse_number(rec["avg_post_reactions"], "avg_post_reactions", line)
    rec["avg_post_comments"] = _parse_number(rec["avg_post_comments"], "avg_post_comments", line)
    rec["avg_post_shares"] = _parse_number(rec["avg_post_shares"], "avg_post_shares", line)
    verified, unknown_verified = _parse_verified(rec["verified"])
    rec["verified"] = verified
    if unknown_verified:
        rec["_warnings"].append({
            "row": line,
            "code": "unknown_verified",
            "field": "verified",
            "value": values.get("verified", ""),
        })
    rec["last_post_date"] = _parse_date(rec["last_post_date"], "last_post_date", line)
    rec["captured_at"] = _parse_date(rec["captured_at"], "captured_at", line)

    original_id = rec["profile_id"]
    has_identifier = any(rec[key] for key in ("profile_id", "username", "profile_url", "profile_name"))
    if not has_identifier:
        raise RowError(
            f"line {line}: row needs at least one of profile_id, username, profile_url or profile_name"
        )
    keys = []
    if rec["profile_url"]:
        keys.append("url:" + _url_key(rec["profile_url"]))
    if rec["username"]:
        keys.append("username:" + rec["username"].lower())
    if original_id:
        keys.append("id:" + original_id.lower())
    if not keys and rec["profile_name"]:
        keys.append("name:" + rec["profile_name"].lower())
    rec["_keys"] = keys
    if not original_id:
        if rec["username"]:
            derived = _slug(rec["username"])
        elif rec["profile_url"]:
            derived = _slug(urllib.parse.urlsplit(rec["profile_url"]).path.rsplit("/", 1)[-1])
        else:
            derived = _slug(rec["profile_name"])
        rec["profile_id"] = derived
        rec["_warnings"].append({
            "row": line,
            "code": "derived_profile_id",
            "field": "profile_id",
            "value": derived,
        })
    warnings.extend(rec["_warnings"])
    return rec


def enrich(rec, as_of, low_threshold):
    avg_parts = [
        rec["avg_post_reactions"],
        rec["avg_post_comments"],
        rec["avg_post_shares"],
    ]
    avg_interactions = None
    if any(part is not None for part in avg_parts):
        avg_interactions = round(sum(part for part in avg_parts if part is not None), 2)
    followers = rec["followers"]
    engagement = None
    if followers and followers > 0 and avg_interactions is not None:
        engagement = round(avg_interactions / followers * 100, 2)

    days_since = None
    if rec["last_post_date"] is not None:
        days_since = (as_of - rec["last_post_date"]).days

    email_valid = valid_email(rec["contact_email"]) if rec["contact_email"] else None
    website_valid = valid_website(rec["website"]) if rec["website"] else None
    has_contact = bool(rec["phone"]) or email_valid is True or website_valid is True

    score = 0
    if rec["profile_url"]:
        score += WEIGHTS["profile_url"]
    if rec["username"]:
        score += WEIGHTS["username"]
    if rec["category"]:
        score += WEIGHTS["category"]
    if followers and followers > 0:
        score += WEIGHTS["followers_gt_0"]
    if rec["posts_count"] and rec["posts_count"] > 0:
        score += WEIGHTS["posts_count_gt_0"]
    if has_contact:
        score += WEIGHTS["contact_channel"]
    if days_since is not None and days_since <= 30:
        score += WEIGHTS["active_within_30_days"]
    if followers and followers > 0 and avg_interactions is not None:
        score += WEIGHTS["engagement_metrics"]
    if rec["verified"] == "yes":
        score += WEIGHTS["verified"]

    flags = []
    if not rec["profile_url"]:
        flags.append("missing_profile_url")
    if not rec["username"]:
        flags.append("missing_username")
    if not rec["category"]:
        flags.append("missing_category")
    if not followers or followers <= 0:
        flags.append("missing_followers")
    if not (followers and followers > 0 and avg_interactions is not None):
        flags.append("missing_engagement_metrics")
    if engagement is not None and engagement < low_threshold:
        flags.append("low_engagement")
    if not has_contact:
        flags.append("missing_contact")
    if rec["last_post_date"] is None:
        flags.append("no_post_date")
    elif days_since is not None and days_since > 90:
        flags.append("inactive_profile")
    elif days_since is not None and days_since > 30:
        flags.append("stale_profile")
    if rec["verified"] != "yes":
        flags.append("unverified_profile")
    if email_valid is False:
        flags.append("invalid_email")
    if website_valid is False:
        flags.append("invalid_website")

    rec["avg_interactions"] = avg_interactions
    rec["engagement_rate_pct"] = engagement
    rec["days_since_last_post"] = days_since
    rec["completeness_score"] = score
    rec["grade"] = grade_for(score)
    rec["flags_list"] = flags
    rec["flags"] = ",".join(flags)
    rec["_has_valid_email"] = email_valid is True
    rec["_has_valid_website"] = website_valid is True
    rec["last_post_date"] = rec["last_post_date"].isoformat() if rec["last_post_date"] else ""
    rec["captured_at"] = rec["captured_at"].isoformat() if rec["captured_at"] else ""
    return rec


def build_report(accepted, duplicates, warnings, rows_read, as_of):
    grade_counts = {grade: 0 for grade in ("A", "B", "C", "D", "F")}
    flag_counts = {}
    engagement_values = []
    for rec in accepted:
        grade_counts[rec["grade"]] += 1
        for flag in rec["flags_list"]:
            flag_counts[flag] = flag_counts.get(flag, 0) + 1
        if rec["engagement_rate_pct"] is not None:
            engagement_values.append(rec["engagement_rate_pct"])
    avg_score = round(sum(r["completeness_score"] for r in accepted) / len(accepted), 1) if accepted else 0.0
    avg_engagement = round(sum(engagement_values) / len(engagement_values), 2) if engagement_values else None
    report = {
        "as_of": as_of.isoformat(),
        "product": {
            "name": PRODUCT_NAME,
            "url": PRODUCT_URL,
            "price_usd": PRODUCT_PRICE_USD,
        },
        "rows_read": rows_read,
        "profiles_accepted": len(accepted),
        "duplicates_dropped": len(duplicates),
        "warnings_count": len(warnings),
        "average_completeness_score": avg_score,
        "average_engagement_rate_pct": avg_engagement,
        "grade_counts": grade_counts,
        "flag_counts": dict(sorted(flag_counts.items())),
        "warnings": warnings,
    }
    return report


def compute_dataset(path, as_of=None, low_threshold=1.0):
    rows = load_rows(path)
    warnings = []
    normalized = []
    errors = []
    for line, raw in rows:
        try:
            normalized.append(normalize_row(raw, line, warnings))
        except RowError as exc:
            errors.append(str(exc))
    if errors:
        raise RowError("\n".join(errors))
    if as_of is None:
        capture_dates = [rec["captured_at"] for rec in normalized if rec["captured_at"] is not None]
        as_of = max(capture_dates) if capture_dates else datetime.now(timezone.utc).date()
    elif isinstance(as_of, str):
        as_of = _parse_date(as_of, "--as-of", 0)
    if not isinstance(as_of, date):
        raise InputError("as_of must be a date")
    as_of = as_of or datetime.now(timezone.utc).date()

    accepted = []
    duplicates = []
    seen = {}
    used_ids = set()
    for rec in normalized:
        matched_key = None
        matched_on = None
        kept_id = None
        for key in rec["_keys"]:
            if key in seen:
                matched_key = key
                kept_id = seen[key]
                matched_on = key.split(":", 1)[0]
                break
        if matched_key is not None:
            duplicates.append({
                "row": rec["_line"],
                "profile_id": rec["profile_id"],
                "profile_name": rec["profile_name"],
                "kept_profile_id": kept_id,
                "matched_on": matched_on,
            })
            continue
        base_id = rec["profile_id"]
        profile_id = base_id
        suffix = 2
        while profile_id in used_ids:
            profile_id = f"{base_id}-{suffix}"
            suffix += 1
        rec["profile_id"] = profile_id
        used_ids.add(profile_id)
        for key in rec["_keys"]:
            seen.setdefault(key, profile_id)
        accepted.append(enrich(rec, as_of, low_threshold))

    report = build_report(accepted, duplicates, warnings, len(rows), as_of)
    return {"as_of": as_of, "profiles": accepted, "duplicates": duplicates, "warnings": warnings, "report": report}


def write_outputs(dataset, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    accepted = dataset["profiles"]

    extra_headers = []
    for rec in accepted:
        for key in rec["extras"]:
            if key not in extra_headers:
                extra_headers.append(key)
    columns = COLUMNS + extra_headers

    enriched_path = out / "profiles_enriched.csv"
    with enriched_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for rec in accepted:
            row = {name: rec.get(name, "") for name in COLUMNS}
            for key in extra_headers:
                row[key] = rec["extras"].get(key, "")
            writer.writerow(row)

    jsonl_path = out / "profiles.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as handle:
        for rec in accepted:
            record = {name: rec.get(name, "") for name in COLUMNS if name != "flags"}
            record["flags"] = rec["flags_list"]
            record["extra"] = rec["extras"]
            handle.write(json.dumps(record, sort_keys=True) + "\n")

    notion_path = out / "notion_handoff.csv"
    with notion_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow([
            "Profile",
            "Username",
            "Category",
            "Followers",
            "Engagement Rate %",
            "Completeness %",
            "Grade",
            "Flags",
            "Profile URL",
        ])
        for rec in accepted:
            writer.writerow([
                rec["profile_name"],
                rec["username"],
                rec["category"],
                "" if rec["followers"] is None else rec["followers"],
                "" if rec["engagement_rate_pct"] is None else f"{rec['engagement_rate_pct']:.2f}",
                rec["completeness_score"],
                rec["grade"],
                rec["flags"],
                rec["profile_url"],
            ])

    duplicates_path = out / "duplicates.csv"
    with duplicates_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["row", "profile_id", "profile_name", "kept_profile_id", "matched_on"])
        for dup in dataset["duplicates"]:
            writer.writerow([
                dup["row"],
                dup["profile_id"],
                dup["profile_name"],
                dup["kept_profile_id"],
                dup["matched_on"],
            ])

    report = dataset["report"]
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (out / "report.md").write_text(render_markdown(report), encoding="utf-8")
    return {
        "accepted": len(accepted),
        "duplicates": len(dataset["duplicates"]),
        "out": str(out),
        "rows_read": report["rows_read"],
        "warnings_count": report["warnings_count"],
    }


def render_markdown(report):
    flags = report["flag_counts"]
    grades = report["grade_counts"]
    engagement = report["average_engagement_rate_pct"]
    lines = [
        "# Facebook Profile Ops Summary",
        "",
        f"- As of: {report['as_of']}",
        f"- Rows read: {report['rows_read']}",
        f"- Profiles accepted: {report['profiles_accepted']}",
        f"- Duplicates dropped: {report['duplicates_dropped']}",
        f"- Warnings: {report['warnings_count']}",
        f"- Average completeness: {report['average_completeness_score']} / 100",
        f"- Average engagement rate: {'n/a' if engagement is None else str(engagement) + '%'}",
        f"- Grade mix: A {grades['A']}, B {grades['B']}, C {grades['C']}, D {grades['D']}, F {grades['F']}",
        f"- Low engagement: {flags.get('low_engagement', 0)}",
        f"- Missing contact: {flags.get('missing_contact', 0)}",
        f"- Stale 31-90 days: {flags.get('stale_profile', 0)}",
        f"- Inactive 90+ days: {flags.get('inactive_profile', 0)}",
        f"- Unverified: {flags.get('unverified_profile', 0)}",
        "",
        "Computed from the CSV or JSON you supplied. Sample rows are fictional.",
        "",
        f"Paid pack: {PRODUCT_NAME} at ${PRODUCT_PRICE_USD} one time: {PRODUCT_URL}",
    ]
    return "\n".join(lines) + "\n"


def payback_values(hours_saved_weekly, hourly_rate, saas_monthly, pack_price):
    monthly_hours = hours_saved_weekly * 52 / 12
    monthly_value = monthly_hours * hourly_rate + saas_monthly
    payback_days = pack_price / (monthly_value / 30) if monthly_value > 0 else None
    first_year_net = monthly_value * 12 - pack_price
    return {
        "hours_saved_weekly": hours_saved_weekly,
        "hourly_rate": hourly_rate,
        "saas_monthly": saas_monthly,
        "pack_price": pack_price,
        "monthly_value": round(monthly_value, 2),
        "payback_days": round(payback_days, 2) if payback_days is not None else None,
        "first_year_net": round(first_year_net, 2),
    }


def schema_document():
    return {
        "version": VERSION,
        "input_columns_required_any_of": ["profile_id", "username", "profile_url", "profile_name"],
        "columns": COLUMNS,
        "flags": FLAGS,
        "weights": WEIGHTS,
        "grades": {"A": "90-100", "B": "75-89", "C": "60-74", "D": "40-59", "F": "below 40"},
        "formulas": {
            "avg_interactions": "sum of non-blank avg_post_reactions, avg_post_comments and avg_post_shares",
            "engagement_rate_pct": "avg_interactions / followers * 100, blank when followers is 0 or missing",
            "days_since_last_post": "as_of - last_post_date in days",
            "completeness_score": "sum of weights for present profile fields, active within 30 days and verified",
        },
        "aliases": {key: list(value) for key, value in ALIASES.items()},
    }


def filter_profiles(profiles, query):
    def single(name):
        values = query.get(name)
        return values[0].strip() if values else ""

    flag = single("flag").lower()
    category = single("category").lower()
    grade = single("grade").upper()
    text = single("q").lower()
    min_followers = single("min_followers")
    max_followers = single("max_followers")
    limit = single("limit")
    offset = single("offset")

    def as_int(value, name):
        if not value:
            return None
        try:
            number = int(value)
        except ValueError:
            raise InputError(f"invalid {name} '{value}'")
        if number < 0:
            raise InputError(f"{name} must be zero or higher")
        return number

    min_f = as_int(min_followers, "min_followers")
    max_f = as_int(max_followers, "max_followers")
    limit_v = as_int(limit, "limit")
    offset_v = as_int(offset, "offset") or 0

    result = []
    for rec in profiles:
        if flag and flag not in rec["flags_list"]:
            continue
        if category and rec["category"].lower() != category:
            continue
        if grade and rec["grade"] != grade:
            continue
        followers = rec["followers"] or 0
        if min_f is not None and followers < min_f:
            continue
        if max_f is not None and followers > max_f:
            continue
        if text:
            haystack = " ".join([
                rec["profile_id"],
                rec["profile_name"],
                rec["username"],
                rec["category"],
                rec["profile_url"],
            ]).lower()
            if text not in haystack:
                continue
        result.append(rec)
    total = len(result)
    if offset_v:
        result = result[offset_v:]
    if limit_v is not None:
        result = result[:limit_v]
    return total, result


def public_profile(rec):
    record = {name: rec.get(name, "") for name in COLUMNS if name != "flags"}
    record["flags"] = rec["flags_list"]
    record["extra"] = rec["extras"]
    return record


def make_handler(dataset):
    profiles = dataset["profiles"]
    report = dataset["report"]

    class Handler(BaseHTTPRequestHandler):
        server_version = "FacebookProfileOps/" + VERSION

        def _send(self, status, payload):
            body = json.dumps(payload, sort_keys=True).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            parsed = urllib.parse.urlsplit(self.path)
            path = parsed.path.rstrip("/") or "/"
            query = urllib.parse.parse_qs(parsed.query)
            if path == "/health":
                self._send(200, {"status": "ok", "profiles": len(profiles), "as_of": report["as_of"]})
                return
            if path == "/schema":
                self._send(200, schema_document())
                return
            if path == "/summary":
                self._send(200, report)
                return
            if path == "/profiles":
                try:
                    total, rows = filter_profiles(profiles, query)
                except InputError as exc:
                    self._send(400, {"error": "invalid_query", "detail": str(exc)})
                    return
                self._send(200, {"count": len(rows), "total": total, "profiles": [public_profile(r) for r in rows]})
                return
            if path.startswith("/profiles/"):
                wanted = urllib.parse.unquote(path[len("/profiles/"):])
                for rec in profiles:
                    if rec["profile_id"] == wanted or rec["profile_id"].lower() == wanted.lower():
                        self._send(200, public_profile(rec))
                        return
                self._send(404, {"error": "profile_not_found", "profile_id": wanted})
                return
            self._send(404, {"error": "not_found", "path": path})

        def do_POST(self):
            self._send(405, {"error": "method_not_allowed"})

        def log_message(self, format, *args):
            return

    return Handler


def create_server(path, host="127.0.0.1", port=8765, as_of=None, low_threshold=1.0):
    dataset = compute_dataset(path, as_of=as_of, low_threshold=low_threshold)
    handler = make_handler(dataset)
    httpd = HTTPServer((host, port), handler)
    return httpd, dataset


def build_parser():
    parser = argparse.ArgumentParser(
        prog="facebook_profile_ops.py",
        description="Audit a Facebook Page or profile CSV or JSON export for profile operations.",
    )
    parser.add_argument("--version", action="version", version=f"facebook-profile-ops {VERSION}")
    sub = parser.add_subparsers(dest="command")

    normalize = sub.add_parser("normalize", help="Validate, dedupe, score and write report files")
    normalize.add_argument("input", help="CSV or JSON path, or - for stdin")
    normalize.add_argument("--out", default="reports", help="Output directory")
    normalize.add_argument("--as-of", default=None, help="Snapshot date YYYY-MM-DD")
    normalize.add_argument("--low-engagement-threshold", type=float, default=1.0)
    normalize.add_argument("--strict", action="store_true", help="Exit 1 when duplicates or warnings exist")

    audit = sub.add_parser("audit", help="Print the JSON report without writing files")
    audit.add_argument("input", help="CSV or JSON path, or - for stdin")
    audit.add_argument("--as-of", default=None, help="Snapshot date YYYY-MM-DD")
    audit.add_argument("--low-engagement-threshold", type=float, default=1.0)
    audit.add_argument("--strict", action="store_true", help="Exit 1 when duplicates or warnings exist")

    serve = sub.add_parser("serve", help="Serve read-only JSON routes from the dataset")
    serve.add_argument("input", help="CSV or JSON path")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8765)
    serve.add_argument("--as-of", default=None, help="Snapshot date YYYY-MM-DD")
    serve.add_argument("--low-engagement-threshold", type=float, default=1.0)

    payback = sub.add_parser("payback", help="Model monthly value and payback days")
    payback.add_argument("--hours-saved-weekly", type=float, default=4.5)
    payback.add_argument("--hourly-rate", type=float, default=75.0)
    payback.add_argument("--saas-monthly", type=float, default=129.0)
    payback.add_argument("--pack-price", type=float, default=float(PRODUCT_PRICE_USD))
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 2
    try:
        if args.command == "payback":
            print(json.dumps(payback_values(
                args.hours_saved_weekly,
                args.hourly_rate,
                args.saas_monthly,
                args.pack_price,
            ), sort_keys=True))
            return 0
        if args.command == "serve":
            httpd, dataset = create_server(
                args.input,
                host=args.host,
                port=args.port,
                as_of=args.as_of,
                low_threshold=args.low_engagement_threshold,
            )
            host, port = httpd.server_address[:2]
            print(f"serving {len(dataset['profiles'])} profiles on http://{host}:{port}", flush=True)
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                pass
            finally:
                httpd.server_close()
            return 0
        dataset = compute_dataset(
            args.input,
            as_of=args.as_of,
            low_threshold=args.low_engagement_threshold,
        )
        if args.command == "audit":
            print(json.dumps(dataset["report"], indent=2, sort_keys=True))
            if args.strict and (dataset["report"]["duplicates_dropped"] or dataset["report"]["warnings_count"]):
                return 1
            return 0
        summary = write_outputs(dataset, args.out)
        print(json.dumps(summary, sort_keys=True))
        if args.strict and (summary["duplicates"] or summary["warnings_count"]):
            return 1
        return 0
    except (InputError, RowError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
