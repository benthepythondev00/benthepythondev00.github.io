"""Reproduce the public import profiles from locally authorized ZIPs, without exporting their rows."""

import argparse
import csv
import json
import zipfile
from pathlib import Path


def inspect_archive(archive: Path, offer: dict) -> dict:
    slug = offer["slug"]
    sample = f"{slug}_sample_{offer['rows']}.csv"
    workflow = f"{slug}_workflow.json"
    components = [sample, workflow, f"{slug}_calculator.csv", "NOTION_TEMPLATE.md", "PLAYBOOK.md"]
    with zipfile.ZipFile(archive) as bundle:
        if sorted(bundle.namelist()) != sorted(components) or bundle.testzip():
            raise ValueError(f"{slug}: unexpected or damaged archive")
        header, *rows = csv.reader(bundle.read(sample).decode("utf-8-sig").splitlines())
        if (header != ["id", "entity_name", "metric_value", "currency", "captured_at"]
                or len(rows) != offer["rows"] or any(len(row) != 5 or not all(row) for row in rows)
                or rows[:3] != list(csv.reader(offer["excerpt"]))):
            raise ValueError(f"{slug}: check sample schema, length and excerpt")
        if len({(row[0], row[4]) for row in rows}) != len(rows):
            raise ValueError(f"{slug}: duplicate observation key")
        template = json.loads(bundle.read(workflow))
        names = [node["name"] for node in template["nodes"]]
        expected = (["Run example", "Sample observations", "Flag material changes"] if offer["manual"]
                    else ["Schedule Trigger", "Fetch Data", "Upsert Sheet"])
        if names != expected or template["active"] is not False:
            raise ValueError(f"{slug}: check workflow description")
        return {
            "zip_bytes": archive.stat().st_size,
            "file_bytes": {name: bundle.getinfo(name).file_size for name in components},
            "fields": {
                name: {"distinct": len(set(values)), "min_chars": min(map(len, values)),
                       "max_chars": max(map(len, values))}
                for name, values in zip(header, zip(*rows))
            },
        }


def listing_sample(code: str, offer: dict, record: dict) -> dict:
    """Retain only a dated subset of the public Gumroad Product JSON-LD."""
    url = f"https://benthepythondev.gumroad.com/l/{code}"
    if (record["url"] != url or record["offer"] != url or record["status"] != 200
            or record["name"] != offer["name"] or record["price"] != offer["price"]
            or record["currency"] != "USD" or record["availability"] != "https://schema.org/InStock"):
        raise ValueError(f"{code}: listing changed, review before rebuilding")
    return {
        "checked_on": record["time"][:10],
        "listing": {"name": record["name"], "offers": {
            "url": record["offer"], "price": record["price"],
            "priceCurrency": record["currency"], "availability": record["availability"],
        }},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path, help="Private JSON mapping Gumroad codes to local ZIP paths")
    parser.add_argument("listings", type=Path, help="Dated public GET evidence with flattened Product and Offer fields")
    args = parser.parse_args()
    records = {r["url"].rsplit("/", 1)[-1]: r for r in json.loads(args.listings.read_text()) if "offer" in r}
    paths = json.loads(args.archives.read_text())
    offers = json.loads(Path(__file__).with_name("pack_excerpts.json").read_text())
    profiles = {
        code: {**inspect_archive(Path(paths[code]), offer), **listing_sample(code, offer, records[code])}
        for code, offer in offers.items()
    }
    print(json.dumps(profiles, indent=2))
