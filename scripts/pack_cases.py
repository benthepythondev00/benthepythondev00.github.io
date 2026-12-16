"""Historical analyses for two worksheets. Render the same observations in HTML and Markdown."""
import json
from dataclasses import dataclass
from html import escape
from pathlib import Path


HISTORY = json.loads(Path(__file__).with_name("pack_history.json").read_text())


@dataclass(frozen=True)
class Case:
    title: str
    finding: str
    legend: str
    columns: tuple[str, ...]
    rows: list[tuple[str, ...]]
    method: tuple[str, ...]
    sample_title: str
    sample: dict
    credit: str
    links: dict[str, tuple[str, str]]


def facebook():
    data = HISTORY["facebook"]
    rows = []
    for month, v in data["months"].items():
        rows.append((f"2014-{int(month):02}", f"{v['per_100_reach']:.2f}",
                     f"{v['per_100_impressions']:.2f}", f"{v['mean_per_100_reach']:.2f}",
                     f"{v['posts']}", f"{v['interactions']:,}", f"{v['reach']:,}", f"{v['impressions']:,}",
                     f"{v['likes']:,}", f"{v['comments']:,}", f"{v['shares']:,}"))
    return Case(
        title="Two engagement rates for the same Facebook posts in 2014",
        finding="Across 353 unpaid posts on one cosmetics page, 66,770 interactions worked out to "
                "1.62 per 100 reached and 0.70 per 100 impressions. Only the denominator changed.",
        legend="Each month groups posts by publication date. Counts cover each post’s lifetime. "
               "Rates are per 100 exposures. The mean gives each post equal weight.",
        columns=("Month", "Reach rate", "Impression rate", "Mean reach rate", "Posts", "Interactions",
                 "Reach", "Impressions", "Likes", "Comments", "Shares"),
        rows=rows,
        method=(
            "Add likes, comments and shares. Multiply that sum by 100 and divide by summed post reach "
            "(4,110,552) or impressions (9,562,566). Averaging the individual reach rates instead gives "
            "2.51 per 100 because a small post carries as much weight as a large one.",
            "Compare the first two qualifying posts in the file. The first had fewer interactions "
            "(100 versus 164) but a higher rate per 100 reached (100 × 100 / 2,752 = 3.63 versus "
            "100 × 164 / 10,460 = 1.57).",
            "The public file contains 500 of the study’s 790 posts. We removed 139 paid posts, one with "
            "unknown payment status and four unpaid posts missing interaction counts. We checked the "
            "remaining sums against the reported totals. We excluded three January posts with fewer "
            "impressions than reach for unknown reasons. Keeping them gives 1.58 per 100 reached across 356 posts.",
            "The same person can appear in the reach of several posts. Post ages can vary. This historical "
            "sample cannot measure unique monthly audiences or serve as a current cross-platform benchmark.",
        ),
        sample_title="Two December posts in JSON",
        sample=data["sample"],
        credit="Moro, S., Rita, P., & Vala, B. (2016). {dataset}. UCI Machine Learning Repository. "
               "{docs} · {license}. We selected fields, renamed them, filtered posts and calculated monthly rates.",
        links={"dataset": ("Facebook Metrics", "https://doi.org/10.24432/C5QK55"),
               "docs": ("Source documentation", "https://archive.ics.uci.edu/dataset/368/facebook+metrics"),
               "license": ("CC BY 4.0", data["license"])},
    )


def equities():
    data = HISTORY["equities"]
    rows = []
    for ticker, v in data["tickers"].items():
        before, after = v["prior"], v["latest"]
        pairs = [f"{before[k]} → {after[k]}" for k in ("mentions", "sources", "days_with_matches")]
        scores = [f"{before[k]:.2f} → {after[k]:.2f}" for k in ("score_sum", "index")]
        rows.append((ticker, *pairs, *scores, f"{v['mention_growth_pct']:+.2f}%",
                     f"{v['index_change_points']:+.2f}"))
    return Case(
        title="Did more mentions mean higher sentiment in September 2026?",
        finding="Of 19 equities, 14 had more mentions in the second week. Seven of those 14 had a lower "
                "sentiment index. NVDA mentions rose 34.01% while its index fell 6.14 points.",
        legend="Read each pair from September 1–7 to September 8–14, 2026 (UTC). Sources count distinct "
               "source labels per ticker and week. Days count dates with at least one match.",
        columns=("Ticker", "Mentions", "Sources", "Days", "Score sum", "Index", "Mention growth", "Index Δ (pts)"),
        rows=rows,
        method=(
            "Each mention is one ticker and URL pair. Divide the sum of Cheruvo’s model scores (−1 to +1) "
            "by mentions and multiply by 100. NVDA went from 100 × 78.55 / 247 = 31.80 to "
            "100 × 84.95 / 331 = 25.66. Subtract the earlier index from the later one before rounding "
            "to two decimals. Mention growth is 100 × (331 / 247 − 1) = 34.01%.",
            "We used the 17,091 rows marked “stabile” in the collection period field out of 25,548. "
            "Of 7,209 matches published in "
            "these weeks, 4,676 remained after excluding symbols ending in -USD. All had a ticker, URL, "
            "source and score. We kept the first row in file order for each ticker and exact URL across "
            "both weeks, removing 135 repeats.",
            "Requiring 30 mentions in each week excluded 11 thinly covered tickers and 400 matches. "
            "That left 4,141 matches, with 1,620 in the first week and 2,521 in the second. "
            "Four tickers had gaps in daily coverage. We left missing days unfilled.",
            "One story may match several tickers or appear at several URLs. Coverage and source mix vary. "
            "These historical scores describe model judgments about headlines. They cannot establish "
            "investor sentiment or predict returns. This example offers no investment advice.",
        ),
        sample_title="NVDA weekly aggregates in JSON",
        sample=dict(ticker="NVDA", prior_utc=data["prior_utc"], latest_utc=data["latest_utc"],
                    **data["tickers"]["NVDA"]),
        credit="Data from {gdelt}. Sentiment scores computed by {cheruvo}. Michele Santacaterina (2026), "
               "{card}. {terms}. Retain both linked credits when reusing these aggregates.",
        links={"gdelt": ("The GDELT Project", "https://www.gdeltproject.org/"),
               "cheruvo": ("Cheruvo", "https://huggingface.co/cheruvo"),
               "card": ("Cheruvo Financial News Sentiment", data["source"].replace("/resolve/", "/blob/")
                        .replace("cheruvo_sentiment.csv", "README.md")),
               "terms": ("GDELT terms of use", data["terms"])},
    )


CASES = {"social-profile-and-post-metrics": facebook, "stock-sentiment-intelligence-ops-pack": equities}


def render_case(slug):
    if slug not in CASES:
        return "", ""
    case = CASES[slug]()
    sample = json.dumps(case.sample, indent=2)
    credit = case.credit + f" Data checked {HISTORY['verified']}."
    html_credit = escape(credit).format(**{
        key: f'<a href="{escape(url)}">{escape(label)}</a>' for key, (label, url) in case.links.items()
    })
    md_credit = credit.format(**{key: f"[{label}]({url})" for key, (label, url) in case.links.items()})
    headings = "".join(f'<th scope="col">{escape(label)}</th>' for label in case.columns)
    body = []
    for name, *values in case.rows:
        cells = "".join(f'<td class="num">{escape(value)}</td>' for value in values)
        body.append(f'<tr><th scope="row">{escape(name)}</th>{cells}</tr>')
    method = "".join(f"<p>{escape(p)}</p>" for p in case.method)
    markup = f"""<section class="band" id="history" aria-labelledby="history-title">
    <div class="wrap">
      <h2 id="history-title">{escape(case.title)}</h2>
      <p class="lede">{escape(case.finding)}</p>
      <p class="spec-note">{html_credit}</p>
      <p>{escape(case.legend)}</p>
      <div class="table-wrap" tabindex="0" role="region" aria-labelledby="history-title">
        <table aria-labelledby="history-title"><thead><tr>{headings}</tr></thead>
          <tbody>{''.join(body)}</tbody></table>
      </div>
      <div class="two-col">
        <div><h3>How to reproduce the result</h3>{method}</div>
        <div>
          <h3>{escape(case.sample_title)}</h3>
          <pre class="code-well listing-json" tabindex="0">{escape(sample)}</pre>
        </div>
      </div>
    </div>
  </section>
  """
    table = "\n".join("| " + " | ".join(row) + " |" for row in
                      [case.columns, ["---"] * len(case.columns), *case.rows])
    md = "\n\n".join([f"## {case.title}", case.finding, md_credit, case.legend, table, "### How to reproduce the result",
                      *case.method, f"### {case.sample_title}", f"```json\n{sample}\n```"])
    return markup, md
