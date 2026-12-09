#!/usr/bin/env python3
"""Render the three 1280x720 Gumroad covers for the $0+ lead magnets, in the shipped Cellwork cover's system.

Same ground (#102D24), same type pair (Fraunces display, Plus Jakarta Sans text), same amber (#D49A2A), so the
three free listings read as one store next to the paid suites. What differs is the subject: the right-hand
panel shows the real deliverable (a filled example of the debt sheet's columns, or the actual PDF pages
rendered by ghostscript), never a drawn-up dashboard.

  python3 scripts/build_lead_magnets.py                       # build the PDFs the page shots come from
  python3 scripts/build_lead_magnet_covers.py --render        # render all three PNGs + manifests
  python3 scripts/build_lead_magnet_covers.py --verify        # check the committed PNGs and manifests
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_cellwork_debt_snowball_cover import (  # noqa: E402  (shared fingerprint + registry math)
    DHASH_MIN_DISTANCE,
    check_uniqueness,
    compute_fingerprint,
)

ROOT = Path(__file__).resolve().parent.parent
COVERS = ROOT / "covers"
MANIFESTS = ROOT / "data" / "gumroad-covers"
MAGNETS = ROOT / "lead-magnets"

ESTATE_PDF = MAGNETS / "free-72-hour-estate-checklist.pdf"
MANDALA_PDF = MAGNETS / "free-large-print-mandala-sampler.pdf"

WIDTH, HEIGHT = 1280, 720

MAGNETS_META = [
    {
        "slug": "free-debt-snowball-sheet",
        "preview": "sheet",
        "listing": "https://benthepythondev.gumroad.com/l/free-debt-snowball-sheet",
        "title": ["Debt Snowball", "Sheet"],
        "sub": "Ten creditor rows with live Excel formulas: the payoff order, the months at minimums, and the interest each minimum payment buys.",
        "brand": "Cellwork",
        "price": "$0",
        "price_note": "Pay what you want, once. No account, no subscription.",
        "specs": ["Free .xlsx + Google Sheets", "10 creditor rows", "NPER, RANK, SUMPRODUCT", "Right: an example with ten debts"],
    },
    {
        "slug": "free-estate-checklist",
        "preview": "estate",
        "listing": "https://benthepythondev.gumroad.com/l/free-estate-checklist",
        "title": ["72-Hour Estate", "Checklist"],
        "sub": "What to find, the twelve calls to make, and the one table that saves a week of guessing when someone dies.",
        "brand": "LegacyVault",
        "price": "$0",
        "price_note": "Pay what you want, once. No account, no subscription.",
        "specs": ["Free checklist: 3 A4 pages, 13 pt", "6 documents, 12 calls, 8 fill-in rows", "PDF, prints at home"],
    },
    {
        "slug": "free-mandala-sampler",
        "preview": "mandala",
        "listing": "https://benthepythondev.gumroad.com/l/free-mandala-sampler",
        "title": ["Large-Print", "Mandalas"],
        "sub": "Three A4 mandalas at 2.6 to 3.4 pt line weight, drawn for colouring with low vision or a shaky hand.",
        "brand": "Bold & Easy",
        "price": "$0",
        "price_note": "Pay what you want, once. No account, no subscription.",
        "specs": ["Free coloring pages: 3 A4 pages", "Thick 2.6-3.4 pt lines", "PDF, prints at home"],
    },
]

def nper_months(balance: int, apr_percent: float, minimum: int) -> int:
    """The number in the Months column: exactly what the workbook's ROUNDUP(NPER(apr/100/12,-min,bal),0) returns.
    Written here so the cover cannot promise a number the file disputes; the test recomputes it independently."""
    rate = apr_percent / 100 / 12
    if rate == 0:
        months = balance / minimum
    else:
        months = -math.log(1 - rate * balance / minimum) / math.log(1 + rate)
    return math.ceil(round(months, 6))


# Ten rows in the order the workbook's RANK puts them (smallest balance first). The Months column is computed,
# never typed, and the totals row is the same arithmetic the workbook does.
SHEET_RAW = [
    ("Overdraft", 640, 19.9, 25),
    ("Van repair card", 830, 24.9, 40),
    ("Family loan", 900, 0.0, 50),
    ("Furniture finance", 1180, 29.9, 60),
    ("Store card", 1420, 26.4, 45),
    ("Medical payment plan", 2050, 0.0, 85),
    ("Card balance transfer", 3180, 22.9, 95),
    ("Credit union loan", 4400, 8.9, 120),
    ("Car loan", 7600, 6.2, 268),
    ("Student loan", 12900, 5.4, 210),
]


def sheet_rows() -> list[tuple[str, str, str, str, str]]:
    """The ten display rows: formatted balance, APR and minimum, plus the computed months."""
    return [
        (name, f"{balance:,}", f"{apr:.1f}%", f"{minimum:,}", str(nper_months(balance, apr, minimum)))
        for name, balance, apr, minimum in SHEET_RAW
    ]


SHEET_ROWS = sheet_rows()
SHEET_TOTALS = {
    "balance": sum(row[1] for row in SHEET_RAW),
    "minimum": sum(row[3] for row in SHEET_RAW),
    "months": max(int(row[4]) for row in SHEET_ROWS),
    "apr": round(sum(row[1] * row[2] for row in SHEET_RAW) / sum(row[1] for row in SHEET_RAW), 1),
}

HEAD = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>%(title)s</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: %(w)dpx; height: %(h)dpx; }
  body {
    background: #102D24;
    color: #F7F8F4;
    font-family: 'Plus Jakarta Sans', 'Liberation Sans', sans-serif;
    -webkit-font-smoothing: antialiased;
    display: grid;
    grid-template-columns: 596px 1fr;
  }
  .left { padding: 46px 44px 46px 56px; display: flex; flex-direction: column; justify-content: space-between; }
  .mark { display: flex; align-items: center; gap: 12px; }
  .mark svg { display: block; }
  .mark span { font-size: 23px; font-weight: 600; letter-spacing: -0.01em; }
  .mark.alone .wordmark { font-size: 25px; letter-spacing: -0.015em; }

  h1 {
    margin-top: 10px;
    font-family: 'Fraunces', 'Liberation Serif', Georgia, serif;
    font-size: 76px; font-weight: 600; line-height: 0.96; letter-spacing: -0.022em;
  }
  .sub { margin-top: 26px; font-size: 18.5px; line-height: 1.52; color: #D8E2D9; max-width: 486px; }
  .foot { display: flex; gap: 28px; align-items: flex-end; }
  .price { font-family: 'Fraunces', Georgia, serif; font-size: 68px; font-weight: 700; color: #D49A2A; line-height: 0.9; }
  .price-note { margin-top: 8px; font-size: 13px; line-height: 1.45; color: #B9C9BC; max-width: 190px; }
  .specs { display: flex; flex-direction: column; gap: 7px; padding-bottom: 4px; min-width: 0; }
  .specs span { font-size: 14px; line-height: 1.35; color: #E4EBE5; }
  .panel { position: relative; background: #173F32; overflow: hidden; }

</style></head><body>
"""

MARK = """<svg width="30" height="30" viewBox="0 0 30 30" fill="none" aria-hidden="true">
<rect x="1" y="1" width="12" height="12" rx="1.5" fill="#F7F8F4"/>
<rect x="17" y="1" width="12" height="12" rx="1.5" fill="#D49A2A"/>
<rect x="1" y="17" width="12" height="12" rx="1.5" fill="#D49A2A"/>
<rect x="17" y="17" width="12" height="12" rx="1.5" fill="#F7F8F4"/>
</svg>"""

SHEET_PREVIEW = """
<div class="sheet">
  <div class="bar"><span>free-10-creditor-debt-snowball.xlsx</span><span>Snowball Plan</span></div>
  <div class="fx"><span class="ref">F4</span><span class="formula">=IFERROR(ROUNDUP(NPER(C4/100/12,-D4,B4),0),&quot;&quot;)</span></div>
  <table>
    <thead><tr><th class="a">Creditor</th><th>Balance</th><th>APR</th><th>Minimum</th><th>Order</th><th>Months</th></tr></thead>
    <tbody>
      %(rows)s
    </tbody>
  </table>
  <div class="totals"><span>Total</span><span>$%(total_balance)s</span><span>%(total_apr)s%%</span><span>$%(total_min)s</span><span></span><span>%(total_months)s</span></div>
</div>
"""

SHEET_CSS = """
<style>
  .sheet { position: absolute; left: 44px; top: 92px; width: 596px; background: #FBFCF9; border-radius: 4px; overflow: hidden; color: #1F2A22; }
  .bar { display: flex; justify-content: space-between; padding: 11px 16px; background: #102D24; color: #E8EEE8; font-size: 11.5px; letter-spacing: 0.01em; }
  .fx { display: flex; align-items: center; gap: 10px; padding: 8px 16px; background: #EEF1EA; border-bottom: 1px solid #DDE3D8; }
  .ref { font-size: 11px; font-weight: 700; padding: 3px 7px; background: #FBFCF9; border: 1px solid #CFD8CA; border-radius: 2px; }
  .formula { font-size: 11.5px; color: #4C5A50; }
  table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
  th { text-align: right; padding: 9px 10px; font-weight: 600; font-size: 11px; color: #5A6A5E; background: #F2F5EE; border-bottom: 1px solid #DDE3D8; }
  th.a, td.a { text-align: left; }
  td { text-align: right; padding: 7.5px 10px; border-bottom: 1px solid #EAEEE5; }
  td.a { font-weight: 500; }
  .totals { display: grid; grid-template-columns: 1.7fr 1fr 0.8fr 0.9fr 0.7fr 0.8fr; font-size: 13px; font-weight: 700; padding: 12px 10px; background: #F2F5EE; }
  .totals span { text-align: right; }
  .totals span:first-child { text-align: left; }
</style>
"""

PAGE_STACK_CSS = """
<style>
  .stack { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; gap: 18px; }
  .col { display: flex; flex-direction: column; gap: 18px; }
  .page { background: #FFF; }
  .page img { display: block; width: 100%; height: auto; }
</style>
"""


def render_pages(pdf: Path, out_dir: Path) -> list[Path]:
    """Ghostscript turns the real PDF into the page shots the cover shows, so the cover cannot drift from the file."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("page-*.png"):
        old.unlink()
    prefix = out_dir / "page-%d.png"
    subprocess.run(
        ["gs", "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=png16m", "-r150", f"-sOutputFile={prefix}", str(pdf)],
        check=True,
    )
    return sorted(out_dir.glob("page-*.png"))


def brand_block(brand: str) -> str:
    """The listing is sold under the brand of the product it leads to. The four-square mark is Cellwork's, so a
    LegacyVault or Bold & Easy cover carries that product's wordmark and no borrowed mark."""
    if brand == "Cellwork":
        return f'<div class="mark">{MARK}<span>Cellwork</span></div>'
    return f'<div class="mark alone"><span class="wordmark">{brand}</span></div>'


def render_cover_html(spec: dict, page_shots: list[Path]) -> str:
    left = (
        '<div class="left">'
        f'<div>{brand_block(spec["brand"])}</div>'
        f'<div><h1>{spec["title"][0]}<br>{spec["title"][1]}</h1><p class="sub">{spec["sub"]}</p></div>'
        '<div class="foot">'
        f'<div class="money"><div class="price">{spec["price"]}</div><div class="price-note">{spec["price_note"]}</div></div>'
        '<div class="specs">' + "".join(f"<span>{s}</span>" for s in spec["specs"]) + "</div>"
        "</div></div>"
    )
    extra_css = ""
    if spec["preview"] == "sheet":
        rows = "".join(
            f'<tr><td class="a">{name}</td><td>${bal}</td><td>{apr}</td><td>${pay}</td><td>{order}</td><td>{months}</td></tr>'
            for order, (name, bal, apr, pay, months) in enumerate(SHEET_ROWS, start=1)
        )
        panel = SHEET_PREVIEW % {
            "rows": rows,
            "total_balance": f'{SHEET_TOTALS["balance"]:,}',
            "total_apr": f'{SHEET_TOTALS["apr"]:.1f}',
            "total_min": f'{SHEET_TOTALS["minimum"]:,}',
            "total_months": SHEET_TOTALS["months"],
        }
        extra_css = SHEET_CSS
    else:
        hero = f'<div class="page" style="width:312px"><img src="{page_shots[0].as_uri()}" alt=""></div>'
        rest = "".join(
            f'<div class="page" style="width:206px"><img src="{shot.as_uri()}" alt=""></div>' for shot in page_shots[1:]
        )
        panel = f'<div class="stack">{hero}<div class="col">{rest}</div></div>'
        extra_css = PAGE_STACK_CSS

    html = HEAD % {"title": spec["title"][0] + " " + spec["title"][1], "w": WIDTH, "h": HEIGHT}
    html += extra_css
    html += '</head><body>'
    html += left
    html += f'<div class="panel">{panel}</div>'
    html += "</body></html>"
    return html


def render_cover(spec: dict, scratch: Path) -> dict:
    shots = render_pages(ESTATE_PDF if spec["preview"] == "estate" else MANDALA_PDF, scratch / spec["slug"]) \
        if spec["preview"] != "sheet" else []
    html = render_cover_html(spec, shots)
    html_file = scratch / f'{spec["slug"]}.html'
    hi_png = scratch / f'{spec["slug"]}-2x.png'
    html_file.write_text(html, encoding="utf-8")

    pw_modules = Path.home() / ".pw" / "node_modules"
    env = dict(os.environ)
    env["TMPDIR"] = str(scratch)  # Playwright keeps its artifacts under TMPDIR, which is not writable on this host
    if pw_modules.is_dir():
        env["NODE_PATH"] = str(pw_modules)
    node_script = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const browser = await chromium.launch({{ headless: true }});
  try {{
    const ctx = await browser.newContext({{ viewport: {{ width: {WIDTH}, height: {HEIGHT} }}, deviceScaleFactor: 2 }});
    const page = await ctx.newPage();
    await page.goto('{html_file.as_uri()}', {{ waitUntil: 'networkidle', timeout: 45000 }});
    await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
    await page.waitForTimeout(400);
    await page.screenshot({{ path: '{hi_png.as_posix()}', fullPage: false }});
    await ctx.close();
  }} finally {{
    await browser.close();
  }}
}})();
"""
    subprocess.run(["node", "-e", node_script], check=True, env=env)

    out_path = COVERS / f'{spec["slug"]}.png'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(hi_png) as im:
        im.convert("RGB").resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS).save(out_path, format="PNG", optimize=True)

    fp = compute_fingerprint(out_path)
    ok, min_dist, problems = check_uniqueness(fp)
    if not ok:
        raise RuntimeError(f'{spec["slug"]}: cover not unique: ' + "; ".join(problems))
    manifest = {
        "slug": spec["slug"],
        "listingUrl": spec["listing"],
        "coverPath": f'covers/{spec["slug"]}.png',
        "publicUrl": f'https://benthepythondev00.github.io/covers/{spec["slug"]}.png',
        "width": fp["width"],
        "height": fp["height"],
        "bytes": fp["bytes"],
        "sha256": fp["sha256"],
        "dhash": fp["dhash"],
        "minDhashDistance": min_dist,
        "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    (MANIFESTS / f'{spec["slug"]}.json').write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def verify() -> dict:
    """Check each committed cover and its manifest without rendering anything."""
    report: dict[str, dict] = {}
    problems: list[str] = []
    for spec in MAGNETS_META:
        png = COVERS / f'{spec["slug"]}.png'
        man = MANIFESTS / f'{spec["slug"]}.json'
        if not png.is_file() or not man.is_file():
            problems.append(f'{spec["slug"]}: missing cover or manifest')
            continue
        fp = compute_fingerprint(png)
        data = json.loads(man.read_text(encoding="utf-8"))
        ok, min_dist, uniq = check_uniqueness(fp)
        if (fp["width"], fp["height"]) != (WIDTH, HEIGHT):
            problems.append(f'{spec["slug"]}: {fp["width"]}x{fp["height"]}, expected {WIDTH}x{HEIGHT}')
        if fp["bytes"] < 20_000:
            problems.append(f'{spec["slug"]}: only {fp["bytes"]} bytes, the render is empty')
        if data.get("sha256") != fp["sha256"]:
            problems.append(f'{spec["slug"]}: manifest sha256 is stale')
        if not ok:
            problems.extend(f'{spec["slug"]}: {p}' for p in uniq)
        report[spec["slug"]] = {"sha256": fp["sha256"], "dhash": fp["dhash"], "min_dhash_distance": min_dist}
    if problems:
        raise SystemExit("; ".join(problems))
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--render", action="store_true", help="render the three PNGs and write their manifests")
    ap.add_argument("--verify", action="store_true", help="verify the committed PNGs (default)")
    args = ap.parse_args(argv)

    if args.render:
        if not ESTATE_PDF.is_file() or not MANDALA_PDF.is_file():
            print("run scripts/build_lead_magnets.py first", file=sys.stderr)
            return 1
        scratch = Path(tempfile.mkdtemp(prefix="lead_magnet_covers_"))
        out = {spec["slug"]: render_cover(spec, scratch) for spec in MAGNETS_META}
        print(json.dumps(out, indent=2))
        return 0

    print(json.dumps(verify(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
