#!/usr/bin/env python3
"""douyin-ops: normalize Douyin post exports into a review-ready download plan.

Reads Douyin post exports (Apify actor datasets as JSON, flat CSV or the
5-column schema shipped in the Douyin Video & Downloader Ops Pack), normalizes
post fields, drops repeated post ids, flags bad rows instead of crashing, and
writes:

  posts.jsonl        canonical records
  posts_handoff.json handoff payload for n8n or a webhook
  sheets.csv         Google Sheets-importable table
  duplicates.csv     dropped duplicate rows
  report.json        counts and warnings

Extra commands: audit, monitor (new or changed posts only), plan (download
manifest plus a curl shell script), payback (pack ROI model) and serve (local
read-only JSON API on 127.0.0.1).

Standard library only. Python 3.11+.

Paid sibling pack (3-node n8n workflow, 400-row sample, Notion blueprint, ROI
sheet): https://benthepythondev.gumroad.com/l/uandnc?utm_source=github_oss&utm_medium=cli&utm_campaign=factory_bundles
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import shlex
import sys
import tempfile
import threading
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

VERSION = "1.0.0"
PACK_PRICE_USD = Decimal("59")
PACK_URL = (
    "https://benthepythondev.gumroad.com/l/uandnc"
    "?utm_source=github_oss&utm_medium=cli&utm_campaign=factory_bundles"
)
PACK_DEFAULTS = {
    "hours_saved_weekly": Decimal("4"),
    "hourly_rate_usd": Decimal("65"),
    "replaced_saas_monthly_usd": Decimal("0"),
}

ALIASES: dict[str, tuple[str, ...]] = {
    "post_id": ("post id", "id", "aweme id", "video id"),
    "url": ("url", "post url", "link"),
    "share_url": ("share url", "shareurl"),
    "input_url": ("input url", "inputurl"),
    "type": ("type", "post type", "media type"),
    "status": ("status",),
    "status_reason": ("status reason", "statusreason", "reason"),
    "text": ("text", "caption", "description"),
    "author_name": ("author name", "author", "creator", "creator name", "entity name", "username", "nickname"),
    "author_id": ("author id", "authorid", "creator id"),
    "hashtags": ("hashtags", "tags"),
    "create_time": ("create time", "createtime", "created at", "create date", "createdate", "published at", "published", "date"),
    "duration_seconds": ("duration seconds", "duration", "durationseconds"),
    "video_url": ("video url", "videourl", "video", "download url", "mp4 url"),
    "video_quality": ("video quality", "videoquality", "quality"),
    "audio_url": ("audio url", "audiourl", "audio", "music url", "play url"),
    "cover_url": ("cover url", "coverurl", "cover", "thumbnail", "thumbnail url"),
    "images": ("images",),
    "image_count": ("image count", "imagecount"),
    "digg_count": ("digg count", "diggcount", "likes", "like count", "likecount", "likes count", "metric value"),
    "comment_count": ("comment count", "commentcount", "comments"),
    "share_count": ("share count", "sharecount", "shares"),
    "collect_count": ("collect count", "collectcount", "saves", "favorites", "collect"),
    "music_title": ("music title", "music", "music name", "sound"),
    "currency": ("currency", "curr"),
    "captured_at": ("captured at", "capturedat", "scraped at", "scrapedat", "fetched at", "fetchedat", "timestamp"),
    "source": ("source", "channel"),
}

SHEETS_HEADERS = (
    "Post ID",
    "Type",
    "Status",
    "Author",
    "Text",
    "Hashtags",
    "Likes",
    "Comments",
    "Shares",
    "Saves",
    "Video Quality",
    "Duration Seconds",
    "Video URL",
    "Audio URL",
    "Cover URL",
    "Images",
    "Create Time",
    "URL",
)

MONITOR_HEADERS = SHEETS_HEADERS + ("Change Type",)

PLAN_HEADERS = ("Post ID", "Kind", "Quality", "Filename", "URL")

FINGERPRINT_FIELDS = (
    "post_id",
    "type",
    "status",
    "text",
    "author_name",
    "author_id",
    "hashtags",
    "create_time",
    "duration_seconds",
    "video_quality",
    "image_count",
    "music_title",
)

WARNING_CODES = (
    "invalid_currency",
    "invalid_count",
    "invalid_duration",
    "invalid_timestamp",
    "invalid_type",
    "invalid_url",
    "missing_post_id",
    "negative_count",
)

MEDIA_EXTENSIONS = {".mp4", ".webm", ".mov", ".m4v", ".mp3", ".m4a", ".aac", ".jpg", ".jpeg", ".png", ".webp"}
DEFAULT_EXTENSIONS = {"video": ".mp4", "audio": ".mp3", "cover": ".jpg", "images": ".jpg"}
PLAN_KINDS = ("video", "audio", "cover", "images", "all")

EMPTY_TOKENS = {"", "null", "none", "nan"}
CURRENCY_RE = re.compile(r"^[A-Z]{3}$")
ID_FROM_URL_RE = re.compile(r"/(?:video|note)/(\d{6,})")
ID_FROM_MODAL_RE = re.compile(r"modal_id=(\d{6,})")
NUMERIC_ID_RE = re.compile(r"^\d{6,}$")
HASHTAG_RE = re.compile(r"#([^\s#]+)")
TIMESTAMP_NUMERIC_RE = re.compile(r"^\d{9,11}$")


def _norm_key(text: str) -> str:
    return re.sub(r"[\s_\-]+", " ", text.strip().lower())


ALIAS_LOOKUP = {
    _norm_key(alias): canonical
    for canonical, names in ALIASES.items()
    for alias in (canonical, *names)
}


def _clean(value) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    return "" if text.lower() in EMPTY_TOKENS else text


def _parse_csv(text: str) -> list[dict]:
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError("input CSV has no header row")
    return [dict(row) for row in reader]


def load_rows(path: str) -> list[dict]:
    """Load rows from a .csv/.json file, or stdin when path is '-'."""
    if path == "-":
        text = sys.stdin.read()
    else:
        text = Path(path).read_text(encoding="utf-8")
    stripped = text.lstrip()
    if path.lower().endswith(".json") or stripped[:1] in ("[", "{"):
        data = json.loads(text)
        if isinstance(data, dict):
            for key in ("rows", "posts", "items", "data"):
                if isinstance(data.get(key), list):
                    data = data[key]
                    break
        if not isinstance(data, list):
            raise ValueError("JSON input must be a list of objects or an object with a rows, posts, items or data array")
        return [row for row in data if isinstance(row, dict)]
    return _parse_csv(text)


def _parse_timestamp(value) -> str | None:
    text = _clean(value)
    if not text:
        return None
    try:
        if TIMESTAMP_NUMERIC_RE.match(text):
            dt = datetime.fromtimestamp(int(text), tz=timezone.utc)
        elif re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
            dt = datetime.fromisoformat(text).replace(tzinfo=timezone.utc)
        else:
            dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (ValueError, OverflowError, OSError):
        return None


def _parse_count(value) -> tuple[int | None, str | None]:
    """Return (count, warning code) for a statistics cell."""
    text = _clean(value)
    if not text:
        return None, None
    try:
        amount = Decimal(text)
    except InvalidOperation:
        return None, "invalid_count"
    if not amount.is_finite():
        return None, "invalid_count"
    rounded = int(amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    if rounded < 0:
        return rounded, "negative_count"
    return rounded, None


def _parse_duration(value) -> tuple[str | None, str | None]:
    text = _clean(value).replace(",", ".")
    if not text:
        return None, None
    try:
        amount = Decimal(text)
    except InvalidOperation:
        return None, "invalid_duration"
    if not amount.is_finite() or amount < 0:
        return None, "invalid_duration"
    return format(amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), "f"), None


def _parse_hashtags(raw) -> list[str]:
    names: list[str] = []
    if isinstance(raw, list):
        for entry in raw:
            if isinstance(entry, dict):
                names.append(_clean(entry.get("name") or entry.get("title")))
            else:
                names.append(_clean(entry))
    elif isinstance(raw, str):
        names.extend(part for part in re.split(r"[,;\s]+", raw) if part)
    seen: set[str] = set()
    out: list[str] = []
    for name in names:
        tag = name.lstrip("#").strip()
        if tag and tag not in seen:
            seen.add(tag)
            out.append(tag)
    return out


def _hashtags_from_text(text: str) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for match in HASHTAG_RE.findall(text):
        tag = match.strip(".,!?;:()[]\"'").lstrip("#")
        if tag and tag not in seen:
            seen.add(tag)
            out.append(tag)
    return out


def _image_urls(raw) -> list[str]:
    urls: list[str] = []
    if isinstance(raw, list):
        for entry in raw:
            if isinstance(entry, dict):
                urls.append(_clean(entry.get("url") or entry.get("link") or entry.get("src")))
            else:
                urls.append(_clean(entry))
    elif isinstance(raw, str):
        urls.extend(part.strip() for part in re.split(r"[|;\n]+", raw))
    return [url for url in urls if url]


def _extract_id_from_text(text: str) -> str:
    if not text:
        return ""
    for pattern in (ID_FROM_URL_RE, ID_FROM_MODAL_RE):
        match = pattern.search(text)
        if match:
            return match.group(1)
    return ""


def _check_url(value: str, field: str, row_number: int, warnings: list[dict]) -> str:
    text = _clean(value)
    if not text:
        return ""
    if re.match(r"^https?://", text):
        return text
    warnings.append({"row": row_number, "code": "invalid_url", "field": field})
    return ""


def _map_row(row: dict, row_number: int, warnings: list[dict]) -> dict:
    canonical: dict[str, object] = {}
    for raw_key, raw_value in row.items():
        if raw_key is None:
            continue
        key = ALIAS_LOOKUP.get(_norm_key(str(raw_key)))
        if key and key not in canonical:
            canonical[key] = raw_value

    stats = row.get("statistics") if isinstance(row.get("statistics"), dict) else {}
    author = row.get("authorMeta") if isinstance(row.get("authorMeta"), dict) else {}
    music = row.get("musicMeta") if isinstance(row.get("musicMeta"), dict) else {}
    video_meta = row.get("videoMeta") if isinstance(row.get("videoMeta"), dict) else {}

    def warn(code: str, field: str) -> None:
        warnings.append({"row": row_number, "code": code, "field": field})

    def flat(key: str) -> str:
        return _clean(canonical.get(key))

    post_id = flat("post_id")
    raw_url = flat("url")
    share_url = flat("share_url")
    input_url = flat("input_url")
    if not post_id:
        post_id = (
            _extract_id_from_text(raw_url)
            or _extract_id_from_text(share_url)
            or _extract_id_from_text(input_url)
        )
    generated_id = False
    if not post_id:
        post_id = f"POST-{row_number:04d}"
        generated_id = True
        warn("missing_post_id", "post_id")

    url = _check_url(raw_url, "url", row_number, warnings)
    share = _check_url(share_url, "share_url", row_number, warnings)

    video_url = _check_url(flat("video_url"), "video_url", row_number, warnings)
    audio_url = _check_url(flat("audio_url") or _clean(music.get("playUrl")), "audio_url", row_number, warnings)
    cover_url = _check_url(flat("cover_url") or _clean(video_meta.get("cover")), "cover_url", row_number, warnings)

    images: list[str] = []
    for raw_image in _image_urls(row.get("images") if row.get("images") is not None else canonical.get("images")):
        checked = _check_url(raw_image, "images", row_number, warnings)
        if checked:
            images.append(checked)

    raw_type = flat("type")
    type_key = raw_type.lower().replace("_", "").replace("-", "")
    if type_key == "":
        post_type = "video"
    elif type_key == "video":
        post_type = "video"
    elif type_key in ("imagetext", "image", "photo", "images"):
        post_type = "imageText"
    else:
        warn("invalid_type", "type")
        post_type = "video"
    if type_key == "":
        if not video_url and images:
            post_type = "imageText"
    if not url:
        url = share
    if not url and not generated_id and NUMERIC_ID_RE.match(post_id):
        section = "note" if post_type == "imageText" else "video"
        url = f"https://www.douyin.com/{section}/{post_id}"

    raw_hashtags = row.get("hashtags") if row.get("hashtags") is not None else canonical.get("hashtags")
    hashtags = _parse_hashtags(raw_hashtags)
    text = flat("text")
    if not hashtags and text:
        hashtags = _hashtags_from_text(text)

    author_name = _clean(author.get("name")) or flat("author_name")
    author_id = _clean(author.get("id")) or flat("author_id")
    music_title = _clean(music.get("title")) or flat("music_title")

    create_raw = _clean(canonical.get("create_time"))
    create_time = _parse_timestamp(create_raw) if create_raw else None
    if create_raw and create_time is None:
        warn("invalid_timestamp", "create_time")

    duration_raw = _clean(canonical.get("duration_seconds"))
    duration_seconds, duration_warning = _parse_duration(duration_raw)
    if duration_warning:
        warn(duration_warning, "duration_seconds")

    def count_from(stat_key: str, flat_key: str) -> int | None:
        source_value = stats.get(stat_key) if stats.get(stat_key) is not None else canonical.get(flat_key)
        value, warning = _parse_count(source_value)
        if warning:
            warn(warning, flat_key)
        return value

    digg_count = count_from("diggCount", "digg_count")
    comment_count = count_from("commentCount", "comment_count")
    share_count = count_from("shareCount", "share_count")
    collect_count = count_from("collectCount", "collect_count")

    captured_raw = flat("captured_at")
    captured_at = _parse_timestamp(captured_raw) if captured_raw else None
    if captured_raw and captured_at is None:
        warn("invalid_timestamp", "captured_at")

    currency = flat("currency").upper() or "CNY"
    if not CURRENCY_RE.match(currency):
        warn("invalid_currency", "currency")

    image_count = len(images)
    if not images and flat("image_count"):
        parsed_count, warning = _parse_count(flat("image_count"))
        if warning:
            warn(warning, "image_count")
        image_count = parsed_count or 0

    return {
        "post_id": post_id,
        "url": url,
        "type": post_type,
        "status": flat("status").lower() or "ok",
        "status_reason": flat("status_reason"),
        "text": text,
        "author_name": author_name,
        "author_id": author_id,
        "hashtags": hashtags,
        "create_time": create_time,
        "duration_seconds": duration_seconds,
        "video_url": video_url,
        "video_quality": flat("video_quality"),
        "audio_url": audio_url,
        "cover_url": cover_url,
        "images": images,
        "image_count": image_count,
        "digg_count": digg_count,
        "comment_count": comment_count,
        "share_count": share_count,
        "collect_count": collect_count,
        "music_title": music_title,
        "currency": currency,
        "captured_at": captured_at,
        "source": flat("source") or "import",
    }


def _fingerprint(post: dict) -> str:
    payload = {field: post.get(field) for field in FINGERPRINT_FIELDS}
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()[:16]


def normalize_rows(rows: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    """Return (posts, duplicates, warnings). First row wins for a repeated post id."""
    warnings: list[dict] = []
    posts: list[dict] = []
    duplicates: list[dict] = []
    seen: dict[str, int] = {}
    for row_number, row in enumerate(rows, start=1):
        post = _map_row(row, row_number, warnings)
        post_id = post["post_id"]
        if post_id in seen:
            duplicates.append({
                "row": row_number,
                "post_id": post_id,
                "duplicate_of_row": seen[post_id],
                "reason": "post_id",
            })
            continue
        seen[post_id] = row_number
        posts.append(post)
    return posts, duplicates, warnings


def build_report(rows: list[dict], posts: list[dict], duplicates: list[dict], warnings: list[dict]) -> dict:
    type_counts: dict[str, int] = {}
    status_counts: dict[str, int] = {}
    quality_counts: dict[str, int] = {}
    totals = {"likes": 0, "comments": 0, "shares": 0, "saves": 0}
    for post in posts:
        type_counts[post["type"]] = type_counts.get(post["type"], 0) + 1
        status_counts[post["status"]] = status_counts.get(post["status"], 0) + 1
        quality = post["video_quality"] or "none"
        quality_counts[quality] = quality_counts.get(quality, 0) + 1
        totals["likes"] += post["digg_count"] or 0
        totals["comments"] += post["comment_count"] or 0
        totals["shares"] += post["share_count"] or 0
        totals["saves"] += post["collect_count"] or 0
    warning_counts: dict[str, int] = {}
    for warning in warnings:
        warning_counts[warning["code"]] = warning_counts.get(warning["code"], 0) + 1
    return {
        "rows_read": len(rows),
        "accepted": len(posts),
        "duplicates": len(duplicates),
        "warnings_count": len(warnings),
        "warning_counts": dict(sorted(warning_counts.items())),
        "type_counts": dict(sorted(type_counts.items())),
        "status_counts": dict(sorted(status_counts.items())),
        "quality_counts": dict(sorted(quality_counts.items())),
        "totals": totals,
        "warnings": warnings,
        "attribution": {
            "tool": "douyin-ops",
            "version": VERSION,
            "license": "MIT",
            "pack_url": PACK_URL,
            "pack_price_usd": str(PACK_PRICE_USD),
        },
    }


def _write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def _sheet_row(post: dict) -> dict:
    return {
        "Post ID": post["post_id"],
        "Type": post["type"],
        "Status": post["status"],
        "Author": post["author_name"],
        "Text": post["text"],
        "Hashtags": " ".join("#" + tag for tag in post["hashtags"]),
        "Likes": "" if post["digg_count"] is None else post["digg_count"],
        "Comments": "" if post["comment_count"] is None else post["comment_count"],
        "Shares": "" if post["share_count"] is None else post["share_count"],
        "Saves": "" if post["collect_count"] is None else post["collect_count"],
        "Video Quality": post["video_quality"],
        "Duration Seconds": post["duration_seconds"] or "",
        "Video URL": post["video_url"],
        "Audio URL": post["audio_url"],
        "Cover URL": post["cover_url"],
        "Images": post["image_count"] or "",
        "Create Time": post["create_time"] or "",
        "URL": post["url"],
    }


def _write_csv(path: Path, headers: tuple[str, ...], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(headers), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def write_normalize(out: Path, posts: list[dict], duplicates: list[dict], report: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with (out / "posts.jsonl").open("w", encoding="utf-8", newline="\n") as handle:
        for post in posts:
            handle.write(json.dumps(post, sort_keys=True, ensure_ascii=False) + "\n")
    _write_json(out / "posts_handoff.json", {
        "generated_by": f"douyin-ops {VERSION}",
        "count": len(posts),
        "posts": posts,
    })
    _write_csv(out / "sheets.csv", SHEETS_HEADERS, [_sheet_row(post) for post in posts])
    _write_csv(out / "duplicates.csv", ("row", "post_id", "duplicate_of_row", "reason"), duplicates)
    _write_json(out / "report.json", report)


def write_monitor(out: Path, changed: list[dict], duplicates: list[dict], report: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with (out / "new_posts.jsonl").open("w", encoding="utf-8", newline="\n") as handle:
        for item in changed:
            record = dict(item["post"])
            record["change_type"] = item["change_type"]
            handle.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")
    _write_json(out / "new_posts.json", {
        "generated_by": f"douyin-ops {VERSION}",
        "monitor_id": report["monitor_id"],
        "count": len(changed),
        "posts": [{**item["post"], "change_type": item["change_type"]} for item in changed],
    })
    sheet_rows = []
    for item in changed:
        row = _sheet_row(item["post"])
        row["Change Type"] = item["change_type"]
        sheet_rows.append(row)
    _write_csv(out / "new_posts.csv", MONITOR_HEADERS, sheet_rows)
    _write_csv(out / "duplicates.csv", ("row", "post_id", "duplicate_of_row", "reason"), duplicates)
    _write_json(out / "report.json", report)


def _load_state(path: Path) -> dict:
    if not path.exists():
        return {"version": 1, "monitor_id": "", "posts": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("posts"), dict):
        raise ValueError(f"state file {path} is not a douyin-ops monitor state")
    return data


def _save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(state, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
        os.replace(tmp_name, path)
    except BaseException:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def run_monitor(rows_list: list[dict], monitor_id: str, state_path: Path, now: str, dry_run: bool) -> tuple[list[dict], list[dict], dict, dict]:
    posts, duplicates, warnings = normalize_rows(rows_list)
    state = _load_state(state_path)
    if state.get("monitor_id") and state["monitor_id"] != monitor_id:
        raise ValueError(
            f"state file {state_path} belongs to monitor_id {state['monitor_id']!r}, not {monitor_id!r}"
        )
    state["monitor_id"] = monitor_id
    known = state["posts"]
    changed: list[dict] = []
    new_count = 0
    changed_count = 0
    unchanged_count = 0
    for post in posts:
        fingerprint = _fingerprint(post)
        previous = known.get(post["post_id"])
        if previous is None:
            change_type = "new"
            new_count += 1
        elif previous.get("fingerprint") != fingerprint:
            change_type = "changed"
            changed_count += 1
        else:
            unchanged_count += 1
            previous["last_seen"] = now
            continue
        entry = dict(previous or {})
        entry["fingerprint"] = fingerprint
        if change_type == "new":
            entry["first_seen"] = now
        else:
            entry["last_changed"] = now
        entry["last_seen"] = now
        known[post["post_id"]] = entry
        changed.append({"post": post, "change_type": change_type})
    report = build_report(rows_list, posts, duplicates, warnings)
    report.update({
        "monitor_id": monitor_id,
        "new": new_count,
        "changed": changed_count,
        "unchanged": unchanged_count,
        "state_file": str(state_path),
        "dry_run": dry_run,
    })
    return changed, duplicates, report, state


def _file_extension(url: str, kind: str) -> str:
    suffix = Path(urlparse(url).path).suffix.lower()
    if suffix in MEDIA_EXTENSIONS:
        return suffix
    return DEFAULT_EXTENSIONS[kind]


def build_plan(posts: list[dict], kind: str) -> list[dict]:
    """Return ordered download items for the accepted posts of status ok."""
    wanted = ("video", "audio", "cover", "images") if kind == "all" else (kind,)
    items: list[dict] = []
    for post in posts:
        if post["status"] != "ok":
            continue
        safe_id = re.sub(r"[^A-Za-z0-9_-]+", "_", post["post_id"]) or "post"
        for media_kind in wanted:
            if media_kind == "video":
                if not post["video_url"]:
                    continue
                ext = _file_extension(post["video_url"], "video")
                items.append({
                    "post_id": post["post_id"],
                    "kind": "video",
                    "quality": post["video_quality"],
                    "filename": f"{safe_id}-video{ext}",
                    "url": post["video_url"],
                })
            elif media_kind == "audio":
                if not post["audio_url"]:
                    continue
                ext = _file_extension(post["audio_url"], "audio")
                items.append({
                    "post_id": post["post_id"],
                    "kind": "audio",
                    "quality": "",
                    "filename": f"{safe_id}-audio{ext}",
                    "url": post["audio_url"],
                })
            elif media_kind == "cover":
                if not post["cover_url"]:
                    continue
                ext = _file_extension(post["cover_url"], "cover")
                items.append({
                    "post_id": post["post_id"],
                    "kind": "cover",
                    "quality": "",
                    "filename": f"{safe_id}-cover{ext}",
                    "url": post["cover_url"],
                })
            elif media_kind == "images":
                for index, image_url in enumerate(post["images"], start=1):
                    ext = _file_extension(image_url, "images")
                    items.append({
                        "post_id": post["post_id"],
                        "kind": "images",
                        "quality": "",
                        "filename": f"{safe_id}-image-{index}{ext}",
                        "url": image_url,
                    })
    return items


def write_plan(out: Path, posts: list[dict], items: list[dict]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    _write_json(out / "download_plan.json", {
        "generated_by": f"douyin-ops {VERSION}",
        "count": len(items),
        "downloads": items,
    })
    _write_csv(out / "download_plan.csv", PLAN_HEADERS, [
        {
            "Post ID": item["post_id"],
            "Kind": item["kind"],
            "Quality": item["quality"],
            "Filename": item["filename"],
            "URL": item["url"],
        }
        for item in items
    ])
    lines = [
        "#!/bin/sh",
        f"# Generated by douyin-ops {VERSION} from {len(posts)} posts.",
        "set -eu",
        "mkdir -p downloads",
    ]
    for item in items:
        target = f"downloads/{item['filename']}"
        lines.append(f"curl -L --fail --retry 2 --output {shlex.quote(target)} {shlex.quote(item['url'])}")
    (out / "download.sh").write_text("\n".join(lines) + "\n", encoding="utf-8")


def compute_payback(
    hours_saved_weekly: Decimal,
    hourly_rate_usd: Decimal,
    replaced_saas_monthly_usd: Decimal,
    pack_price_usd: Decimal,
) -> dict:
    weeks_per_year = Decimal("52")
    days_per_month = Decimal("30.44")
    monthly_time_value = (hours_saved_weekly * hourly_rate_usd * weeks_per_year / Decimal("12")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    monthly_benefit = (monthly_time_value + replaced_saas_monthly_usd).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    if monthly_benefit > 0:
        payback_days = (pack_price_usd / (monthly_benefit / days_per_month)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        payback_days_out = format(payback_days, "f")
    else:
        payback_days_out = None
    first_year_net = (monthly_benefit * Decimal("12") - pack_price_usd).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    return {
        "inputs": {
            "hours_saved_weekly": format(hours_saved_weekly, "f"),
            "hourly_rate_usd": format(hourly_rate_usd, "f"),
            "replaced_saas_monthly_usd": format(replaced_saas_monthly_usd, "f"),
            "pack_price_usd": format(pack_price_usd, "f"),
        },
        "monthly_time_value_usd": format(monthly_time_value, "f"),
        "monthly_benefit_usd": format(monthly_benefit, "f"),
        "payback_days": payback_days_out,
        "first_year_net_usd": format(first_year_net, "f"),
        "note": "Editable model inputs, not a guarantee of savings.",
    }


def build_dataset(rows: list[dict]) -> dict:
    posts, duplicates, warnings = normalize_rows(rows)
    return {
        "posts": posts,
        "duplicates": duplicates,
        "warnings": warnings,
        "report": build_report(rows, posts, duplicates, warnings),
    }


def _filter_posts(posts: list[dict], query: dict[str, list[str]]) -> list[dict]:
    def first(name: str) -> str:
        values = query.get(name) or []
        return values[0].strip() if values else ""

    needle = first("q").lower()
    post_type = first("type").lower()
    status = first("status").lower()
    quality = first("quality").lower()
    author = first("author").lower()
    min_likes_raw = first("min_likes")
    min_likes = None
    if min_likes_raw:
        try:
            min_likes = int(min_likes_raw)
        except ValueError as exc:
            raise ValueError("min_likes must be an integer") from exc
    out: list[dict] = []
    for post in posts:
        if post_type and post["type"].lower() != post_type:
            continue
        if status and post["status"].lower() != status:
            continue
        if quality and post["video_quality"].lower() != quality:
            continue
        if author and author not in post["author_name"].lower():
            continue
        if min_likes is not None and (post["digg_count"] or 0) < min_likes:
            continue
        if needle:
            haystack = " ".join([
                post["post_id"],
                post["text"],
                post["author_name"],
                post["music_title"],
                " ".join(post["hashtags"]),
            ]).lower()
            if needle not in haystack:
                continue
        out.append(post)
    return out


SCHEMA_DOC = {
    "fields": [
        "post_id", "url", "type", "status", "status_reason", "text", "author_name", "author_id",
        "hashtags", "create_time", "duration_seconds", "video_url", "video_quality", "audio_url",
        "cover_url", "images", "image_count", "digg_count", "comment_count", "share_count",
        "collect_count", "music_title", "currency", "captured_at", "source",
    ],
    "aliases": {key: list(names) for key, names in ALIASES.items()},
    "warning_codes": list(WARNING_CODES),
    "input_formats": ["Apify douyin-video-scraper dataset JSON", "flat CSV or JSON", "5-column pack schema CSV"],
}


class DouyinApiHandler(BaseHTTPRequestHandler):
    dataset: dict = {}
    tool_version: str = VERSION

    def log_message(self, format, *args):  # noqa: A002 - silence request logging in tests and CLI use
        return

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802 - stdlib handler naming
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        query = parse_qs(parsed.query)
        posts = self.dataset.get("posts", [])
        if path == "/health":
            self._send_json(200, {"status": "ok", "tool": "douyin-ops", "version": self.tool_version})
            return
        if path == "/schema":
            self._send_json(200, {**SCHEMA_DOC, "tool": "douyin-ops", "version": self.tool_version})
            return
        if path == "/summary":
            self._send_json(200, self.dataset.get("report", {}))
            return
        if path == "/posts":
            try:
                filtered = _filter_posts(posts, query)
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
                return
            self._send_json(200, {"total": len(posts), "count": len(filtered), "posts": filtered})
            return
        if path.startswith("/posts/"):
            post_id = unquote(path[len("/posts/"):])
            match = next((post for post in posts if post["post_id"] == post_id), None)
            if match is None:
                self._send_json(404, {"error": "post not found", "post_id": post_id})
                return
            self._send_json(200, match)
            return
        self._send_json(404, {"error": "not found", "path": path})

    def _method_not_allowed(self) -> None:
        self._send_json(405, {"error": "method not allowed"})

    do_POST = _method_not_allowed
    do_PUT = _method_not_allowed
    do_PATCH = _method_not_allowed
    do_DELETE = _method_not_allowed


def make_server(input_path: str, host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    rows = load_rows(input_path)
    dataset = build_dataset(rows)

    class Handler(DouyinApiHandler):
        pass

    Handler.dataset = dataset
    server = ThreadingHTTPServer((host, port), Handler)
    return server


def _print_json(obj) -> None:
    print(json.dumps(obj, sort_keys=True, ensure_ascii=False))


def cmd_normalize(args) -> int:
    rows = load_rows(args.input)
    posts, duplicates, warnings = normalize_rows(rows)
    report = build_report(rows, posts, duplicates, warnings)
    out = Path(args.out)
    write_normalize(out, posts, duplicates, report)
    summary = {
        "accepted": len(posts),
        "duplicates": len(duplicates),
        "out": str(out),
        "rows_read": len(rows),
        "warnings_count": len(warnings),
    }
    if args.strict and (duplicates or warnings):
        summary["strict_failed"] = True
        _print_json(summary)
        return 1
    _print_json(summary)
    return 0


def cmd_audit(args) -> int:
    rows = load_rows(args.input)
    posts, duplicates, warnings = normalize_rows(rows)
    report = build_report(rows, posts, duplicates, warnings)
    _print_json(report)
    if args.strict and (duplicates or warnings):
        return 1
    return 0


def cmd_monitor(args) -> int:
    rows = load_rows(args.input)
    now = args.now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    state_path = Path(args.state)
    changed, duplicates, report, state = run_monitor(rows, args.monitor_id, state_path, now, args.dry_run)
    out = Path(args.out)
    write_monitor(out, changed, duplicates, report)
    if not args.dry_run:
        _save_state(state_path, state)
    summary = {
        "accepted": report["accepted"],
        "changed": report["changed"],
        "duplicates": report["duplicates"],
        "monitor_id": args.monitor_id,
        "new": report["new"],
        "out": str(out),
        "rows_read": report["rows_read"],
        "unchanged": report["unchanged"],
        "warnings_count": report["warnings_count"],
    }
    if args.strict and (duplicates or report["warnings_count"]):
        summary["strict_failed"] = True
        _print_json(summary)
        return 1
    _print_json(summary)
    return 0


def cmd_plan(args) -> int:
    rows = load_rows(args.input)
    posts, duplicates, warnings = normalize_rows(rows)
    items = build_plan(posts, args.kind)
    out = Path(args.out)
    write_plan(out, posts, items)
    planned_posts = {item["post_id"] for item in items}
    kind_counts: dict[str, int] = {}
    for item in items:
        kind_counts[item["kind"]] = kind_counts.get(item["kind"], 0) + 1
    summary = {
        "downloads": len(items),
        "kinds": dict(sorted(kind_counts.items())),
        "out": str(out),
        "posts_read": len(rows),
        "skipped": len(posts) - len(planned_posts),
    }
    _print_json(summary)
    return 0


def cmd_payback(args) -> int:
    result = compute_payback(
        Decimal(str(args.hours_saved_weekly)),
        Decimal(str(args.hourly_rate)),
        Decimal(str(args.saas_monthly)),
        Decimal(str(args.pack_price)),
    )
    _print_json(result)
    return 0


def cmd_serve(args) -> int:
    server = make_server(args.input, args.host, args.port)
    print(json.dumps({
        "tool": "douyin-ops",
        "version": VERSION,
        "listening": f"http://{server.server_address[0]}:{server.server_address[1]}",
        "routes": ["/health", "/schema", "/summary", "/posts", "/posts/{post_id}"],
    }, sort_keys=True), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="douyin-ops",
        description="Normalize Douyin post exports into a clean, duplicate-free download plan.",
    )
    parser.add_argument("--version", action="version", version=f"douyin-ops {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_norm = sub.add_parser("normalize", help="Normalize rows and write handoff files.")
    p_norm.add_argument("input", help="CSV or JSON file, or - for stdin")
    p_norm.add_argument("--out", required=True, help="Output directory")
    p_norm.add_argument("--strict", action="store_true", help="Exit 1 when duplicates or warnings exist")
    p_norm.set_defaults(func=cmd_normalize)

    p_audit = sub.add_parser("audit", help="Print the report as JSON without writing files.")
    p_audit.add_argument("input", help="CSV or JSON file, or - for stdin")
    p_audit.add_argument("--strict", action="store_true", help="Exit 1 when duplicates or warnings exist")
    p_audit.set_defaults(func=cmd_audit)

    p_mon = sub.add_parser("monitor", help="Emit only new or changed posts and update a monitor state file.")
    p_mon.add_argument("input", help="CSV or JSON file, or - for stdin")
    p_mon.add_argument("--state", required=True, help="Path to the monitor state JSON file")
    p_mon.add_argument("--out", required=True, help="Output directory")
    p_mon.add_argument("--monitor-id", default="douyin-video-ops", help="Stable name for this saved search")
    p_mon.add_argument("--now", help="Override the run timestamp (ISO 8601, for reproducible runs)")
    p_mon.add_argument("--dry-run", action="store_true", help="Do not update the state file")
    p_mon.add_argument("--strict", action="store_true", help="Exit 1 when duplicates or warnings exist")
    p_mon.set_defaults(func=cmd_monitor)

    p_plan = sub.add_parser("plan", help="Write a download manifest, CSV and curl shell script.")
    p_plan.add_argument("input", help="CSV or JSON file, or - for stdin")
    p_plan.add_argument("--out", required=True, help="Output directory")
    p_plan.add_argument("--kind", choices=PLAN_KINDS, default="video", help="Media kind to include (default video)")
    p_plan.set_defaults(func=cmd_plan)

    p_pay = sub.add_parser("payback", help="Model monthly value, payback days and first-year net.")
    p_pay.add_argument("--hours-saved-weekly", default=str(PACK_DEFAULTS["hours_saved_weekly"]))
    p_pay.add_argument("--hourly-rate", default=str(PACK_DEFAULTS["hourly_rate_usd"]))
    p_pay.add_argument("--saas-monthly", default=str(PACK_DEFAULTS["replaced_saas_monthly_usd"]))
    p_pay.add_argument("--pack-price", default=str(PACK_PRICE_USD))
    p_pay.set_defaults(func=cmd_payback)

    p_serve = sub.add_parser("serve", help="Serve normalized posts over a local read-only JSON API.")
    p_serve.add_argument("input", help="CSV or JSON file, or - for stdin")
    p_serve.add_argument("--host", default="127.0.0.1", help="Bind address (default 127.0.0.1)")
    p_serve.add_argument("--port", type=int, default=8765, help="Port (default 8765, 0 picks a free port)")
    p_serve.set_defaults(func=cmd_serve)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"douyin-ops: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
