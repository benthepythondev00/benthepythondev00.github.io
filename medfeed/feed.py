"""Public federal data adapters. Keep only the fields needed for the provider join."""

import csv
import io
import json
import re
import sqlite3
from datetime import date
from decimal import Decimal
from pathlib import Path

import requests

ROOT = Path(__file__).parent
CMS = "https://data.cms.gov/data-api/v1/dataset/8889d81e-2ee7-448f-8713-f071038289b5/data"
YEAR = 2024
REGISTRY = "https://npiregistry.cms.hhs.gov/api/"
LEIE = "https://oig.hhs.gov/exclusions/downloadables/UPDATED.csv"
SAMPLE = ROOT / "austin.json"
NOTICE = "Review possible matches with OIG. No match does not establish eligibility."
FIELDS = (
    "npi",
    "name",
    "city",
    "state",
    "specialty",
    "nppes_updated",
    "medicare_year",
    "services",
    "beneficiaries",
    "payment_usd",
    "leie_checked",
    "oig_flag",
)


def fetch(url, **kwargs):
    response = requests.get(url, timeout=(5, 30), **kwargs)
    response.raise_for_status()
    return response


def normal(value):
    return re.sub(r"[^A-Z0-9]", "", value.upper())


def identity(first, last, org, state):
    if not state or not (org or (first and last)):
        return ""
    return "|".join(map(normal, (first, last, org, state)))


def index_flags(db, rows, checked):
    db.execute("CREATE TABLE flags(npi, identity)")

    def keys():
        for r in rows:
            npi = r["NPI"].strip()
            if re.fullmatch(r"[1-9][0-9]{9}", npi):
                yield npi, None
            else:
                key = identity(r["FIRSTNAME"], r["LASTNAME"], r["BUSNAME"], r["STATE"])
                if key:
                    yield None, key

    db.executemany("INSERT INTO flags VALUES (?,?)", keys())
    db.executescript(
        "CREATE INDEX by_npi ON flags(npi); CREATE INDEX by_name ON flags(identity);"
        "CREATE TABLE releases(checked TEXT);"
    )
    db.execute("INSERT INTO releases VALUES (?)", (checked,))


def flag(db, npi, key):
    if db.execute("SELECT 1 FROM flags WHERE npi=?", (npi,)).fetchone():
        return "NPI match, verify with OIG"
    if key and db.execute("SELECT 1 FROM flags WHERE identity=?", (key,)).fetchone():
        return "Possible name and state match, verify with OIG"
    return "No match in checked fields"


def registry_record(data, npi):
    if "Errors" in data or "results" not in data and data.get("result_count") != 0:
        raise ValueError("Invalid registry response")
    if not data.get("result_count"):
        return None
    r = data["results"][0]
    b = r["basic"]
    if str(r["number"]) != npi:
        raise ValueError("Mismatched NPI")
    if b["status"] != "A":
        return None
    office = next(a for a in r["addresses"] if a["address_purpose"] == "LOCATION")
    primary = next((t["desc"] for t in r["taxonomies"] if t["primary"]), "")
    return (
        npi,
        b.get("first_name", ""),
        b.get("last_name", ""),
        b.get("organization_name", ""),
        office["city"],
        office["state"],
        primary,
        b["last_updated"],
    )


def joined(db, provider, cms, checked):
    npi, first, last, org, city, state, specialty, updated = provider
    if cms and cms["Rndrng_NPI"] != npi:
        raise ValueError("Mismatched utilization record")
    return dict(
        zip(
            FIELDS,
            (
                npi,
                (org or f"{first} {last}").strip().title(),
                city.title(),
                state,
                (cms or {}).get("Rndrng_Prvdr_Type") or specialty,
                updated,
                YEAR,
                int(cms["Tot_Srvcs"]) if cms else None,
                int(cms["Tot_Benes"]) if cms else None,
                str(Decimal(cms["Tot_Mdcr_Pymt_Amt"]).quantize(Decimal("0.01"))) if cms else None,
                checked,
                flag(db, npi, identity(first, last, org, state)),
            ),
            strict=True,
        )
    )


def lookup(db, npi):
    if not re.fullmatch("[0-9]{10}", npi):
        raise ValueError("Expected ten digits")
    data = fetch(REGISTRY, params={"version": "2.1", "number": npi}).json()
    provider = registry_record(data, npi)
    if not provider:
        return None
    cms = fetch(CMS, params={"filter[Rndrng_NPI]": npi, "size": 1}).json()
    if not isinstance(cms, list):
        raise ValueError("Invalid utilization response")
    checked = db.execute("SELECT checked FROM releases").fetchone()[0]
    return joined(db, provider, cms[0] if cms else None, checked)


def csv_text(rows, sample=False):
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    extra = ["source"] if sample else []
    writer.writerow([*FIELDS, *extra])
    for row in rows:
        values = [row[k] for k in FIELDS]
        if sample:
            values.append("Powered by Listingrail — listingrail.com")
        writer.writerow(
            [
                "'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v
                for v in values
            ]
        )
    return output.getvalue()


def sample_rows():
    return json.loads(SAMPLE.read_text())


def build_sample():
    with sqlite3.connect(":memory:") as db:
        today = date.today().isoformat()
        with fetch(LEIE, stream=True) as response:
            index_flags(
                db, csv.DictReader(line.decode("latin1") for line in response.iter_lines()), today
            )
        rows = fetch(
            CMS,
            params={
                "filter[Rndrng_Prvdr_State_Abrvtn]": "TX",
                "filter[Rndrng_Prvdr_City]": "Austin",
                "size": 25,
            },
        ).json()
        result = []
        for row in rows:
            npi = row["Rndrng_NPI"]
            record = registry_record(
                fetch(REGISTRY, params={"version": "2.1", "number": npi}).json(), npi
            )
            if record:
                result.append(joined(db, record, row, today))
        if len(result) != 25:
            raise ValueError("Incomplete Austin sample")
        SAMPLE.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    build_sample()
