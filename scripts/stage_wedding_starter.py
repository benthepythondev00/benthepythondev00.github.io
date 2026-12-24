"""Stage only the wedding page and additive discovery edits for the Listingrail static site.

Pass a fresh snapshot of the destination's llms.txt and sitemap.xml. The output
is a reviewable overlay, never a sync of other offers or a write to the server.
"""
import argparse
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ROUTE = "spreadsheets/wedding-budget-spreadsheet/"
URL = "https://listingrail.com/" + ROUTE
SOURCE = "https://benthepythondev00.github.io"
SITEMAP = "https://listingrail.com/spreadsheets/sitemap.xml"


def discovery(llms, index):
    root = ET.fromstring(index)
    if root.tag != "{http://www.sitemaps.org/schemas/sitemap/0.9}sitemapindex":
        raise ValueError("Expected a sitemap index")
    if SITEMAP not in [node.text for node in root.findall("./{*}sitemap/{*}loc")]:
        if "</sitemapindex>" not in index:
            raise ValueError("Unsupported sitemap index format")
        index = index.replace("</sitemapindex>", f"  <sitemap><loc>{SITEMAP}</loc></sitemap>\n</sitemapindex>")
    if URL not in llms:
        entry = next(line for line in (ROOT / "books/llms.txt").read_text().splitlines() if URL in line)
        llms = llms.rstrip() + "\n\n## Wedding planning\n\n" + entry + "\n"
    return llms, index


def stage(snapshot, output):
    llms, index = discovery((snapshot / "llms.txt").read_text(), (snapshot / "sitemap.xml").read_text())
    output.mkdir(parents=True, exist_ok=False)
    page = output / ROUTE
    page.mkdir(parents=True)
    for filename in ("starter.js", "cellwork-wedding-budget.xlsx"):
        shutil.copyfile(ROOT / ROUTE / filename, page / filename)
    html = (ROOT / ROUTE / "index.html").read_text()
    for asset in ("cellwork-debt-snowball/style.css", "books/attrib.js", "favicon.ico"):
        filename = Path(asset).name
        shutil.copyfile(ROOT / asset, page / filename)
        html = html.replace(f'"/{asset}"', f'"{filename}"')
    # Related tools still live on Pages. Avoid publishing copies on Listingrail.
    html = html.replace('href="/', f'href="{SOURCE}/')
    (page / "index.html").write_text(html)
    shutil.copyfile(ROOT / "spreadsheets/sitemap.xml", output / "spreadsheets/sitemap.xml")
    (output / "sitemap.xml").write_text(index)
    (output / "llms.txt").write_text(llms)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    stage(args.snapshot, args.output)
