#!/usr/bin/env python3
"""Apply the Douyin Video & Downloader Ops Pack V2 export rule to clip rows.

This is the whole checklist rule from the offline 3-node n8n workflow,
rewritten in about 50 lines of standard-library Python. It checks recorded
owner_permission, format, duration_sec and export_status. It does not verify a
license, fetch video or grant usage rights.

Usage:
  python3 example_export_rule.py
  python3 example_export_rule.py --csv sample_400.csv

CSV columns: clip_id, owner_permission, format, duration_sec, export_status
"""
from __future__ import annotations

import argparse
import csv
import io
from collections import Counter
from pathlib import Path

ALLOWED_FORMATS = {"mp4", "mov"}
MAX_DURATION_SEC = 3600
EXAMPLE_CSV = """clip_id,owner_permission,format,duration_sec,export_status
CLIP-01,authorized,mp4,45,ready
CLIP-02,authorized,flv,30,ready
CLIP-03,unknown,mp4,20,ready
"""
EXPECTED_EXAMPLE = [
    {"clip_id": "CLIP-01", "checklist_status": "export_ready", "export_eligible": True,
     "reason": "authorized_and_valid", "format": "mp4", "duration_sec": 45},
    {"clip_id": "CLIP-02", "checklist_status": "format_issue", "export_eligible": False,
     "reason": "unsupported_format", "format": "flv", "duration_sec": 30},
    {"clip_id": "CLIP-03", "checklist_status": "excluded_unverified_rights", "export_eligible": False,
     "reason": "unknown_usage_rights", "format": "mp4", "duration_sec": 20},
]
SAMPLE_COUNTS = {
    "export_ready": 265,
    "format_issue": 68,
    "excluded_unverified_rights": 67,
    "export_blocked": 0,
}


def evaluate(rows: list[dict]) -> list[dict]:
    out: list[dict] = []
    for row in rows:
        clip_id = str(row.get("clip_id") or "").strip()
        if not clip_id:
            raise ValueError("Each row needs clip_id")
        permission = str(row.get("owner_permission") or "").strip().lower()
        fmt = str(row.get("format") or "").strip().lower() or None
        export_status = str(row.get("export_status") or "").strip().lower()
        try:
            duration = float(row.get("duration_sec"))
        except (TypeError, ValueError):
            duration = None
        duration_value = duration if duration is not None and duration == duration else None
        base = {"clip_id": clip_id, "format": fmt, "duration_sec": duration_value}
        if permission != "authorized":
            out.append({**base, "checklist_status": "excluded_unverified_rights", "export_eligible": False,
                        "reason": "unknown_usage_rights"})
        elif fmt not in ALLOWED_FORMATS:
            out.append({**base, "checklist_status": "format_issue", "export_eligible": False,
                        "reason": "unsupported_format"})
        elif duration_value is None or duration_value <= 0 or duration_value > MAX_DURATION_SEC:
            out.append({**base, "checklist_status": "format_issue", "export_eligible": False,
                        "reason": "invalid_duration"})
        elif export_status not in ("ready", "completed"):
            out.append({**base, "checklist_status": "export_blocked", "export_eligible": False,
                        "reason": "export_status_" + (export_status or "missing")})
        else:
            out.append({**base, "checklist_status": "export_ready", "export_eligible": True,
                        "reason": "authorized_and_valid"})
    return out


def summarize(results: list[dict]) -> Counter:
    return Counter(item["checklist_status"] for item in results)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="optional CSV with clip_id, owner_permission, format, duration_sec, export_status")
    parser.add_argument("--expect-sample", action="store_true", help="exit non-zero unless counts match the documented 400-row sample")
    args = parser.parse_args(argv)
    text = args.csv.read_text(encoding="utf-8") if args.csv else EXAMPLE_CSV
    rows = list(csv.DictReader(io.StringIO(text)))
    results = evaluate(rows)
    counts = summarize(results)
    print(f"Checked {len(rows)} rows; counts: " + ", ".join(
        f"{key}={counts.get(key, 0)}" for key in ("export_ready", "format_issue", "excluded_unverified_rights", "export_blocked")
    ))
    if args.csv:
        if args.expect_sample:
            actual = {key: counts.get(key, 0) for key in SAMPLE_COUNTS}
            if actual != SAMPLE_COUNTS:
                print(f"FAIL: sample counts {actual} do not match documented {SAMPLE_COUNTS}")
                return 1
            print("PASS: sample counts match the documented 265 ready, 68 format issue and 67 excluded rows")
        return 0
    if results != EXPECTED_EXAMPLE:
        print("FAIL: example output does not match the documented three reference results")
        print(results)
        return 1
    for item in results:
        print(f"{item['clip_id']}: {item['checklist_status']} ({item['reason']})")
    print("PASS: example matches the documented three reference results")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
