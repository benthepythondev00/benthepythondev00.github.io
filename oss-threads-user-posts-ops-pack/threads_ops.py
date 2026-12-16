#!/usr/bin/env python3
"""Threads post audit CLI and local read-only JSON API.

Reads a Threads user posts export (CSV or JSON), validates every row, computes
engagement metrics, flags operational gaps, and writes an enriched CSV, a
Markdown summary or JSON. A second command reviews metric observations in the
5-column change schema and flags material changes. Zero dependencies, Python
3.9+.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import unquote, urlparse

VERSION = "1.0.0"
PRODUCT_NAME = "Threads User Posts Ops Pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/fcdxen"
REPO_URL = "https://github.com/benthepythondev00/threads-user-posts-ops-pack-starter"
LANDING_URL = "https://github.com/benthepythondev00/threads-user-posts-ops-pack-starter"
ATTRIBUTION_URL = PRODUCT_URL + "?utm_source=cli_report&utm_medium=oss_starter&utm_campaign=threads-user-posts-ops-pack"

REQUIRED_COLUMNS = ("post_id", "username", "posted_at")
OPTIONAL_COLUMNS = (
    "record_type",
    "likes",
    "replies",
    "reposts",
    "quotes",
    "shares",
    "views",
    "text",
    "url",
)
COMPUTED_COLUMNS = (
    "total_engagement",
    "engagement_rate_pct",
    "days_since_post",
    "engagement_per_day",
    "flags",
)
CANONICAL_COLUMNS = (
    "post_id",
    "username",
    "posted_at",
    "record_type",
    "likes",
    "replies",
    "reposts",
    "quotes",
    "shares",
    "views",
    "total_engagement",
    "engagement_rate_pct",
    "days_since_post",
    "engagement_per_day",
    "flags",
    "text",
    "url",
)
METRIC_FIELDS = ("likes", "replies", "reposts", "quotes", "shares", "views")
ALIASES: Dict[str, Tuple[str, ...]] = {
    "post_id": ("post_id", "id", "code", "post_code"),
    "username": ("username", "user", "author", "author_username", "entity_name", "handle"),
    "posted_at": ("posted_at", "captured_at", "timestamp", "date", "created_at", "published_at"),
    "record_type": ("record_type", "mode"),
    "is_reply": ("is_reply",),
    "is_repost": ("is_repost",),
    "likes": ("likes", "like_count", "likes_count"),
    "replies": ("replies", "reply_count", "replies_count"),
    "reposts": ("reposts", "repost_count", "reposts_count"),
    "quotes": ("quotes", "quote_count", "quotes_count"),
    "shares": ("shares", "share_count", "shares_count"),
    "views": ("views", "view_count", "reach"),
    "text": ("text", "caption", "content"),
    "url": ("url", "post_url"),
}
RECORD_TYPES = ("post", "reply", "repost")
CHANGE_ALIASES: Dict[str, Tuple[str, ...]] = {
    "id": ("id", "post_id", "entity_id", "series_id"),
    "entity_name": ("entity_name", "name", "username", "entity", "label"),
    "metric_value": ("metric_value", "value", "amount"),
    "currency": ("currency", "curr"),
    "captured_at": ("captured_at", "timestamp", "posted_at", "date", "time"),
}
FLAG_ORDER = (
    "future_post",
    "zero_engagement",
    "no_views",
    "low_engagement_rate",
    "high_engagement",
    "reply_post",
    "repost",
)
YES_INPUTS = ("yes", "y", "true", "1")
NO_INPUTS = ("no", "n", "false", "0")


class InputError(Exception):
    """Raised when input cannot be scored without guessing."""


def _text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def normalize_header(name: str) -> str:
    return "_".join(str(name).strip().lower().replace("-", " ").replace("/", " ").split())


def round2(value: float) -> float:
    return float(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def parse_datetime(value: Any, field: str, line_no: int, required: bool = True) -> Optional[datetime]:
    text = _text(value)
    if text == "":
        if required:
            raise InputError(f"Line {line_no}: {field} is required")
        return None
    raw = text[:-1] + "+00:00" if text.endswith(("Z", "z")) else text
    parsed: Optional[datetime]
    try:
        parsed = datetime.fromisoformat(raw)
    except ValueError:
        try:
            parsed = datetime.strptime(raw, "%Y-%m-%d")
        except ValueError:
            raise InputError(f"Line {line_no}: {field} must be ISO 8601, got {text!r}") from None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    else:
        parsed = parsed.astimezone(timezone.utc)
    return parsed


def iso_z(value: datetime) -> str:
    value = value.astimezone(timezone.utc)
    if value.microsecond:
        return value.strftime("%Y-%m-%dT%H:%M:%S.%f").rstrip("0") + "Z"
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_count(value: Any, field: str, line_no: int) -> int:
    text = _text(value).replace(",", "")
    if text == "":
        return 0
    try:
        number = int(text)
    except ValueError:
        raise InputError(f"Line {line_no}: {field} must be a whole number, got {_text(value)!r}") from None
    if number < 0:
        raise InputError(f"Line {line_no}: {field} cannot be negative")
    return number


def parse_yes_no(value: Any, field: str, line_no: int) -> bool:
    text = _text(value).lower()
    if text == "":
        return False
    if text in YES_INPUTS:
        return True
    if text in NO_INPUTS:
        return False
    raise InputError(f"Line {line_no}: {field} must be yes or no, got {value!r}")


def parse_metric_value(value: Any, field: str, line_no: int) -> Decimal:
    text = _text(value).replace(",", "")
    if text == "":
        raise InputError(f"Line {line_no}: {field} is required")
    try:
        number = Decimal(text)
    except InvalidOperation:
        raise InputError(f"Line {line_no}: {field} must be a number, got {_text(value)!r}") from None
    if not number.is_finite():
        raise InputError(f"Line {line_no}: {field} must be a finite number, got {_text(value)!r}")
    if number <= 0:
        raise InputError(f"Line {line_no}: {field} must be greater than 0")
    return number


def parse_currency(value: Any, field: str, line_no: int) -> str:
    text = _text(value).upper()
    if len(text) != 3 or not text.isalpha():
        raise InputError(f"Line {line_no}: {field} must be a 3-letter code, got {_text(value)!r}")
    return text


def load_rows(path: str) -> Tuple[List[str], List[Tuple[Dict[str, Any], int]]]:
    if path == "-":
        raw_text = sys.stdin.read()
        if raw_text.lstrip().startswith(("{", "[")):
            return _load_json_text(raw_text)
        return _load_csv_text(raw_text)
    file_path = Path(path)
    if not file_path.is_file():
        raise InputError(f"Input file not found: {path}")
    text = file_path.read_text(encoding="utf-8-sig")
    if file_path.suffix.lower() == ".json" or text.lstrip().startswith(("{", "[")):
        return _load_json_text(text)
    return _load_csv_text(text)


def _load_csv_text(text: str) -> Tuple[List[str], List[Tuple[Dict[str, Any], int]]]:
    reader = csv.reader(text.splitlines())
    try:
        headers = next(reader)
    except StopIteration:
        raise InputError("CSV is empty") from None
    headers = [h.strip() for h in headers]
    if not any(headers):
        raise InputError("CSV header row is empty")
    rows: List[Tuple[Dict[str, Any], int]] = []
    for raw in reader:
        if not any(cell.strip() for cell in raw):
            continue
        row = {headers[i]: (raw[i] if i < len(raw) else "") for i in range(len(headers))}
        rows.append((row, reader.line_num))
    return headers, rows


def _load_json_text(text: str) -> Tuple[List[str], List[Tuple[Dict[str, Any], int]]]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise InputError(f"Invalid JSON: {exc.msg}") from None
    if isinstance(data, dict):
        for key in ("rows", "posts", "items", "data"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
        else:
            raise InputError("JSON object must contain a rows, posts, items or data array")
    if not isinstance(data, list):
        raise InputError("JSON input must be a list of objects")
    headers: List[str] = []
    rows: List[Tuple[Dict[str, Any], int]] = []
    for index, item in enumerate(data):
        line_no = index + 2
        if not isinstance(item, dict):
            raise InputError(f"Row {line_no}: expected an object")
        for key in item:
            if key not in headers:
                headers.append(str(key))
        rows.append(({str(k): v for k, v in item.items()}, line_no))
    return headers, rows


def map_columns(headers: Sequence[str], aliases: Dict[str, Tuple[str, ...]]) -> Dict[str, str]:
    normalized = {}
    for header in headers:
        key = normalize_header(header)
        normalized.setdefault(key, header)
    mapped: Dict[str, str] = {}
    for canonical, names in aliases.items():
        for name in names:
            if name in normalized:
                mapped[canonical] = normalized[name]
                break
    return mapped


def require_columns(mapped: Dict[str, str], required: Sequence[str]) -> None:
    missing = [name for name in required if name not in mapped]
    if missing:
        raise InputError("Missing required column(s): " + ", ".join(missing))


def resolve_record_type(raw_record_type: Any, raw_is_reply: Any, raw_is_repost: Any, line_no: int) -> str:
    reply_flag = parse_yes_no(raw_is_reply, "is_reply", line_no)
    repost_flag = parse_yes_no(raw_is_repost, "is_repost", line_no)
    if reply_flag and repost_flag:
        raise InputError(f"Line {line_no}: a post cannot be both a reply and a repost")
    explicit = _text(raw_record_type).lower()
    if explicit:
        if explicit in ("post", "original"):
            canonical = "post"
        elif explicit in ("reply", "comment"):
            canonical = "reply"
        elif explicit in ("repost", "reposted"):
            canonical = "repost"
        else:
            raise InputError(f"Line {line_no}: record_type must be post, reply or repost, got {explicit!r}")
        if canonical == "post" and (reply_flag or repost_flag):
            raise InputError(f"Line {line_no}: record_type post conflicts with is_reply/is_repost")
        return canonical
    if reply_flag:
        return "reply"
    if repost_flag:
        return "repost"
    return "post"


def score_row(
    raw: Dict[str, Any],
    mapped: Dict[str, str],
    line_no: int,
    as_of: date,
    high_engagement: int,
    min_rate: float,
) -> Dict[str, Any]:
    def get(field: str) -> Any:
        header = mapped.get(field)
        return raw.get(header) if header is not None else None

    post_id = _text(get("post_id"))
    if not post_id:
        raise InputError(f"Line {line_no}: post_id is required")
    username = _text(get("username"))
    if not username:
        raise InputError(f"Line {line_no}: username is required")
    posted_at = parse_datetime(get("posted_at"), "posted_at", line_no, required=True)
    assert posted_at is not None
    record_type = resolve_record_type(get("record_type"), get("is_reply"), get("is_repost"), line_no)
    counts = {field: parse_count(get(field), field, line_no) for field in METRIC_FIELDS}
    total_engagement = counts["likes"] + counts["replies"] + counts["reposts"] + counts["quotes"] + counts["shares"]
    rate: Optional[float] = None
    if counts["views"] > 0:
        rate = round2(total_engagement * 100.0 / counts["views"])
    days_since_post = (as_of - posted_at.date()).days
    per_day: Optional[float] = None
    if days_since_post >= 0:
        per_day = round2(total_engagement / max(days_since_post, 1))
    flags: List[str] = []
    if days_since_post < 0:
        flags.append("future_post")
    if total_engagement == 0:
        flags.append("zero_engagement")
    if counts["views"] == 0:
        flags.append("no_views")
    if rate is not None and rate < min_rate:
        flags.append("low_engagement_rate")
    if total_engagement >= high_engagement:
        flags.append("high_engagement")
    if record_type == "reply":
        flags.append("reply_post")
    if record_type == "repost":
        flags.append("repost")
    scored: Dict[str, Any] = {
        "post_id": post_id,
        "username": username,
        "posted_at": iso_z(posted_at),
        "record_type": record_type,
        "likes": counts["likes"],
        "replies": counts["replies"],
        "reposts": counts["reposts"],
        "quotes": counts["quotes"],
        "shares": counts["shares"],
        "views": counts["views"],
        "total_engagement": total_engagement,
        "engagement_rate_pct": rate,
        "days_since_post": days_since_post,
        "engagement_per_day": per_day,
        "flags": ",".join(flags),
        "text": _text(get("text")),
        "url": _text(get("url")),
    }
    mapped_headers = {header for header in mapped.values()}
    for header in raw:
        if header not in mapped_headers:
            scored[header] = raw.get(header, "")
    return scored


def summarize(rows: Sequence[Dict[str, Any]], as_of: date) -> Dict[str, Any]:
    total_engagement = sum(int(row["total_engagement"]) for row in rows)
    total_views = sum(int(row["views"]) for row in rows)
    flag_counts: Dict[str, int] = {}
    for flag in FLAG_ORDER:
        count = sum(1 for row in rows if flag in str(row["flags"]).split(","))
        if count:
            flag_counts[flag] = count
    engagements = sorted(int(row["total_engagement"]) for row in rows)
    median = 0.0
    if engagements:
        middle = len(engagements) // 2
        if len(engagements) % 2:
            median = float(engagements[middle])
        else:
            median = (engagements[middle - 1] + engagements[middle]) / 2.0
    top_post = max(rows, key=lambda row: int(row["total_engagement"])) if rows else None
    accounts: Dict[str, Dict[str, Any]] = {}
    for row in rows:
        account = accounts.setdefault(str(row["username"]), {"posts": 0, "total_engagement": 0})
        account["posts"] += 1
        account["total_engagement"] += int(row["total_engagement"])
    return {
        "as_of": as_of.isoformat(),
        "total_posts": len(rows),
        "originals": sum(1 for row in rows if row["record_type"] == "post"),
        "replies_posted": sum(1 for row in rows if row["record_type"] == "reply"),
        "reposts_posted": sum(1 for row in rows if row["record_type"] == "repost"),
        "unique_usernames": len(accounts),
        "total_likes": sum(int(row["likes"]) for row in rows),
        "total_replies": sum(int(row["replies"]) for row in rows),
        "total_reposts": sum(int(row["reposts"]) for row in rows),
        "total_quotes": sum(int(row["quotes"]) for row in rows),
        "total_shares": sum(int(row["shares"]) for row in rows),
        "total_views": total_views,
        "total_engagement": total_engagement,
        "avg_engagement_per_post": round2(total_engagement / len(rows)) if rows else 0.0,
        "median_engagement": round2(median),
        "avg_engagement_rate_pct": round2(total_engagement * 100.0 / total_views) if total_views > 0 else None,
        "high_engagement_posts": sum(1 for row in rows if "high_engagement" in str(row["flags"]).split(",")),
        "top_post": (
            {"post_id": top_post["post_id"], "total_engagement": int(top_post["total_engagement"])} if top_post else None
        ),
        "flag_counts": flag_counts,
        "accounts": {name: accounts[name] for name in sorted(accounts)},
    }


def render_summary_markdown(summary: Dict[str, Any]) -> str:
    lines = [
        "# Threads User Posts Audit Summary",
        "",
        f"- As of: {summary['as_of']}",
        f"- Posts reviewed: {summary['total_posts']}",
        f"- Originals: {summary['originals']}, replies: {summary['replies_posted']}, reposts: {summary['reposts_posted']}",
        f"- Accounts: {summary['unique_usernames']}",
        (
            "- Total engagement: "
            f"{summary['total_engagement']:,} (likes {summary['total_likes']:,}, replies {summary['total_replies']:,}, "
            f"reposts {summary['total_reposts']:,}, quotes {summary['total_quotes']:,}, shares {summary['total_shares']:,})"
        ),
        f"- Average engagement per post: {summary['avg_engagement_per_post']:,.2f}",
        f"- Median engagement: {summary['median_engagement']:,.2f}",
    ]
    if summary["avg_engagement_rate_pct"] is None:
        lines.append("- Weighted engagement rate: n/a (no views recorded)")
    else:
        lines.append(
            f"- Weighted engagement rate: {summary['avg_engagement_rate_pct']:,.2f}% (views: {summary['total_views']:,})"
        )
    lines.append(f"- High-engagement posts: {summary['high_engagement_posts']}")
    if summary["top_post"]:
        lines.append(f"- Top post: {summary['top_post']['post_id']} ({summary['top_post']['total_engagement']:,})")
    else:
        lines.append("- Top post: n/a")
    if summary["flag_counts"]:
        flags = ", ".join(f"{name}={count}" for name, count in summary["flag_counts"].items())
    else:
        flags = "none"
    lines.append(f"- Flags: {flags}")
    return "\n".join(lines) + "\n"


def enrich_headers(input_headers: Sequence[str], mapped: Dict[str, str]) -> List[str]:
    mapped_headers = {header for header in mapped.values()}
    extra = [header for header in input_headers if header not in mapped_headers]
    headers = list(CANONICAL_COLUMNS)
    for header in extra:
        if header not in headers:
            headers.append(header)
    return headers


def write_csv_file(path: Path, headers: Sequence[str], rows: Sequence[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(headers), extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            output = dict(row)
            if isinstance(output.get("flags"), list):
                output["flags"] = ",".join(output["flags"])
            writer.writerow(output)


def write_json_file(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_text_file(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def attribution() -> Dict[str, str]:
    return {
        "product": PRODUCT_NAME,
        "price_usd": "59.00",
        "paid_pack_url": ATTRIBUTION_URL,
        "starter_repo": REPO_URL,
        "landing_page": LANDING_URL,
        "license": "MIT",
    }


def audit_report(input_path: str, as_of: date, high_engagement: int, min_rate: float) -> Tuple[List[str], List[Dict[str, Any]], Dict[str, Any]]:
    if high_engagement < 1:
        raise InputError("--high-engagement must be 1 or more")
    if min_rate < 0:
        raise InputError("--min-rate cannot be negative")
    headers, raw_rows = load_rows(input_path)
    mapped = map_columns(headers, ALIASES)
    require_columns(mapped, REQUIRED_COLUMNS)
    seen_ids = set()
    scored_rows: List[Dict[str, Any]] = []
    for raw, line_no in raw_rows:
        row = score_row(raw, mapped, line_no, as_of, high_engagement, min_rate)
        if row["post_id"] in seen_ids:
            raise InputError(f"Line {line_no}: duplicate post_id {row['post_id']!r}")
        seen_ids.add(row["post_id"])
        scored_rows.append(row)
    summary = summarize(scored_rows, as_of)
    report = {
        "generated_by": f"threads-ops {VERSION}",
        "as_of": as_of.isoformat(),
        "summary": summary,
        "posts": scored_rows,
        "attribution": attribution(),
    }
    return enrich_headers(headers, mapped), scored_rows, report


def format_percent(value: float) -> str:
    sign = "+" if value > 0 else ""
    return f"{sign}{value:.2f}%"


def load_observations(path: str, threshold: float) -> Tuple[List[Dict[str, Any]], int, Dict[str, Any]]:
    if threshold < 0:
        raise InputError("--threshold cannot be negative")
    headers, raw_rows = load_rows(path)
    mapped = map_columns(headers, CHANGE_ALIASES)
    require_columns(mapped, ("id", "entity_name", "metric_value", "currency", "captured_at"))

    def get(raw: Dict[str, Any], field: str) -> Any:
        return raw.get(mapped[field])

    seen: Dict[Tuple[str, str, datetime], Dict[str, Any]] = {}
    ignored_duplicates = 0
    for raw, line_no in raw_rows:
        obs_id = _text(get(raw, "id"))
        if not obs_id:
            raise InputError(f"Line {line_no}: id is required")
        entity_name = _text(get(raw, "entity_name"))
        if not entity_name:
            raise InputError(f"Line {line_no}: entity_name is required")
        value = parse_metric_value(get(raw, "metric_value"), "metric_value", line_no)
        currency = parse_currency(get(raw, "currency"), "currency", line_no)
        captured_at = parse_datetime(get(raw, "captured_at"), "captured_at", line_no, required=True)
        assert captured_at is not None
        key = (obs_id, currency, captured_at)
        observation = {
            "id": obs_id,
            "entity_name": entity_name,
            "metric_value": value,
            "currency": currency,
            "captured_at": captured_at,
            "line_no": line_no,
        }
        if key in seen:
            if seen[key]["metric_value"] == value:
                ignored_duplicates += 1
                continue
            raise InputError(
                f"Line {line_no}: conflicting observations for {obs_id} {currency} at {iso_z(captured_at)} "
                f"({seen[key]['metric_value']} vs {value})"
            )
        seen[key] = observation
    observations = list(seen.values())
    series: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for observation in observations:
        series.setdefault((observation["id"], observation["currency"]), []).append(observation)
    threshold_dec = Decimal(str(threshold))
    comparisons = 0
    changes: List[Dict[str, Any]] = []
    for (obs_id, currency), points in series.items():
        points.sort(key=lambda item: item["captured_at"])
        for index in range(1, len(points)):
            previous = points[index - 1]
            current = points[index]
            comparisons += 1
            diff = current["metric_value"] - previous["metric_value"]
            exact_change = diff * Decimal(100) / previous["metric_value"]
            rounded_change = exact_change.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            if diff > 0:
                direction = "increase"
            elif diff < 0:
                direction = "decrease"
            else:
                direction = "flat"
            if abs(exact_change) < threshold_dec:
                continue
            changes.append(
                {
                    "id": obs_id,
                    "entity_name": current["entity_name"],
                    "currency": currency,
                    "previous_captured_at": iso_z(previous["captured_at"]),
                    "captured_at": iso_z(current["captured_at"]),
                    "previous_value": float(previous["metric_value"]),
                    "value": float(current["metric_value"]),
                    "change_percent": float(rounded_change),
                    "direction": direction,
                }
            )
    changes.sort(key=lambda item: (-abs(item["change_percent"]), item["id"], item["currency"], item["captured_at"]))
    increases = [item for item in changes if item["direction"] == "increase"]
    decreases = [item for item in changes if item["direction"] == "decrease"]
    top_increase = max(increases, key=lambda item: item["change_percent"]) if increases else None
    top_decrease = min(decreases, key=lambda item: item["change_percent"]) if decreases else None
    summary = {
        "threshold_pct": round2(threshold),
        "observations_read": len(raw_rows),
        "series": len(series),
        "comparisons": comparisons,
        "material_changes": len(changes),
        "increases": len(increases),
        "decreases": len(decreases),
        "ignored_duplicates": ignored_duplicates,
        "top_increase": (
            {"id": top_increase["id"], "change_percent": top_increase["change_percent"]} if top_increase else None
        ),
        "top_decrease": (
            {"id": top_decrease["id"], "change_percent": top_decrease["change_percent"]} if top_decrease else None
        ),
    }
    report = {
        "generated_by": f"threads-ops {VERSION}",
        "summary": summary,
        "changes": changes,
        "attribution": attribution(),
    }
    return changes, ignored_duplicates, report


def render_changes_markdown(report: Dict[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        "# Threads User Posts Change Review",
        "",
        f"- Threshold: {summary['threshold_pct']:g}%",
        f"- Observations read: {summary['observations_read']}",
        f"- Series: {summary['series']}",
        f"- Comparisons: {summary['comparisons']}",
        f"- Material changes: {summary['material_changes']} ({summary['increases']} up, {summary['decreases']} down)",
        f"- Ignored duplicate observations: {summary['ignored_duplicates']}",
        "",
    ]
    if report["changes"]:
        lines.append("| ID | Entity | Currency | Previous | Current | Change | Direction |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- |")
        for item in report["changes"]:
            lines.append(
                f"| {item['id']} | {item['entity_name']} | {item['currency']} | {item['previous_value']:,.2f} | "
                f"{item['value']:,.2f} | {format_percent(item['change_percent'])} | {item['direction']} |"
            )
    else:
        lines.append("No material changes at this threshold.")
    return "\n".join(lines) + "\n"


def write_changes_csv(path: Path, changes: Sequence[Dict[str, Any]]) -> None:
    headers = (
        "id",
        "entity_name",
        "currency",
        "previous_captured_at",
        "captured_at",
        "previous_value",
        "value",
        "change_percent",
        "direction",
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(headers))
        writer.writeheader()
        for item in changes:
            writer.writerow({k: item[k] for k in headers})


def payback_model(
    monthly_records: float,
    hourly_rate: float,
    minutes_saved_per_record: float,
    monthly_cost: float,
    pack_price: float,
) -> Dict[str, Any]:
    for name, value in (
        ("monthly_records", monthly_records),
        ("hourly_rate", hourly_rate),
        ("minutes_saved_per_record", minutes_saved_per_record),
        ("monthly_cost", monthly_cost),
        ("pack_price", pack_price),
    ):
        if not math.isfinite(value) or value < 0:
            raise InputError(f"{name} must be a non-negative number")
    hours = Decimal(str(monthly_records)) * Decimal(str(minutes_saved_per_record)) / Decimal(60)
    labor = hours * Decimal(str(hourly_rate))
    net = labor - Decimal(str(monthly_cost))
    net_round = net.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if net > 0:
        payback_days: Optional[float] = float(
            (Decimal(str(pack_price)) / net * Decimal(30)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        )
        year1 = float((net * Decimal(12) - Decimal(str(pack_price))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    else:
        payback_days = None
        year1 = float((-Decimal(str(pack_price))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    return {
        "monthly_records": monthly_records,
        "hourly_rate": hourly_rate,
        "minutes_saved_per_record": minutes_saved_per_record,
        "monthly_cost": monthly_cost,
        "pack_price": pack_price,
        "hours_saved_per_month": float(hours.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
        "labor_savings_usd": float(labor.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
        "net_monthly_savings_usd": float(net_round),
        "payback_days": payback_days,
        "year1_net_usd": year1,
    }


def schema_payload() -> Dict[str, Any]:
    return {
        "required_columns": list(REQUIRED_COLUMNS),
        "optional_columns": list(OPTIONAL_COLUMNS),
        "canonical_columns": list(CANONICAL_COLUMNS),
        "metrics": list(METRIC_FIELDS),
        "record_types": list(RECORD_TYPES),
        "computed_columns": list(COMPUTED_COLUMNS),
        "flags": list(FLAG_ORDER),
        "aliases": {key: list(value) for key, value in ALIASES.items()},
    }


def make_handler(rows: List[Dict[str, Any]], summary: Dict[str, Any]):
    by_id = {row["post_id"]: row for row in rows}
    schema = schema_payload()

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, payload: Dict[str, Any]) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            path = urlparse(self.path).path.rstrip("/") or "/"
            if path == "/health":
                self._send(200, {"status": "ok"})
            elif path == "/posts":
                self._send(200, {"count": len(rows), "posts": rows})
            elif path.startswith("/posts/"):
                post_id = unquote(path[len("/posts/"):])
                row = by_id.get(post_id)
                if row is None:
                    self._send(404, {"error": "post_not_found"})
                else:
                    self._send(200, row)
            elif path == "/summary":
                self._send(200, summary)
            elif path == "/schema":
                self._send(200, schema)
            else:
                self._send(404, {"error": "not_found"})

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

    return Handler


def build_server(
    input_path: str,
    port: int = 0,
    as_of: Optional[date] = None,
    high_engagement: int = 1000,
    min_rate: float = 1.0,
) -> Tuple[ThreadingHTTPServer, Dict[str, Any]]:
    as_of_date = as_of or datetime.now(timezone.utc).date()
    _, rows, report = audit_report(input_path, as_of_date, high_engagement, min_rate)
    handler = make_handler(rows, report["summary"])
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    return server, report["summary"]


def parse_as_of(value: Optional[str]) -> date:
    if not value:
        return datetime.now(timezone.utc).date()
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise InputError("--as-of must be YYYY-MM-DD") from None


def cmd_audit(args: argparse.Namespace) -> int:
    as_of = parse_as_of(args.as_of)
    headers, rows, report = audit_report(args.input, as_of, args.high_engagement, args.min_rate)
    markdown = render_summary_markdown(report["summary"])
    if args.csv:
        write_csv_file(Path(args.csv), headers, rows)
    if args.md:
        write_text_file(Path(args.md), markdown)
    if args.json:
        write_json_file(Path(args.json), report)
    if not args.quiet:
        sys.stdout.write(markdown)
    return 0


def cmd_changes(args: argparse.Namespace) -> int:
    changes, _, report = load_observations(args.input, args.threshold)
    markdown = render_changes_markdown(report)
    if args.csv:
        write_changes_csv(Path(args.csv), changes)
    if args.md:
        write_text_file(Path(args.md), markdown)
    if args.json:
        write_json_file(Path(args.json), report)
    if not args.quiet:
        sys.stdout.write(markdown)
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    as_of = parse_as_of(args.as_of)
    server, summary = build_server(args.input, port=args.port, as_of=as_of, high_engagement=args.high_engagement, min_rate=args.min_rate)
    port = server.server_address[1]
    sys.stdout.write(f"Serving {summary['total_posts']} posts on http://127.0.0.1:{port}\n")
    sys.stdout.flush()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def cmd_payback(args: argparse.Namespace) -> int:
    result = payback_model(
        args.monthly_records,
        args.hourly_rate,
        args.minutes_saved_per_record,
        args.monthly_cost,
        args.pack_price,
    )
    sys.stdout.write(json.dumps(result, indent=2) + "\n")
    return 0


def cmd_scaffold(args: argparse.Namespace) -> int:
    target = Path(args.dir)
    source_dir = Path(__file__).resolve().parent / "examples"
    files = ("threads_posts.csv", "pack_schema_sample.csv")
    targets = [target / name for name in files]
    if not args.force:
        existing = [str(path) for path in targets if path.exists()]
        if existing:
            raise InputError("Refusing to overwrite existing files without --force: " + ", ".join(existing))
    target.mkdir(parents=True, exist_ok=True)
    written = []
    for source_name, dest in zip(files, targets):
        source = source_dir / source_name
        if not source.is_file():
            raise InputError(f"Bundled example missing: {source}")
        dest.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        written.append(str(dest))
    sys.stdout.write(json.dumps({"dir": str(target), "files": written}, indent=2) + "\n")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="threads-ops",
        description="Audit Threads user post exports and flag material metric changes without network calls.",
    )
    parser.add_argument("--version", action="version", version=f"threads-ops {VERSION}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit = subparsers.add_parser("audit", help="Validate and score a Threads user posts CSV or JSON export")
    audit.add_argument("input", help="Path to a .csv or .json export, or - for stdin")
    audit.add_argument("--as-of", default=None, help="Reference date in YYYY-MM-DD (default: today UTC)")
    audit.add_argument("--high-engagement", type=int, default=1000, help="Engagement total that flags a high-engagement post")
    audit.add_argument("--min-rate", type=float, default=1.0, help="Engagement rate percent below which a post is flagged")
    audit.add_argument("--csv", default=None, help="Write the enriched table to this path")
    audit.add_argument("--md", default=None, help="Write the Markdown summary to this path")
    audit.add_argument("--json", default=None, help="Write the full JSON report to this path")
    audit.add_argument("--quiet", action="store_true", help="Do not print the Markdown summary")
    audit.set_defaults(func=cmd_audit)

    changes = subparsers.add_parser("changes", help="Flag material percent changes in metric observations")
    changes.add_argument("input", help="Path to a 5-column observation CSV or JSON, or - for stdin")
    changes.add_argument("--threshold", type=float, default=10.0, help="Minimum absolute percent change to flag (default: 10)")
    changes.add_argument("--csv", default=None, help="Write material changes to this CSV path")
    changes.add_argument("--md", default=None, help="Write the Markdown change review to this path")
    changes.add_argument("--json", default=None, help="Write the full JSON change report to this path")
    changes.add_argument("--quiet", action="store_true", help="Do not print the Markdown review")
    changes.set_defaults(func=cmd_changes)

    serve = subparsers.add_parser("serve", help="Serve scored posts from a local read-only JSON API")
    serve.add_argument("input", help="Path to a Threads user posts CSV or JSON export")
    serve.add_argument("--port", type=int, default=8765, help="Port on 127.0.0.1 (default: 8765)")
    serve.add_argument("--as-of", default=None, help="Reference date in YYYY-MM-DD (default: today UTC)")
    serve.add_argument("--high-engagement", type=int, default=1000, help="High-engagement threshold")
    serve.add_argument("--min-rate", type=float, default=1.0, help="Minimum engagement rate percent")
    serve.set_defaults(func=cmd_serve)

    payback = subparsers.add_parser("payback", help="Model monthly savings and payback for the paid pack")
    payback.add_argument("--monthly-records", type=float, default=600.0)
    payback.add_argument("--hourly-rate", type=float, default=65.0)
    payback.add_argument("--minutes-saved-per-record", type=float, default=1.0)
    payback.add_argument("--monthly-cost", type=float, default=50.0)
    payback.add_argument("--pack-price", type=float, default=59.0)
    payback.set_defaults(func=cmd_payback)

    scaffold = subparsers.add_parser("scaffold", help="Copy the example CSV files into a workspace directory")
    scaffold.add_argument("dir")
    scaffold.add_argument("--force", action="store_true")
    scaffold.set_defaults(func=cmd_scaffold)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except InputError as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 2
    except BrokenPipeError:
        return 0


if __name__ == "__main__":
    sys.exit(main())
