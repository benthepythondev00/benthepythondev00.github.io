"""Rebuild pack_history.json on stdout. Only this verification step needs the network."""
import csv
import hashlib
import io
import json
import urllib.request
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP


UCI = "https://archive.ics.uci.edu/static/public/368/facebook+metrics.zip"
CHERUVO = ("https://huggingface.co/datasets/cheruvo/financial-news-sentiment/"
           "resolve/9116a2d4fb0808ab9586583337b6d563a5375aa6/cheruvo_sentiment.csv")


def source(url, checksum, member=None):
    with urllib.request.urlopen(url, timeout=40) as response:
        data = response.read()
    if member:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            data = archive.read(member)
    if hashlib.sha256(data).hexdigest() != checksum:
        raise ValueError(f"Source changed, review before updating the snapshot: {url}")
    return io.StringIO(data.decode("utf-8-sig"))


def rounded(value):
    return float(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def per_hundred(count, base):
    return Decimal(100) * count / base


def summarize_posts(posts):
    counts = {key: sum(p[key] for p in posts) for key in
              ("likes", "comments", "shares", "interactions", "reach", "impressions")}
    mean = sum(per_hundred(p["interactions"], p["reach"]) for p in posts) / len(posts)
    return dict(posts=len(posts), **counts,
                per_100_reach=rounded(per_hundred(counts["interactions"], counts["reach"])),
                per_100_impressions=rounded(per_hundred(counts["interactions"], counts["impressions"])),
                mean_per_100_reach=rounded(mean))


def facebook(rows):
    posts = []
    exclusions = Counter()
    for row in rows:
        if row["Paid"] != "0":
            exclusions["paid" if row["Paid"] == "1" else "unknown_paid"] += 1
            continue
        if not all(row[key].strip() for key in ("like", "comment", "share")):
            exclusions["incomplete"] += 1
            continue
        reach = int(row["Lifetime Post Total Reach"])
        impressions = int(row["Lifetime Post Total Impressions"])
        likes, comments, shares = (int(row[key]) for key in ("like", "comment", "share"))
        interactions = likes + comments + shares
        if min(reach, impressions) <= 0 or interactions != int(row["Total Interactions"]):
            raise ValueError("Invalid exposure or interaction total")
        posts.append(dict(month=int(row["Post Month"]), paid=0, likes=likes, comments=comments,
                          shares=shares, interactions=interactions, reach=reach, impressions=impressions))
    eligible = [p for p in posts if p["impressions"] >= p["reach"]]
    exclusions["impressions_below_reach"] = len(posts) - len(eligible)
    months = {str(m): summarize_posts([p for p in eligible if p["month"] == m]) for m in range(1, 13)}
    return dict(credit="Moro, S., Rita, P., & Vala, B. (2016). Facebook Metrics. UCI Machine Learning "
                       "Repository. https://doi.org/10.24432/C5QK55",
                license="https://creativecommons.org/licenses/by/4.0/", source=UCI,
                adaptation="Filtered unpaid posts, summed lifetime metrics and calculated rates by publication month.",
                exclusions=exclusions, before_exposure_check=summarize_posts(posts),
                total=summarize_posts(eligible), months=months, sample=dict(year=2014, posts=eligible[:2]))


def equities(rows):
    seen = set()
    groups = defaultdict(lambda: ([], []))
    flow = Counter()
    for row in rows:
        flow["all"] += 1
        if row["periodo_raccolta"] != "stabile":
            continue
        flow["stable"] += 1
        timestamp = datetime.fromisoformat(row["data_pubblicazione"])
        if timestamp.utcoffset() != timedelta(0):
            raise ValueError("Expected UTC publication time")
        day = timestamp.date().isoformat()
        if not "2026-09-01" <= day < "2026-09-15":
            continue
        flow["in_window"] += 1
        ticker = row["ticker"]
        if ticker.endswith("-USD"):
            continue
        flow["equity"] += 1
        if not all(row[key].strip() for key in ("ticker", "url", "fonte", "sentiment")):
            flow["missing"] += 1
            continue
        key = ticker, row["url"]
        if key in seen:
            flow["duplicates"] += 1
            continue
        seen.add(key)
        score = Decimal(row["sentiment"])
        if not -1 <= score <= 1 or row["origine_punteggio"] != "llm2":
            raise ValueError("Unexpected score or model")
        week = 0 if day < "2026-09-08" else 1
        groups[ticker][week].append((day, row["fonte"], score))

    table = {}
    for ticker, weeks in sorted(groups.items()):
        prior, latest = map(len, weeks)
        if min(prior, latest) < 30:
            flow["thin_tickers"] += 1
            flow["thin_matches"] += prior + latest
            continue
        pair = {}
        indices = []
        for label, matches in zip(("prior", "latest"), weeks):
            dates, sources, scores = zip(*matches)
            index = per_hundred(sum(scores), len(matches))
            indices.append(index)
            pair[label] = dict(mentions=len(matches), sources=len(set(sources)), days_with_matches=len(set(dates)),
                               score_sum=float(sum(scores)), index=rounded(index))
        table[ticker] = dict(**pair, mention_growth_pct=rounded(per_hundred(latest - prior, prior)),
                             index_change_points=rounded(indices[1] - indices[0]))
    flow.setdefault("missing", 0)
    return dict(credit="Data from The GDELT Project (https://www.gdeltproject.org/). "
                       "Sentiment scores computed by Cheruvo (https://huggingface.co/cheruvo).",
                terms="https://www.gdeltproject.org/about.html#termsofuse", source=CHERUVO,
                prior_utc="2026-09-01 through 2026-09-07", latest_utc="2026-09-08 through 2026-09-14",
                flow=flow, tickers=table)


if __name__ == "__main__":
    social = source(UCI, "666ec82952b7ce90b464f5a87ec4f0fe92d9a63208f2fcb2d0443cb5f31c3f4c",
                    "dataset_Facebook.csv")
    stock = source(CHERUVO, "97301176ee1743cbc148ff6f66c82d886754f15e99f8340344f3e37ec6e97f02")
    print(json.dumps(dict(verified="2026-12-16", facebook=facebook(csv.DictReader(social, delimiter=";")),
                          equities=equities(csv.DictReader(stock))), indent=2))
