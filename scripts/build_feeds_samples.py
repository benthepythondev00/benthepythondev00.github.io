"""Build the free 25-row social samples on /feeds/ from finished Apify runs.

    python scripts/build_feeds_samples.py --dry-run   # read the runs, print what would be written, write nothing
    python scripts/build_feeds_samples.py             # write feeds/samples/<source>.{csv,json}, feeds/samples/index.json
                                                      # and the two generated blocks in feeds/index.html

It starts no run: it reads the datasets of runs that already finished (our own production monitors), so it costs no
Apify compute. A row drops person-level fields (author names, avatars, emails) and cuts the text to 300 characters;
Reddit and Threads handles are public pseudonyms and stay. Token: APIFY_TOKEN, or APIFY_READ_TOKEN_FILE
(default ~/.secrets/apify-read-token.txt).
"""
import argparse
import csv
import io
import json
import os
import re
import sys
import urllib.request

API = "https://api.apify.com/v2"
OWNER = "benthepythondev"
ROWS = 25
SITE = "https://benthepythondev00.github.io"
HERE = os.path.dirname(os.path.abspath(__file__))
FEEDS = os.path.join(HERE, "..", "feeds")
OUT = os.path.join(FEEDS, "samples")
PAGE = os.path.join(FEEDS, "index.html")
MD = os.path.join(FEEDS, "index.md")
LLMS = os.path.join(FEEDS, "llms.txt")
MANIFEST = os.path.join(OUT, "index.json")

START = "<!-- feed-samples:start -->"
END = "<!-- feed-samples:end -->"
SCHEMA_START = "<!-- feed-datasets:start -->"
SCHEMA_END = "<!-- feed-datasets:end -->"

COLUMNS = ["id", "platform", "community", "author", "title", "body", "score", "comments", "url", "published_at", "captured_at"]

# (source key, Actor, portal, what one row is, fixed platform)
SOURCES = [
    ("reddit", "reddit-scraper", "Reddit", "Public subreddit posts with score and comment count", "reddit"),
    ("threads", "threads-keyword-search-scraper", "Meta Threads", "Posts matching a keyword or hashtag, with likes, replies and reposts", "threads"),
    ("linkedin", "linkedin-posts-scraper", "LinkedIn", "Company and public-figure posts with reactions and comment count", "linkedin"),
]


def token() -> str:
    if t := os.environ.get("APIFY_TOKEN"):
        return t
    path = os.path.expanduser(os.environ.get("APIFY_READ_TOKEN_FILE", "~/.secrets/apify-read-token.txt"))
    return open(path).read().strip()


def get(path: str, tok: str):
    req = urllib.request.Request(f"{API}{path}", headers={"Authorization": f"Bearer {tok}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def text_of(value, limit: int = 300) -> str:
    s = re.sub(r"\s+", " ", str(value or "")).strip()
    return s[:limit].rstrip() + "..." if len(s) > limit else s


def iso(value) -> str:
    s = str(value or "")
    return s[:19] + "Z" if s.endswith("+00:00") else s[:19]


def new_row(platform: str, item: dict, captured: str, **kw) -> dict:
    row = {"id": str(item.get("id") or ""), "platform": platform, "community": "", "author": "", "title": "",
           "body": "", "score": None, "comments": None, "url": "", "published_at": "", "captured_at": captured[:19] + "Z"}
    row.update({k: v for k, v in kw.items() if v not in (None, "")})
    return row


def reddit_row(item: dict, captured: str) -> dict:
    sub = str(item.get("subreddit") or "").strip()
    return new_row("reddit", item, captured,
                   community=f"r/{sub}" if sub else "", author=str(item.get("author") or ""),
                   title=text_of(item.get("title"), 200), body=text_of(item.get("content") or item.get("selftext")),
                   score=item.get("score"), comments=item.get("num_comments"),
                   url=str(item.get("permalink") or item.get("url") or ""),
                   published_at=iso(item.get("created_utc") or item.get("pubDate")))


def threads_row(item: dict, captured: str) -> dict:
    return new_row("threads", item, captured, author=str(item.get("username") or ""),
                   title="", body=text_of(item.get("text")), score=item.get("likes"), comments=item.get("replies"),
                   url=str(item.get("url") or ""), published_at=iso(item.get("posted_at")))


def linkedin_row(item: dict, captured: str) -> dict:
    author = item.get("author") or {}
    page = str(author.get("linkedinUrl") or "")
    company = "linkedin.com/company/" in page
    engagement = item.get("engagement") or {}
    posted = item.get("postedAt")
    posted = posted.get("date") if isinstance(posted, dict) else posted
    return new_row("linkedin", item, captured,
                   community=page.rstrip("/").rsplit("/", 1)[-1] if company else "",
                   author=str(author.get("name") or "") if company else "",
                   title="", body=text_of(item.get("content")),
                   score=engagement.get("reactions") or engagement.get("likes"), comments=engagement.get("comments"),
                   url=str(item.get("linkedinUrl") or ""), published_at=iso(posted))


NORMALIZE = {"reddit": reddit_row, "threads": threads_row, "linkedin": linkedin_row}


def pick(source: str, actor: str, platform: str, tok: str) -> dict | None:
    """The newest rows of the source's finished runs, deduplicated, until ROWS clean public rows exist."""
    runs = get(f"/acts/{OWNER}~{actor}/runs?desc=1&limit=25&status=SUCCEEDED", tok)["data"]["items"]
    rows, seen, used, labels = [], set(), [], []
    for run in runs:
        try:
            items = get(f"/datasets/{run['defaultDatasetId']}/items?clean=1&limit=200", tok)
        except Exception:  # noqa: BLE001 - a run whose dataset is gone is skipped
            continue
        got = 0
        for item in items if isinstance(items, list) else []:
            if not isinstance(item, dict) or item.get("over_18"):
                continue
            try:
                row = NORMALIZE[source](item, run.get("finishedAt") or run.get("startedAt") or "")
            except Exception:  # noqa: BLE001 - a status row the normalizer cannot read
                continue
            if not row["id"] or not row["url"] or row["id"] in seen:
                continue
            if row["body"].lower() in ("[removed]", "[deleted]"):
                continue
            seen.add(row["id"])
            rows.append(row)
            got += 1
        if got:
            used.append(run["id"])
            if row_label := run_place(run, tok):
                labels.append(row_label)
        if len(rows) >= ROWS:
            return {"rows": rows[:ROWS], "runs": used, "labels": labels}
    return None


def run_place(run: dict, tok: str) -> str:
    """What the run searched: a subreddit, a keyword, or the pages it read. Read from its stored INPUT."""
    try:
        inp = get(f"/key-value-stores/{run['defaultKeyValueStoreId']}/records/INPUT", tok)
    except Exception:  # noqa: BLE001 - a run without a stored input has no label
        return ""
    for key in ("subreddit", "keyword", "keywords", "query", "searchQuery", "urls", "startUrls"):
        value = inp.get(key)
        if isinstance(value, list) and value:
            value = value[0]
        if isinstance(value, str) and value:
            label = value.replace("https://www.", "").rstrip("/")
            if "linkedin.com/" in label:
                label = re.sub(r"^.*linkedin\.com/(company|in)/", "", label)
            return label[:60]
    return ""


def labels_of(source: str, found: dict) -> list[str]:
    prefix = {"reddit": "r/"}.get(source, "")
    keyword = "keyword " if source == "threads" else ""
    seen, out = set(), []
    for label in found["labels"]:
        key = label.lower()
        if key not in seen and label:
            seen.add(key)
            out.append(keyword + prefix + label)
    return out[:4]


def to_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    writer.writeheader()
    writer.writerows([{k: ("" if r.get(k) is None else r.get(k)) for k in COLUMNS} for r in rows])
    return buf.getvalue()


def caption(source: str, found: dict) -> str:
    places = labels_of(source, found)
    return ", ".join(places) if places else "our last production runs"


def samples_block(built: list[dict]) -> str:
    rows = []
    for b in built:
        csv_url = f"{SITE}/feeds/samples/{b['source']}.csv"
        json_url = f"{SITE}/feeds/samples/{b['source']}.json"
        rows.append(
            f'          <tr>\n'
            f'            <th scope="row">{b["portal"]}<span class="fine"> {b["rows"]} rows</span></th>\n'
            f'            <td data-label="What a row is">{b["what"]}</td>\n'
            f'            <td data-label="Search">{b["caption"]}</td>\n'
            f'            <td data-label="Read on" class="feed-date">{b["captured"]}</td>\n'
            f'            <td data-label="Download" class="feed-dl"><a href="{csv_url}" download data-qa-skip>CSV</a> <a href="{json_url}" data-qa-skip>JSON</a></td>\n'
            f'          </tr>')
    rows.append(
        '          <tr>\n'
        '            <th scope="row">Real estate<span class="fine"> Listingrail</span></th>\n'
        '            <td data-label="What a row is">Daily listing changes from the portals we cover (Zumper, Zillow, Craigslist, Redfin, Realtor.com, Apartments.com, Rightmove, Zoopla, Idealista, Funda, Leboncoin, Immobiliare)</td>\n'
        '            <td data-label="Search">One search per portal</td>\n'
        '            <td data-label="Read on" class="feed-date">refreshed monthly</td>\n'
        '            <td data-label="Download" class="feed-dl"><a href="https://listingrail.com/feeds/">Open</a></td>\n'
        '          </tr>')
    return (f"{START}\n"
            "      <div class=\"feed-table\">\n"
            "        <table>\n"
            f"          <caption>{sum(b['rows'] for b in built)} real rows from our own runs, no form</caption>\n"
            "          <thead><tr><th scope=\"col\">Source</th><th scope=\"col\">What a row is</th><th scope=\"col\">Search</th>"
            "<th scope=\"col\">Read on</th><th scope=\"col\">Download</th></tr></thead>\n"
            "          <tbody>\n" + "\n".join(rows) + "\n          </tbody>\n        </table>\n      </div>\n"
            f"      {END}")


def schema_block(built: list[dict]) -> str:
    datasets = []
    for b in built:
        datasets.append({
            "@type": "Dataset",
            "@id": f"{SITE}/feeds/#{b['source']}",
            "name": f"{b['portal']}: 25-row sample",
            "description": (f"25 real {b['portal']} rows from {b['actor']} production runs: {b['caption']}, read on "
                            f"{b['captured']} and normalized to an {len(COLUMNS)}-column feed format. Public sample: avatars, emails "
                            "and LinkedIn member names are dropped; text is cut at 300 characters."),
            "isAccessibleForFree": True,
            "dateModified": b["capturedIso"],
            "temporalCoverage": b["capturedIso"][:10],
            "creator": {"@type": "Organization", "name": "benthepythondev", "url": SITE},
            "variableMeasured": COLUMNS,
            "distribution": [
                {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{SITE}/feeds/samples/{b['source']}.csv"},
                {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE}/feeds/samples/{b['source']}.json"},
            ],
        })
    graph = {"@context": "https://schema.org", "@graph": datasets}
    return f"{SCHEMA_START}\n  <script type=\"application/ld+json\">\n{json.dumps(graph, indent=2, ensure_ascii=False)}\n  </script>\n  {SCHEMA_END}"


def md_block(built: list[dict]) -> str:
    rows = [f"| {b['portal']} ({b['rows']} rows) | {b['what']} | {b['caption']} | {b['captured']} | "
            f"[CSV]({SITE}/feeds/samples/{b['source']}.csv) · [JSON]({SITE}/feeds/samples/{b['source']}.json) |" for b in built]
    rows.append("| Real estate (Listingrail) | Daily listing changes from the portals we cover (Zumper, Zillow, Craigslist, "
                "Redfin, Realtor.com, Apartments.com, Rightmove, Zoopla, Idealista, Funda, Leboncoin, Immobiliare) | One search per "
                "portal | refreshed monthly | [Open](https://listingrail.com/feeds/) |")
    return (f"{START}\n| Source | What a row is | Search | Read on | Download |\n| --- | --- | --- | --- | --- |\n"
            + "\n".join(rows) + f"\n{END}")


def llms_block(built: list[dict]) -> str:
    lines = [f"- {b['portal']}: {b['rows']} real rows from {b['actor']} ({b['caption']}), read {b['captured']}. "
             f"CSV {SITE}/feeds/samples/{b['source']}.csv · JSON {SITE}/feeds/samples/{b['source']}.json" for b in built]
    lines.append("- Real estate: 25-row samples for every portal we cover (Zumper, Zillow, Craigslist, Redfin, Realtor.com, "
                 "Apartments.com, Rightmove, Zoopla, Idealista, Funda, Leboncoin, Immobiliare) at https://listingrail.com/feeds/")
    return f"{START}\n" + "\n".join(lines) + f"\n{END}"


def replace_block(page: str, start: str, end: str, new: str) -> str:
    a = page.find(start)
    b = page.find(end)
    if a < 0 or b < 0 or b < a:
        raise SystemExit(f"feeds/index.html has no {start} ... {end} block to fill")
    return page[:a] + new + page[b + len(end):]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    tok = token()
    built, missing = [], []
    for source, actor, portal, what, platform in SOURCES:
        found = pick(source, actor, platform, tok)
        if not found:
            missing.append(source)
            print(f"{source:9} no finished runs with {ROWS} clean public rows: left out")
            continue
        captured_iso = found["rows"][0]["captured_at"]
        item = {"source": source, "actor": f"{OWNER}/{actor}", "portal": portal, "what": what, "rows": len(found["rows"]),
                "runs": found["runs"], "labels": labels_of(source, found), "caption": caption(source, found),
                "capturedIso": captured_iso, "captured": captured_iso[:10],
                "filled": {c: sum(1 for r in found["rows"] if r.get(c) not in (None, "")) for c in COLUMNS}}
        built.append((item, found["rows"]))
        print(f"{source:9} {len(found['rows'])} rows from {len(found['runs'])} run(s) {found['runs'][0][:12]} "
              f"read {captured_iso[:10]} places={item['labels']} first={found['rows'][0]['url'][:70]}")
    if not built:
        raise SystemExit("nothing to write")
    if args.dry_run:
        print(f"dry run: {len(built)} samples, left out: {missing or 'none'}")
        return
    os.makedirs(OUT, exist_ok=True)
    for item, rows in built:
        json.dump({"source": item["source"], "actor": item["actor"], "portal": item["portal"],
                   "capturedAt": item["capturedIso"], "apifyRuns": item["runs"], "columns": COLUMNS, "rows": rows},
                  open(os.path.join(OUT, f"{item['source']}.json"), "w"), indent=1, ensure_ascii=False)
        open(os.path.join(OUT, f"{item['source']}.csv"), "w").write(to_csv(rows))
    items = [b[0] for b in built]
    json.dump({"generatedAt": items[0]["capturedIso"], "columns": COLUMNS, "samples": items},
              open(MANIFEST, "w"), indent=1, ensure_ascii=False)
    page = open(PAGE, encoding="utf-8").read()
    page = replace_block(page, START, END, samples_block(items))
    page = replace_block(page, SCHEMA_START, SCHEMA_END, schema_block(items))
    open(PAGE, "w", encoding="utf-8").write(page)
    for path, render in ((MD, md_block), (LLMS, llms_block)):
        try:
            old = open(path, encoding="utf-8").read()
        except OSError:
            print(f"{os.path.basename(path)} missing: its sample block was not updated")
            continue
        open(path, "w", encoding="utf-8").write(replace_block(old, START, END, render(items)))
    print(f"{len(built)} samples written, left out: {missing or 'none'}")


if __name__ == "__main__":
    sys.exit(main())
