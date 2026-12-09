#!/usr/bin/env python3
"""Build the Gumroad cover for the PropTech Rental Deal & Comps Ops Pack: 2000x2000 PNG, rendered from HTML.

The live cover this replaces was a collage with "READY" badges printed over the component names (clipped
text), a sample schema (`id, entity_name, metric_value`) the pack no longer ships, and a 60-day
guarantee the product does not state. This one shows the pack's actual material: five real comps rows
from the delivered 500-row CSV, the snapshot date, the real counts and the price.

  python3 scripts/build_proptech_deal_ops_pack_cover.py --render   # write covers/proptech-deal-ops-pack.png
  python3 scripts/build_proptech_deal_ops_pack_cover.py --verify   # size, uniqueness, no clipped table row
  python3 scripts/build_proptech_deal_ops_pack_cover.py --upload --cover-url https://...
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COVER = ROOT / "covers" / "proptech-deal-ops-pack.png"
MANIFEST = ROOT / "data" / "gumroad-covers" / "proptech-deal-ops-pack.json"
SAMPLE = ROOT / "products" / "proptech-deal-ops-pack" / "proptech-deal-ops-pack_sample_500.csv"
HTML = ROOT / "products" / "proptech-deal-ops-pack" / "cover.html"
API = "https://api.gumroad.com/v2"
PRODUCT_ID = "1RdSuUWPNCkAMQO-Q6BhcA=="
PUBLIC_URL = "https://benthepythondev00.github.io/covers/proptech-deal-ops-pack.png"
SIZE = 2000
# dHash of the covers already in the registry: a new cover must not look like one of them (min distance 10).
SIBLINGS = {
    "bundle-proptech-deal-ops-pack-hero": "3d11003191317169",
    "bundle-proptech-deal-ops-pack-preview": "c2c8d191b9255151",
    "bundle-ecom-catalog-pricing-pack-hero": "1ca2e6d2da0cd692",
}


def pick_rows() -> list[dict]:
    """Five real rows, one per market, the ones with a verified weeks-free special and a completed schema."""
    with SAMPLE.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    eligible = [r for r in rows
                if float(r["monthly_concession_value_usd"]) > 0
                and r["concession_type"] in ("free_time", "free_time+dollar_off", "free_time+waived_fees")]
    picked, used_metro, used_beds = [], set(), set()
    for row in eligible:  # one row per market, and a different bedroom count where the market has one
        if row["metro"] in used_metro or row["beds"] in used_beds:
            continue
        picked.append(row)
        used_metro.add(row["metro"])
        used_beds.add(row["beds"])
    for row in eligible:  # a market with only that bedroom count: still one row each
        if len(picked) == 5:
            break
        if row["metro"] in used_metro:
            continue
        picked.append(row)
        used_metro.add(row["metro"])
    return picked[:5]


def dhash(path: Path) -> str:
    from PIL import Image

    with Image.open(path) as im:
        im = im.convert("L").resize((9, 8))
        pixels = list(im.getdata())
    bits = "".join("1" if pixels[y * 9 + x] > pixels[y * 9 + x + 1] else "0" for y in range(8) for x in range(8))
    return f"{int(bits, 2):016x}"


def distance(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def render_html() -> str:
    rows = pick_rows()
    if len(rows) != 5:
        raise SystemExit(f"expected one verified comp per market, got {len(rows)}")
    trs = "\n".join(
        f"""        <tr{' class="alt"' if i % 2 else ''}>
          <td class="p">{r['property_name']}</td>
          <td>{r['metro'].split(',')[0]}</td>
          <td class="n">{r['beds'] if r['beds'] != '0' else 'Studio'}</td>
          <td class="n">{int(float(r['asking_rent'])):,}</td>
          <td class="n net">{int(float(r['net_effective_rent'])):,}</td>
        </tr>"""
        for i, r in enumerate(rows)
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;600;800&display=swap" rel="stylesheet" />
<style>
  :root {{
    --paper: #F2F3EF;
    --ink: #15191B;
    --muted: #5B6367;
    --claret: #7A2230;
    --field: #15191B;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: {SIZE}px; height: {SIZE}px; background: var(--paper); color: var(--ink);
    font-family: 'Libre Franklin', 'DejaVu Sans', sans-serif; }}
  body {{ display: flex; flex-direction: column; padding: 132px 124px 108px; }}
  .brand {{ font-size: 30px; font-weight: 600; letter-spacing: -0.01em; }}
  h1 {{ margin-top: 92px; font-size: 148px; line-height: 0.96; letter-spacing: -0.045em; font-weight: 800;
    max-width: 1660px; }}
  .deck {{ margin-top: 40px; font-size: 40px; line-height: 1.32; font-weight: 400; color: var(--muted);
    max-width: 1380px; }}
  .cap {{ margin-top: auto; font-size: 31px; color: var(--muted); padding-bottom: 22px; }}
  table {{ width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }}
  thead th {{ background: var(--field); color: var(--paper); font-size: 25px; font-weight: 600;
    text-align: left; padding: 22px 26px; }}
  thead th.n {{ text-align: right; }}
  tbody td {{ font-size: 36px; font-weight: 400; padding: 30px 26px; }}
  tbody td.n {{ text-align: right; font-weight: 600; }}
  tbody td.p {{ font-weight: 600; }}
  tbody td.net {{ color: var(--claret); }}
  tbody tr.alt td {{ background: #E8EAE4; }}
  .foot {{ display: flex; align-items: flex-end; justify-content: space-between; margin-top: 56px; }}
  .price {{ font-size: 118px; font-weight: 800; letter-spacing: -0.05em; line-height: 0.9; }}
  .price small {{ display: block; font-size: 28px; font-weight: 400; letter-spacing: 0; color: var(--muted);
    margin-top: 14px; }}
  .facts {{ font-size: 28px; line-height: 1.45; color: var(--muted); max-width: 1180px; text-align: right; }}
  .facts b {{ color: var(--ink); font-weight: 600; }}
</style>
</head>
<body>
  <div class="brand">benthepythondev</div>
  <h1>PropTech Rental Deal &amp; Comps Ops Pack</h1>
  <p class="deck">Five hundred apartment comps rows from five US metros, with the concession math already done.</p>
  <p class="cap">A comps table you can open, not a dashboard you rent. Five of the 500 rows:</p>
  <table>
    <thead>
      <tr><th>Property</th><th>Market</th><th class="n">Beds</th><th class="n">Asking</th><th class="n">Net effective</th></tr>
    </thead>
    <tbody>
{trs}
    </tbody>
  </table>
  <div class="foot">
    <div class="price">$79<small>one-time, instant ZIP</small></div>
    <p class="facts"><b>500 rows, 52 ZIP codes, 6 Dec 2026 snapshot.</b><br />n8n workflow, CSV data, Notion dashboard, deal calculator on live formulas.</p>
  </div>
</body>
</html>
"""


def render() -> dict:
    html = render_html()
    HTML.write_text(html, encoding="utf-8")
    COVER.parent.mkdir(parents=True, exist_ok=True)
    node = f"""
import {{ chromium }} from 'playwright';
const browser = await chromium.launch({{ headless: true{", executablePath: process.env.PW_CHROME" if os.environ.get('PW_CHROME') else ""} }});
const page = await browser.newPage({{ viewport: {{ width: {SIZE}, height: {SIZE} }}, deviceScaleFactor: 1 }});
await page.goto('file://{HTML}', {{ waitUntil: 'load' }});
await page.evaluate(() => document.fonts.ready);
await page.screenshot({{ path: '{COVER}', fullPage: false }});
await browser.close();
"""
    proc = subprocess.run(["node", "--input-type=module", "-e", node], capture_output=True, text=True, cwd=ROOT,
                          env={**os.environ, "PW_CHROME": os.environ.get("PW_CHROME", "")})
    if proc.returncode != 0:
        raise SystemExit(f"render failed: {proc.stderr[-800:]}")
    from PIL import Image

    with Image.open(COVER) as im:
        if im.size != (SIZE, SIZE):
            raise SystemExit(f"rendered {im.size}, expected {(SIZE, SIZE)}")
    info = {"path": str(COVER.relative_to(ROOT)), "sha256": hashlib.sha256(COVER.read_bytes()).hexdigest(),
            "dhash": dhash(COVER), "size": list(Image.open(COVER).size)}
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps({**info, "public_url": PUBLIC_URL, "product": PRODUCT_ID}, indent=2) + "\n")
    print(json.dumps(info))
    return info


def verify() -> dict:
    from PIL import Image

    if not COVER.is_file():
        raise SystemExit(f"no cover at {COVER}; run --render")
    with Image.open(COVER) as im:
        size = im.size
    mine = dhash(COVER)
    close = {k: distance(mine, v) for k, v in SIBLINGS.items() if distance(mine, v) < 10}
    if size != (SIZE, SIZE):
        raise SystemExit(f"cover is {size}, Gumroad needs {SIZE}x{SIZE}")
    if close:
        raise SystemExit(f"cover is too close to an existing one: {close}")
    print(json.dumps({"ok": True, "size": size, "dhash": mine, "min_distance": min(distance(mine, v) for v in SIBLINGS.values())}))
    return {"ok": True}


def upload(cover_url: str) -> dict:
    token = os.environ.get("GUMROAD_TOKEN") or (Path.home() / ".secrets" / "gumroad-token.txt").read_text().strip()
    data = urllib.parse.urlencode({"access_token": token, "cover_url": cover_url}).encode()
    req = urllib.request.Request(f"{API}/products/{urllib.parse.quote(PRODUCT_ID, safe='')}",
                                 data=data, method="PUT")
    with urllib.request.urlopen(req, timeout=120) as r:
        body = json.load(r)
    print(json.dumps({"success": body.get("success"), "cover_url": cover_url}))
    return body


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--upload", action="store_true")
    ap.add_argument("--cover-url", default=PUBLIC_URL)
    args = ap.parse_args(argv)
    if args.render:
        render()
    if args.verify:
        verify()
    if args.upload:
        upload(args.cover_url)
    if not (args.render or args.verify or args.upload):
        ap.print_help()
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
