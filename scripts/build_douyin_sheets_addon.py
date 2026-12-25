#!/usr/bin/env python3
"""Build and verify the Douyin Video & Downloader Ops Pack Google Sheets Add-on package."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDON_DIR = ROOT / "products" / "douyin-video-downloader-ops-pack" / "sheets-addon"
PUBLIC_DIR = ROOT / "sheets-addons" / "douyin-video-downloader-ops-pack"
V2_DIR = ROOT / "products" / "douyin-video-downloader-ops-pack" / "v2"
PACKS_FONT_DIR = ROOT / "packs" / "douyin-video-downloader-ops-pack"

FONT_FILES = [
    "bricolage-grotesque.woff2",
    "plus-jakarta-sans.woff2",
    "OFL-bricolage-grotesque.txt",
    "OFL-plus-jakarta-sans.txt",
]

ZIP_MEMBERS = [
    ("appsscript.json", ADDON_DIR / "appsscript.json"),
    ("Evaluator.gs", ADDON_DIR / "Evaluator.gs"),
    ("Code.gs", ADDON_DIR / "Code.gs"),
    ("Sidebar.html", ADDON_DIR / "Sidebar.html"),
    ("README.md", ADDON_DIR / "README.md"),
    ("sample_400.csv", V2_DIR / "douyin-video-downloader-ops-pack_sample_400.csv"),
]

REQUIRED_ASSETS = {
    "icon-32.png": (32, 32),
    "icon-128.png": (128, 128),
    "banner-220x140.png": (220, 140),
    "screenshot-1280x800.png": (1280, 800),
}


def evaluate_row_py(row: dict[str, object]) -> dict[str, object]:
    clip_id = str(row.get("clip_id") or "").strip()
    perm = str(row.get("owner_permission") or "").strip().lower()
    fmt = str(row.get("format") or "").strip().lower()
    raw_dur = row.get("duration_sec")
    try:
        dur = float(raw_dur) if raw_dur not in ("", None) else float("nan")
    except (TypeError, ValueError):
        dur = float("nan")
    exp_status = str(row.get("export_status") or "").strip().lower()

    if not clip_id:
        raise ValueError("Require clip_id")

    dur_out = int(dur) if dur == dur and dur.is_integer() else (dur if dur == dur else None)

    if perm != "authorized":
        return {
            "clip_id": clip_id,
            "checklist_status": "excluded_unverified_rights",
            "export_eligible": False,
            "reason": "unknown_usage_rights",
            "format": fmt or None,
            "duration_sec": dur_out,
        }
    if fmt not in {"mp4", "mov"}:
        return {
            "clip_id": clip_id,
            "checklist_status": "format_issue",
            "export_eligible": False,
            "reason": "unsupported_format",
            "format": fmt or None,
            "duration_sec": dur_out,
        }
    if not (dur == dur and 0 < dur <= 3600):
        return {
            "clip_id": clip_id,
            "checklist_status": "format_issue",
            "export_eligible": False,
            "reason": "invalid_duration",
            "format": fmt,
            "duration_sec": dur_out,
        }
    if exp_status not in {"ready", "completed"}:
        return {
            "clip_id": clip_id,
            "checklist_status": "export_blocked",
            "export_eligible": False,
            "reason": f"export_status_{exp_status or 'missing'}",
            "format": fmt,
            "duration_sec": dur_out,
        }
    return {
        "clip_id": clip_id,
        "checklist_status": "export_ready",
        "export_eligible": True,
        "reason": "authorized_and_valid",
        "format": fmt,
        "duration_sec": dur_out,
    }


def read_png_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a valid PNG: {path}")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def build_evaluator_js_content() -> str:
    gs_src = (ADDON_DIR / "Evaluator.gs").read_text(encoding="utf-8")
    return (
        "// Generated from products/douyin-video-downloader-ops-pack/sheets-addon/Evaluator.gs\n"
        + gs_src
    )


def write_deterministic_zip(dest: Path) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, src in ZIP_MEMBERS:
            info = zipfile.ZipInfo(arcname, date_time=(2026, 12, 25, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, src.read_bytes())
    return hashlib.sha256(dest.read_bytes()).hexdigest()


def verify_sample_dataset() -> dict[str, int]:
    expected = json.loads((V2_DIR / "douyin-video-downloader-ops-pack_expected_output.json").read_text(encoding="utf-8"))
    csv_path = V2_DIR / "douyin-video-downloader-ops-pack_sample_400.csv"
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 400:
        raise AssertionError(f"Expected 400 sample rows, got {len(rows)}")

    evaluated = [evaluate_row_py(r) for r in rows]
    if evaluated[:3] != expected:
        raise AssertionError(f"Canonical 3-row mismatch:\nGot: {evaluated[:3]}\nExpected: {expected}")

    counts = {
        "total": len(evaluated),
        "export_ready": sum(1 for r in evaluated if r["checklist_status"] == "export_ready"),
        "format_issue": sum(1 for r in evaluated if r["checklist_status"] == "format_issue"),
        "export_blocked": sum(1 for r in evaluated if r["checklist_status"] == "export_blocked"),
        "excluded_unverified_rights": sum(1 for r in evaluated if r["checklist_status"] == "excluded_unverified_rights"),
    }
    return counts


def run_build(dry_run: bool) -> dict[str, object]:
    counts = verify_sample_dataset()
    plan = {
        "dry_run": dry_run,
        "dataset_counts": counts,
        "zip_members": [name for name, _ in ZIP_MEMBERS],
        "fonts_to_copy": FONT_FILES,
    }

    if dry_run:
        return plan

    for fname in FONT_FILES:
        src = PACKS_FONT_DIR / fname
        if not src.exists():
            raise FileNotFoundError(f"Missing font asset: {src}")
        shutil.copy2(src, PUBLIC_DIR / fname)

    (PUBLIC_DIR / "evaluator.js").write_text(build_evaluator_js_content(), encoding="utf-8")

    sha_prod = write_deterministic_zip(ADDON_DIR / "douyin-sheets-addon.zip")
    sha_pub = write_deterministic_zip(PUBLIC_DIR / "douyin-sheets-addon.zip")
    if sha_prod != sha_pub:
        raise AssertionError("ZIP checksums diverged between products/ and sheets-addons/")

    plan["zip_sha256"] = sha_pub
    plan["zip_bytes"] = (PUBLIC_DIR / "douyin-sheets-addon.zip").stat().st_size
    return plan


def verify_all() -> dict[str, object]:
    counts = verify_sample_dataset()
    manifest = json.loads((ADDON_DIR / "appsscript.json").read_text(encoding="utf-8"))
    scopes = manifest.get("oauthScopes", [])
    expected_scopes = [
        "https://www.googleapis.com/auth/spreadsheets.currentonly",
        "https://www.googleapis.com/auth/script.container.ui",
    ]
    if scopes != expected_scopes:
        raise AssertionError(f"Unexpected OAuth scopes: {scopes}")

    pub_zip = PUBLIC_DIR / "douyin-sheets-addon.zip"
    if not pub_zip.exists():
        raise FileNotFoundError(f"Missing public ZIP: {pub_zip}")
    with zipfile.ZipFile(pub_zip, "r") as zf:
        names = set(zf.namelist())
    required_names = {name for name, _ in ZIP_MEMBERS}
    if names != required_names:
        raise AssertionError(f"ZIP members mismatch: {names} != {required_names}")

    assets_dir = PUBLIC_DIR / "assets"
    asset_dims = {}
    for fname, expected_dim in REQUIRED_ASSETS.items():
        p = assets_dir / fname
        if not p.exists():
            raise FileNotFoundError(f"Missing Marketplace graphic asset: {p}")
        dim = read_png_dimensions(p)
        if dim != expected_dim:
            raise AssertionError(f"Asset {fname} dimensions {dim} != expected {expected_dim}")
        asset_dims[fname] = f"{dim[0]}x{dim[1]}"

    return {
        "ok": True,
        "dataset_counts": counts,
        "oauth_scopes": scopes,
        "zip_bytes": pub_zip.stat().st_size,
        "assets": asset_dims,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build/verify Douyin Google Sheets Add-on package.")
    parser.add_argument("--dry-run", action="store_true", help="Validate rules and print build plan without writing.")
    parser.add_argument("--verify", action="store_true", help="Verify built ZIP, manifest scopes, and PNG assets.")
    args = parser.parse_args()

    if args.verify:
        result = verify_all()
    else:
        result = run_build(dry_run=args.dry_run)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
