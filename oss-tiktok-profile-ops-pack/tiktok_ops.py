#!/usr/bin/env python3
"""TikTok profile snapshot audit CLI and local read-only JSON API.

Reads a TikTok profile snapshot export (CSV or JSON), validates every row,
computes per-video and view-rate metrics, flags operational gaps, and writes an
enriched CSV, a Markdown summary or JSON. A second command reviews metric
observations in the 5-column change schema and flags material changes. Zero
dependencies, Python 3.9+.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import unquote, urlparse

VERSION = "1.0.0"
PRODUCT_NAME = "TikTok Profile Ops Pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/zookrm"
REPO_URL = "https://github.com/benthepythondev00/oss-tiktok-profile-ops-pack"
LANDING_URL = REPO_URL
ATTRIBUTION_URL = PRODUCT_URL + "?utm_source=cli_report&utm_medium=oss_starter&utm_campaign=tiktok-profile-ops-pack"

REQUIRED_COLUMNS = ("profile_id", "username", "captured_at")
OPTIONAL_COLUMNS = (
    "display_name",
    "profile_url",
    "followers",
    "following",
    "likes",
    "videos",
    "avg_views",
    "avg_likes",
    "verified",
    "last_post_date",
    "bio",
)
COMPUTED_COLUMNS = (
    "likes_per_video",
    "avg_view_rate_pct",
    "avg_like_rate_pct",
    "days_since_last_post",
    "flags",
)
CANONICAL_COLUMNS = (
    "profile_id",
    "username",
    "display_name",
    "profile_url",
    "captured_at",
    "followers",
    "following",
    "likes",
    "videos",
    "avg_views",
    "avg_likes",
    "verified",
    "last_post_date",
    "likes_per_video",
    "avg_view_rate_pct",
    "avg_like_rate_pct",
    "days_since_last_post",
    "flags",
    "bio",
)
COUNT_FIELDS = ("followers", "following", "likes", "videos", "avg_views", "avg_likes")
ALIASES: Dict[str, Tuple[str, ...]] = {
    "profile_id": ("profile_id", "id", "account_id", "entity_id", "creator_id"),
    "username": ("username", "handle", "user", "account", "entity_name", "creator"),
    "display_name": ("display_name", "name", "full_name", "profile_name"),
    "profile_url": ("profile_url", "url", "link", "profile_link"),
    "captured_at": ("captured_at", "snapshot_date", "as_of_date", "date", "timestamp", "posted_at"),
    "followers": ("followers", "follower_count", "fans", "metric_value"),
    "following": ("following", "following_count", "friends"),
    "likes": ("likes", "total_likes", "like_count", "hearts", "heart_count"),
    "videos": ("videos", "video_count", "posts", "posts_count", "post_count"),
    "avg_views": ("avg_views", "average_views", "avg_video_views", "average_video_views", "views_per_video"),
    "avg_likes": ("avg_likes", "average_likes", "avg_video_likes", "average_video_likes"),
    "verified": ("verified", "is_verified", "verification"),
    "last_post_date": ("last_post_date", "last_post", "last_posted_at", "latest_post", "last_post_at"),
    "bio": ("bio", "biography", "description"),
}
CHANGE_ALIASES: Dict[str, Tuple[str, ...]] = {
    "id": ("id", "profile_id", "entity_id", "series_id"),
    "entity_name": ("entity_name", "name", "username", "entity", "label"),
    "metric_value": ("metric_value", "value", "amount"),
    "currency": ("currency", "curr", "unit", "metric_unit"),
    "captured_at": ("captured_at", "timestamp", "snapshot_date", "date", "time"),
}
FLAG_ORDER = (
    "future_post_date",
    "missing_profile_url",
    "invalid_profile_url",
    "missing_followers",
    "zero_followers",
    "missing_videos",
    "zero_videos",
    "missing_avg_views",
    "low_view_rate",
    "high_views",
    "no_post_date",
    "stale_profile",
    "inactive_profile",
)
YES_INPUTS = ("yes", "y", "true", "1")
NO_INPUTS = ("no", "n", "false", "0")
UNIT_RE = re.compile(r"^[A-Z][A-Z0-9_]{0,11}$")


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


def parse_date(value: Any, field: str, line_no: int) -> Optional[date]:
    parsed = parse_datetime(value, field, line_no, required=False)
    return parsed.date() if parsed is not None else None


def iso_z(value: datetime) -> str:
    value = value.astimezone(timezone.utc)
    if value.microsecond:
        return value.strftime("%Y-%m-%dT%H:%M:%S.%f").rstrip("0") + "Z"
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_count(value: Any, field: str, line_no: int) -> Optional[int]:
    text = _text(value).replace(",", "").replace("_", "")
    if text == "":
        return None
    try:
        number = int(text)
    except ValueError:
        raise InputError(f"Line {line_no}: {field} must be a whole number, got {_text(value)!r}") from None
    if number < 0:
        raise InputError(f"Line {line_no}: {field} cannot be negative")
    return number


def parse_yes_no(value: Any, field: str, line_no: int) -> str:
    text = _text(value).lower()
    if text == "" or text in NO_INPUTS:
        return "no"
    if text in YES_INPUTS:
        return "yes"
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


def parse_unit(value: Any, field: str, line_no: int) -> str:
    text = _text(value).upper()
    if not UNIT_RE.fullmatch(text):
        raise InputError(f"Line {line_no}: {field} must be a 1-12 character unit code, got {_text(value)!r}")
    return text


def is_valid_url(value: str) -> bool:
    if not value:
        return False
    if any(ch.isspace() for ch in value):
        return False
    parsed = urlparse(value)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc) and "." in parsed.netloc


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
        for key in ("rows", "profiles", "snapshots", "items", "data"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
        else:
            raise InputError("JSON object must contain a rows, profiles, snapshots, items or data array")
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


def score_row(
    raw: Dict[str, Any],
    mapped: Dict[str, str],
    line_no: int,
    as_of: date,
    high_views: int,
    min_view_rate: float,
    stale_days: int,
) -> Dict[str, Any]:
    def get(field: str) -> Any:
        header = mapped.get(field)
        return raw.get(header) if header is not None else None

    profile_id = _text(get("profile_id"))
    if not profile_id:
        raise InputError(f"Line {line_no}: profile_id is required")
    username = _text(get("username"))
    if not username:
        raise InputError(f"Line {line_no}: username is required")
    captured_at = parse_datetime(get("captured_at"), "captured_at", line_no, required=True)
    assert captured_at is not None
    counts = {field: parse_count(get(field), field, line_no) for field in COUNT_FIELDS}
    verified = parse_yes_no(get("verified"), "verified", line_no)
    last_post_date = parse_date(get("last_post_date"), "last_post_date", line_no)
    profile_url = _text(get("profile_url"))

    followers = counts["followers"]
    likes = counts["likes"]
    videos = counts["videos"]
    avg_views = counts["avg_views"]
    avg_likes = counts["avg_likes"]

    likes_per_video: Optional[float] = None
    if likes is not None and videos:
        likes_per_video = round2(likes / videos)
    avg_view_rate: Optional[float] = None
    if avg_views is not None and followers:
        avg_view_rate = round2(avg_views * 100.0 / followers)
    avg_like_rate: Optional[float] = None
    if avg_likes is not None and avg_views:
        avg_like_rate = round2(avg_likes * 100.0 / avg_views)
    days_since_last_post: Optional[int] = None
    if last_post_date is not None:
        days_since_last_post = (as_of - last_post_date).days

    flags: List[str] = []
    if days_since_last_post is not None and days_since_last_post < 0:
        flags.append("future_post_date")
    if not profile_url:
        flags.append("missing_profile_url")
    elif not is_valid_url(profile_url):
        flags.append("invalid_profile_url")
    if followers is None:
        flags.append("missing_followers")
    elif followers == 0:
        flags.append("zero_followers")
    if videos is None:
        flags.append("missing_videos")
    elif videos == 0:
        flags.append("zero_videos")
    if avg_views is None:
        flags.append("missing_avg_views")
    if avg_view_rate is not None and avg_view_rate < min_view_rate:
        flags.append("low_view_rate")
    if avg_views is not None and avg_views >= high_views:
        flags.append("high_views")
    if last_post_date is None:
        flags.append("no_post_date")
    elif days_since_last_post is not None and days_since_last_post > 0:
        if days_since_last_post > 90:
            flags.append("inactive_profile")
        elif days_since_last_post > stale_days:
            flags.append("stale_profile")

    scored: Dict[str, Any] = {
        "profile_id": profile_id,
        "username": username,
        "display_name": _text(get("display_name")),
        "profile_url": profile_url,
        "captured_at": iso_z(captured_at),
        "followers": followers,
        "following": counts["following"],
        "likes": likes,
        "videos": videos,
        "avg_views": avg_views,
        "avg_likes": avg_likes,
        "verified": verified,
        "last_post_date": last_post_date.isoformat() if last_post_date else "",
        "likes_per_video": likes_per_video,
        "avg_view_rate_pct": avg_view_rate,
        "avg_like_rate_pct": avg_like_rate,
        "days_since_last_post": days_since_last_post,
        "flags": ",".join(flags),
        "bio": _text(get("bio")),
    }
    mapped_headers = {header for header in mapped.values()}
    for header in raw:
        if header not in mapped_headers:
            scored[header] = raw.get(header, "")
    return scored


def summarize(rows: Sequence[Dict[str, Any]], as_of: date, ignored_duplicates: int) -> Dict[str, Any]:
    flag_counts: Dict[str, int] = {}
    for flag in FLAG_ORDER:
        count = sum(1 for row in rows if flag in str(row["flags"]).split(","))
        if count:
            flag_counts[flag] = count
    profile_ids = {str(row["profile_id"]) for row in rows}
    usernames = {str(row["username"]).lower() for row in rows}
    captured = sorted(str(row["captured_at"]) for row in rows)
    follower_values = [int(row["followers"]) for row in rows if row["followers"] is not None]
    like_values = [int(row["likes"]) for row in rows if row["likes"] is not None]
    video_values = [int(row["videos"]) for row in rows if row["videos"] is not None]
    view_values = [int(row["avg_views"]) for row in rows if row["avg_views"] is not None]
    top_profile = None
    follower_rows = [row for row in rows if row["followers"] is not None]
    if follower_rows:
        top = max(follower_rows, key=lambda row: int(row["followers"]))
        top_profile = {
            "profile_id": top["profile_id"],
            "username": top["username"],
            "followers": int(top["followers"]),
        }
    return {
        "as_of": as_of.isoformat(),
        "snapshots_reviewed": len(rows),
        "profiles": len(profile_ids),
        "unique_usernames": len(usernames),
        "ignored_duplicates": ignored_duplicates,
        "earliest_snapshot": captured[0] if captured else None,
        "latest_snapshot": captured[-1] if captured else None,
        "total_followers": sum(follower_values),
        "avg_followers": round2(sum(follower_values) / len(follower_values)) if follower_values else None,
        "total_likes": sum(like_values),
        "total_videos": sum(video_values),
        "avg_views_per_video": round2(sum(view_values) / len(view_values)) if view_values else None,
        "high_views_profiles": sum(1 for row in rows if "high_views" in str(row["flags"]).split(",")),
        "top_profile": top_profile,
        "flag_counts": flag_counts,
    }


def render_summary_markdown(summary: Dict[str, Any]) -> str:
    lines = [
        "# TikTok Profile Snapshot Audit Summary",
        "",
        f"- As of: {summary['as_of']}",
        f"- Snapshots reviewed: {summary['snapshots_reviewed']}",
        f"- Profiles: {summary['profiles']} ({summary['unique_usernames']} unique usernames)",
        f"- Ignored duplicate snapshots: {summary['ignored_duplicates']}",
    ]
    if summary["earliest_snapshot"] and summary["latest_snapshot"]:
        lines.append(f"- Snapshot range: {summary['earliest_snapshot']} to {summary['latest_snapshot']}")
    else:
        lines.append("- Snapshot range: n/a")
    lines.extend(
        [
            f"- Total followers: {summary['total_followers']:,}",
            (
                f"- Average followers: {summary['avg_followers']:,.2f}"
                if summary["avg_followers"] is not None
                else "- Average followers: n/a"
            ),
            f"- Total likes: {summary['total_likes']:,}",
            f"- Total videos: {summary['total_videos']:,}",
            (
                f"- Average views per video: {summary['avg_views_per_video']:,.2f}"
                if summary["avg_views_per_video"] is not None
                else "- Average views per video: n/a"
            ),
            f"- High-view profiles: {summary['high_views_profiles']}",
        ]
    )
    if summary["top_profile"]:
        top = summary["top_profile"]
        lines.append(f"- Top profile by followers: {top['profile_id']} ({top['followers']:,})")
    else:
        lines.append("- Top profile by followers: n/a")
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


def audit_report(
    input_path: str,
    as_of: date,
    high_views: int = 100000,
    min_view_rate: float = 20.0,
    stale_days: int = 30,
) -> Tuple[List[str], List[Dict[str, Any]], Dict[str, Any]]:
    if high_views < 1:
        raise InputError("--high-views must be 1 or more")
    if min_view_rate < 0:
        raise InputError("--min-view-rate cannot be negative")
    if stale_days < 1:
        raise InputError("--stale-days must be 1 or more")
    headers, raw_rows = load_rows(input_path)
    mapped = map_columns(headers, ALIASES)
    require_columns(mapped, REQUIRED_COLUMNS)
    seen: Dict[Tuple[str, str], Dict[str, Any]] = {}
    ignored_duplicates = 0
    scored_rows: List[Dict[str, Any]] = []
    for raw, line_no in raw_rows:
        row = score_row(raw, mapped, line_no, as_of, high_views, min_view_rate, stale_days)
        key = (row["profile_id"], row["captured_at"])
        if key in seen:
            if seen[key] == row:
                ignored_duplicates += 1
                continue
            raise InputError(
                f"Line {line_no}: conflicting snapshots for {row['profile_id']} at {row['captured_at']}"
            )
        seen[key] = row
        scored_rows.append(row)
    if not scored_rows:
        raise InputError("Input has no snapshot rows")
    summary = summarize(scored_rows, as_of, ignored_duplicates)
    report = {
        "generated_by": f"tiktok-ops {VERSION}",
        "as_of": as_of.isoformat(),
        "summary": summary,
        "profiles": scored_rows,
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
        currency = parse_unit(get(raw, "currency"), "currency", line_no)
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
    if not seen:
        raise InputError("Input has no observation rows")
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
        "generated_by": f"tiktok-ops {VERSION}",
        "summary": summary,
        "changes": changes,
        "attribution": attribution(),
    }
    return changes, ignored_duplicates, report


def render_changes_markdown(report: Dict[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        "# TikTok Profile Change Review",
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
        lines.append("| ID | Entity | Unit | Previous | Current | Change | Direction |")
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
        "count_fields": list(COUNT_FIELDS),
        "computed_columns": list(COMPUTED_COLUMNS),
        "flags": list(FLAG_ORDER),
        "aliases": {key: list(value) for key, value in ALIASES.items()},
    }


def make_handler(rows: List[Dict[str, Any]], summary: Dict[str, Any]):
    by_profile: Dict[str, List[Dict[str, Any]]] = {}
    for row in rows:
        by_profile.setdefault(str(row["profile_id"]), []).append(row)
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
                self._send(200, {"status": "ok", "snapshots": len(rows), "profiles": len(by_profile)})
            elif path == "/profiles":
                self._send(200, {"count": len(rows), "profiles": rows})
            elif path.startswith("/profiles/"):
                profile_id = unquote(path[len("/profiles/"):])
                found = by_profile.get(profile_id)
                if found is None:
                    self._send(404, {"error": "profile_not_found", "profile_id": profile_id})
                else:
                    self._send(200, {"profile_id": profile_id, "count": len(found), "profiles": found})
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
    high_views: int = 100000,
    min_view_rate: float = 20.0,
    stale_days: int = 30,
) -> Tuple[ThreadingHTTPServer, Dict[str, Any]]:
    as_of_date = as_of or datetime.now(timezone.utc).date()
    _, rows, report = audit_report(input_path, as_of_date, high_views, min_view_rate, stale_days)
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
    headers, rows, report = audit_report(
        args.input, as_of, args.high_views, args.min_view_rate, args.stale_days
    )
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
    server, summary = build_server(
        args.input,
        port=args.port,
        as_of=as_of,
        high_views=args.high_views,
        min_view_rate=args.min_view_rate,
        stale_days=args.stale_days,
    )
    port = server.server_address[1]
    sys.stdout.write(f"Serving {summary['snapshots_reviewed']} snapshots on http://127.0.0.1:{port}\n")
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
    files = ("profile_snapshots.csv", "pack_schema_sample.csv")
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
        prog="tiktok-ops",
        description="Audit TikTok profile snapshots and flag material metric changes without network calls.",
    )
    parser.add_argument("--version", action="version", version=f"tiktok-ops {VERSION}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit = subparsers.add_parser("audit", help="Validate and score a TikTok profile snapshot CSV or JSON export")
    audit.add_argument("input", help="Path to a .csv or .json export, or - for stdin")
    audit.add_argument("--as-of", default=None, help="Reference date in YYYY-MM-DD (default: today UTC)")
    audit.add_argument("--high-views", type=int, default=100000, help="Average views per video that flags a high-views profile")
    audit.add_argument("--min-view-rate", type=float, default=20.0, help="Average views per follower percent below which a profile is flagged")
    audit.add_argument("--stale-days", type=int, default=30, help="Days since last post that flag a stale profile")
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

    serve = subparsers.add_parser("serve", help="Serve scored profiles from a local read-only JSON API")
    serve.add_argument("input", help="Path to a TikTok profile snapshot CSV or JSON export")
    serve.add_argument("--port", type=int, default=8765, help="Port on 127.0.0.1 (default: 8765)")
    serve.add_argument("--as-of", default=None, help="Reference date in YYYY-MM-DD (default: today UTC)")
    serve.add_argument("--high-views", type=int, default=100000, help="High-views threshold")
    serve.add_argument("--min-view-rate", type=float, default=20.0, help="Minimum average views per follower percent")
    serve.add_argument("--stale-days", type=int, default=30, help="Days since last post before a profile is stale")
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
