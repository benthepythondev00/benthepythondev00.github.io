"""Publish a complete replacement snapshot. Readers keep the previous inode until commit."""

import csv
import fcntl
import io
import os
import re
import sqlite3
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin
from zipfile import ZipFile

from feed import FIELDS, LEIE, fetch, index_flags, joined

DIRECTORY = "https://download.cms.gov/nppes/NPI_Files.html"
PROVIDERS = (
    "https://data.cms.gov/sites/default/files/2026-05/"
    "7323ba02-52e7-4a86-b2ce-ad210c25d9aa/MUP_PHY_R26_P05_V10_D24_Prov.csv"
)
COLUMNS = ("Rndrng_NPI", "Rndrng_Prvdr_Type", "Tot_Srvcs", "Tot_Benes", "Tot_Mdcr_Pymt_Amt")


def releases(html):
    files = re.findall(r"href=['\"]\./(NPPES_Data_Dissemination_\w+_V2\.zip)['\"]", html)
    monthly = [f for f in files if "Weekly" not in f]
    if len(monthly) != 1:
        raise ValueError("Ambiguous monthly NPPES release")
    weekly = sorted(
        (f for f in files if "Weekly" in f),
        key=lambda f: datetime.strptime(f.split("_")[4], "%m%d%y"),
    )
    return [urljoin(DIRECTORY, f) for f in monthly + weekly]


def read_zip(path):
    with ZipFile(path) as archive:
        (member,) = [
            name
            for name in archive.namelist()
            if name.startswith("npidata_pfile_") and name.endswith(".csv") and "header" not in name
        ]
        with archive.open(member) as data:
            reader = csv.reader(io.TextIOWrapper(data, "utf-8-sig", newline=""))
            columns = next(reader)
            if columns[0] != "NPI":
                raise ValueError("Unknown NPPES layout")
            positions = [
                columns.index(key)
                for key in (
                    "NPI",
                    "Provider First Name",
                    "Provider Last Name (Legal Name)",
                    "Provider Organization Name (Legal Business Name)",
                    "Provider Business Practice Location Address City Name",
                    "Provider Business Practice Location Address State Name",
                    "Healthcare Provider Taxonomy Code_1",
                    "Last Update Date",
                    "NPI Deactivation Date",
                    "NPI Reactivation Date",
                )
            ]
            for values in reader:
                yield tuple(values[i] for i in positions)


def schema(db):
    db.execute(f"CREATE TABLE records({','.join(FIELDS)},PRIMARY KEY(npi)) WITHOUT ROWID")


def apply(db, providers, checked):
    for row in providers:
        npi, first, last, org, city, state, taxonomy, updated, inactive, active = row
        if inactive and (not active or parse_date(active) <= parse_date(inactive)):
            db.execute("DELETE FROM records WHERE npi=?", (npi,))
            continue
        cms = db.execute("SELECT * FROM utilization WHERE Rndrng_NPI=?", (npi,)).fetchone()
        if not cms or not (last or org) or not state:
            continue
        provider = (npi, first, last, org, city, state, taxonomy, parse_date(updated))
        data = joined(db, provider, dict(zip(COLUMNS, cms, strict=True)), checked)
        db.execute(
            f"INSERT OR REPLACE INTO records VALUES({','.join('?' for _ in FIELDS)})",
            tuple(data.values()),
        )


def parse_date(value):
    return datetime.strptime(value, "%m/%Y" if len(value) == 7 else "%m/%d/%Y").date().isoformat()


def csv_stream(url, encoding):
    with fetch(url, stream=True) as response:
        response.raw.decode_content = True
        yield from csv.DictReader(io.TextIOWrapper(response.raw, encoding, newline=""))


def publish(directory):
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (
        (directory / "refresh.lock").open("w") as lock,
        tempfile.TemporaryDirectory(dir=directory) as work,
    ):
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        checked = datetime.now(timezone.utc).date().isoformat()
        temp = Path(work) / "feed.db"
        db = sqlite3.connect(temp)
        try:
            db.execute("PRAGMA journal_mode=OFF")
            db.execute("PRAGMA cache_size=-32768")
            schema(db)
            index_flags(db, csv_stream(LEIE, "latin1"), checked)
            if db.execute("SELECT count(*) FROM flags").fetchone()[0] < 50000:
                raise ValueError("Incomplete LEIE download")
            db.execute(
                f"CREATE TABLE utilization({','.join(COLUMNS)},PRIMARY KEY(Rndrng_NPI)) WITHOUT ROWID"
            )
            db.executemany(
                "INSERT INTO utilization VALUES(?,?,?,?,?)",
                (tuple(row[k] for k in COLUMNS) for row in csv_stream(PROVIDERS, "utf-8-sig")),
            )
            for url in releases(fetch(DIRECTORY).text):
                path = Path(work) / "source.zip"
                with fetch(url, stream=True) as response, path.open("wb") as target:
                    for part in response.iter_content(1024 * 1024):
                        target.write(part)
                apply(db, read_zip(path), checked)
                path.unlink()
            count = db.execute("SELECT count(*) FROM records").fetchone()[0]
            if count < 1000000:
                raise ValueError("Incomplete provider join")
            db.execute("DROP TABLE utilization")
            db.execute("CREATE INDEX geography ON records(state,specialty)")
            db.commit()
        finally:
            db.close()
        os.replace(temp, directory / "feed.db")
        print(f"Published {count} provider records checked {checked}")


if __name__ == "__main__":
    publish(Path(os.environ["MEDFEED_DATA"]))
