#!/usr/bin/env python3
"""Rebuild the deterministic V2 domain refresh archive for Instant-Preview AI Pet Portrait Studio Ops Pack.

The archive bytes match income-engine's bundle_workflows.build_versioned_refresh output for the
pet_portrait_print_readiness v2.0 specification and the $79 / 450-row product:
  sha256 51964923b4ae11b9290839de4628a3211db3c67ed8b966633f40b5f9e03a304c (5,255 bytes)

  python3 scripts/build_instant_preview_ai_pet_portrait_studio_ops_pack.py           # write the ZIP
  python3 scripts/build_instant_preview_ai_pet_portrait_studio_ops_pack.py --check   # fail when it is missing or stale
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "products" / "instant-preview-ai-pet-portrait-studio-ops-pack"
CONFIG = ROOT / "config" / "instant-preview-ai-pet-portrait-studio-ops-pack.json"


def config() -> dict:
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def build_bytes(cfg: dict | None = None) -> bytes:
    cfg = cfg or config()
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for name in cfg["refreshArchive"]["files"]:
            source = PACK / name
            if not source.is_file():
                raise FileNotFoundError(f"missing pack source file: {source.relative_to(ROOT)}")
            archive.writestr(zipfile.ZipInfo(name), source.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    return out.getvalue()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="verify the committed ZIP without writing")
    args = parser.parse_args(argv)
    cfg = config()
    built = build_bytes(cfg)
    expected = cfg["refreshArchive"]
    digest = hashlib.sha256(built).hexdigest()
    if digest != expected["sha256"] or len(built) != expected["bytes"]:
        raise SystemExit(
            f"V2 archive does not match the reviewed refresh: got {len(built)} bytes {digest}, "
            f"expected {expected['bytes']} bytes {expected['sha256']}"
        )
    target = PACK / "files" / expected["name"]
    if args.check:
        if not target.is_file() or target.read_bytes() != built:
            raise SystemExit(f"{target.relative_to(ROOT)} is missing or stale; run the builder without --check")
        original = PACK / "files" / cfg["originalArchive"]["name"]
        if not original.is_file() or hashlib.sha256(original.read_bytes()).hexdigest() != cfg["originalArchive"]["sha256"]:
            raise SystemExit(f"{original.relative_to(ROOT)} does not match the reviewed original archive")
        print(f"PASS {len(built)} bytes {digest}")
        return 0
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(built)
    print(f"wrote {target.relative_to(ROOT)} ({len(built)} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
