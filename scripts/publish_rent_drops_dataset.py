#!/usr/bin/env python3
"""Publish the rent-drops dataset package to Hugging Face Datasets and Kaggle.

Dry run by default: validates the package and reports which tokens are present without uploading.
With --apply, creates (or versions) both public listings and reads the public URLs back.

Tokens, never printed:
  Hugging Face  $HF_TOKEN or ~/.secrets/huggingface-token.txt
  Kaggle        $KAGGLE_USERNAME + $KAGGLE_KEY or ~/.secrets/kaggle.json

Usage: python3 scripts/publish_rent_drops_dataset.py [--apply] [--platform hf|kaggle|both]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "datasets" / "rent-drops"
SECRETS = Path.home() / ".secrets"
HF_REPO = "us-metro-apartment-concessions"
KAGGLE_SLUG = "us-metro-apartment-concessions"
HF_URL = "https://huggingface.co/datasets/"
KAGGLE_URL = "https://www.kaggle.com/datasets/"


def token(name: str, env: str) -> str:
    value = os.environ.get(env, "").strip()
    if value:
        return value
    path = SECRETS / name
    if path.exists():
        return path.read_text().strip()
    return ""


def kaggle_creds() -> tuple[str, str]:
    user = os.environ.get("KAGGLE_USERNAME", "").strip()
    key = os.environ.get("KAGGLE_KEY", "").strip()
    if user and key:
        return user, key
    path = SECRETS / "kaggle.json"
    if path.exists():
        data = json.loads(path.read_text())
        return str(data.get("username", "")).strip(), str(data.get("key", "")).strip()
    return "", ""


def check_package() -> dict:
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_rent_drops_dataset as B

    csv_path = DATASET / B.CSV_NAME
    readme = DATASET / "README.md"
    meta_path = DATASET / "dataset-metadata.json"
    for path in (csv_path, readme, meta_path):
        if not path.exists():
            raise SystemExit(f"missing {path.relative_to(ROOT)}; run scripts/build_rent_drops_dataset.py")
    import csv as csvmod

    with csv_path.open(newline="") as fh:
        rows = list(csvmod.DictReader(fh))
    if list(rows[0]) != B.COLUMNS:
        raise SystemExit("CSV header does not match the dataset columns")
    B.validate_rows(rows)
    text = readme.read_text()
    if not text.startswith("---\n") or "license: cc-by-4.0" not in text.split("---\n", 2)[1]:
        raise SystemExit("README.md is not a Hugging Face card with a CC-BY-4.0 license")
    meta = json.loads(meta_path.read_text())
    if len(meta["title"]) > 50 or len(meta["subtitle"]) > 80:
        raise SystemExit("Kaggle title or subtitle is outside its allowed length")
    if [x["name"] for x in meta["licenses"]] != ["CC0-1.0"]:
        raise SystemExit("Kaggle metadata must declare CC0-1.0")
    return {"rows": len(rows), "months": sorted({r["month"] for r in rows}), "files": sorted(
        str(p.relative_to(DATASET)) for p in DATASET.rglob("*") if p.is_file())}


def copy_for_upload(owner: str) -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="rent-drops-upload-"))
    for path in DATASET.iterdir():
        if path.is_file():
            shutil.copy2(path, tmp / path.name)
    readme = tmp / "README.md"
    readme.write_text(readme.read_text().replace("<owner>", owner))
    return tmp


def publish_hf(token_value: str) -> dict:
    try:
        from huggingface_hub import HfApi
    except ImportError as exc:
        raise SystemExit("huggingface_hub is not installed: pip install huggingface_hub") from exc
    api = HfApi(token=token_value)
    who = api.whoami(token=token_value)
    owner = who["name"]
    repo_id = f"{owner}/{HF_REPO}"
    tmp = copy_for_upload(owner)
    try:
        api.create_repo(repo_id, repo_type="dataset", private=False, exist_ok=True)
        commit = api.upload_folder(
            folder_path=str(tmp), repo_id=repo_id, repo_type="dataset",
            commit_message="Monthly US metro apartment concessions summary",
        )
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    url = f"{HF_URL}{repo_id}"
    return {"owner": owner, "repo": repo_id, "url": url, "commit": commit.oid}


def publish_kaggle(user: str, key: str) -> dict:
    config = Path(tempfile.mkdtemp(prefix="kaggle-config-"))
    (config / "kaggle.json").write_text(json.dumps({"username": user, "key": key}))
    (config / "kaggle.json").chmod(0o600)
    os.environ["KAGGLE_CONFIG_DIR"] = str(config)
    try:
        from requests.exceptions import HTTPError
        from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError as exc:
        shutil.rmtree(config, ignore_errors=True)
        raise SystemExit("kaggle is not installed: pip install kaggle six") from exc

    api = KaggleApi()
    api.authenticate()
    ref = f"{user}/{KAGGLE_SLUG}"
    tmp = copy_for_upload(user)
    try:
        meta_path = tmp / "dataset-metadata.json"
        meta = json.loads(meta_path.read_text())
        meta["id"] = ref
        meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
        try:
            api.dataset_status(ref)
            exists = True
        except HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 404:
                exists = False
            else:
                raise
        if exists:
            result = api.dataset_create_version(tmp, "Monthly refresh", dir_mode="skip",
                                                ignore_patterns=["dataset-metadata.json"])
        else:
            result = api.dataset_create_new(tmp, public=True, dir_mode="skip",
                                            ignore_patterns=["dataset-metadata.json"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(config, ignore_errors=True)
    status = getattr(result, "status", "")
    if str(status).lower() != "ok":
        raise SystemExit(f"kaggle upload failed: {getattr(result, 'error', status)}")
    return {"owner": user, "dataset": ref, "url": f"{KAGGLE_URL}{ref}"}


def http_status(url: str) -> int:
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--apply", action="store_true", help="upload; without it nothing leaves this machine")
    ap.add_argument("--platform", choices=("hf", "kaggle", "both"), default="both")
    args = ap.parse_args(argv)
    info = check_package()
    hf_token = token("huggingface-token.txt", "HF_TOKEN")
    k_user, k_key = kaggle_creds()
    print(f"package ok: {info['rows']} rows, months {', '.join(info['months'])}, files {', '.join(info['files'])}")
    print(f"hugging face token: {'present' if hf_token else 'missing'}")
    print(f"kaggle credential: {'present' if k_user and k_key else 'missing'}")
    if args.platform in ("hf", "both") and not hf_token:
        print("skip hf: no token")
    if args.platform in ("kaggle", "both") and not (k_user and k_key):
        print("skip kaggle: no credential")
    if not args.apply:
        print("dry run: no upload")
        return 0
    out: dict[str, dict] = {}
    if args.platform in ("hf", "both") and hf_token:
        out["hf"] = publish_hf(hf_token)
        out["hf"]["http"] = http_status(out["hf"]["url"])
    if args.platform in ("kaggle", "both") and k_user and k_key:
        out["kaggle"] = publish_kaggle(k_user, k_key)
        out["kaggle"]["http"] = http_status(out["kaggle"]["url"])
    print(json.dumps(out, indent=2))
    if not out:
        raise SystemExit("nothing published: no credential for the selected platform")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
