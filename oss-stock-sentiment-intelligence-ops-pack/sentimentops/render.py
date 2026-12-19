"""Markdown, table, JSON and CSV rendering for sentimentops output."""

from __future__ import annotations

import csv
import io
import json
from typing import Dict, Iterable, List, Optional, Sequence


def number(value: Optional[float]) -> str:
    if value is None:
        return "n/a"
    if float(value).is_integer():
        return f"{int(value):,}"
    return f"{value:,.2f}"


def signed(value: Optional[float]) -> str:
    if value is None:
        return "n/a"
    if value > 0:
        return f"+{value:.2f}"
    return f"{value:.2f}"


def signed_pct(value: Optional[float]) -> str:
    if value is None:
        return "n/a"
    if value > 0:
        return f"+{value:.2f}%"
    return f"{value:.2f}%"


def _signals_text(signals: Sequence[Dict[str, object]]) -> str:
    if not signals:
        return "no alert signals"
    return "; ".join(f"{s['reason']} (+{s['points']:g})" for s in signals)


def markdown_table(headers: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |")
    return "\n".join(lines)


def unicode_table(headers: Sequence[str], rows: Sequence[Sequence[object]]) -> str:
    widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))

    def line(values: Sequence[object]) -> str:
        return "  ".join(str(v).ljust(widths[i]) for i, v in enumerate(values)).rstrip()

    out = [line(headers), "  ".join("-" * w for w in widths)]
    out.extend(line(row) for row in rows)
    return "\n".join(out)


def _momentum_column(rows: Sequence[Dict[str, object]]) -> List[str]:
    return ["Momentum"] if any("momentum_signal" in row for row in rows) else []


def _ticker_row(entity: Dict[str, object], show_momentum: bool) -> List[object]:
    return [
        entity["ticker"],
        entity["name"],
        signed(entity["sentiment_index"]),
        signed(entity["prior_sentiment_index"]),
        signed(entity["sentiment_delta"]),
        entity["direction"] or "n/a",
        entity["label"] or "n/a",
        *([entity.get("momentum_signal", "n/a")] if show_momentum else []),
        number(entity["mentions_24h"]),
        signed_pct(entity["mention_change_pct"]),
        entity["rank"] if entity["rank"] is not None else "-",
        entity["observations"],
    ]


def analysis_markdown(result: Dict[str, object], entities: Sequence[Dict[str, object]]) -> str:
    m = result["metrics"]
    momentum = _momentum_column(entities)
    lines = [
        f"# Stock sentiment report ({result['as_of']})",
        "",
        f"Window: the {result['window_days']} days ending {result['as_of']} compared with the {result['window_days']} days before it.",
        "",
        "## Summary",
        "",
        markdown_table(
            ["Metric", "Value"],
            [
                ["Tickers tracked", m["entities_total"]],
                ["Observations (all / current / prior)", f"{m['observations_total']} / {m['observations_current']} / {m['observations_prior']}"],
                ["Weighted sentiment index (current)", signed(m["weighted_index_overall"])],
                ["Weighted sentiment index (prior)", signed(m["prior_index_overall"])],
                ["Index change", signed(m["overall_delta"])],
                ["Bullish tickers", m["bullish_tickers"]],
                ["Neutral tickers", m["neutral_tickers"]],
                ["Bearish tickers", m["bearish_tickers"]],
                ["Alerts (high / medium / low)", f"{m['alerts_high']} / {m['alerts_medium']} / {m['alerts_low']}"],
                ["Average mentions (latest snapshot)", number(m["average_mentions_current"])],
                ["Total mentions (latest snapshot)", number(m["total_mentions_current"])],
            ],
        ),
        "",
        "## Highlights",
        "",
        markdown_table(
            ["Highlight", "Ticker", "Value"],
            [
                [
                    "Top bullish",
                    (result.get("top_bullish") or {}).get("ticker", "-"),
                    signed((result.get("top_bullish") or {}).get("sentiment_index")),
                ],
                [
                    "Top bearish",
                    (result.get("top_bearish") or {}).get("ticker", "-"),
                    signed((result.get("top_bearish") or {}).get("sentiment_index")),
                ],
                [
                    "Top rising",
                    (result.get("top_rising") or {}).get("ticker", "-"),
                    signed((result.get("top_rising") or {}).get("sentiment_delta")),
                ],
                [
                    "Top falling",
                    (result.get("top_falling") or {}).get("ticker", "-"),
                    signed((result.get("top_falling") or {}).get("sentiment_delta")),
                ],
                [
                    "Biggest mention surge",
                    (result.get("biggest_mention_surge") or {}).get("ticker", "-"),
                    signed_pct((result.get("biggest_mention_surge") or {}).get("mention_change_pct")),
                ],
            ],
        ),
        "",
        "## Tickers in the current window",
        "",
    ]
    if "scored_current" in m:
        lines.extend([
            "Actor momentum reflects 24-hour mention growth and rank movement. "
            f"Only separate sentiment scores enter the index ({m['scored_current']} current, "
            f"{m['scored_prior']} prior). Mentions use the latest snapshot per ticker.",
            "",
        ])
    if entities:
        lines.append(
            markdown_table(
                ["Ticker", "Name", "Index", "Prior", "Delta", "Direction", "Label", *momentum, "Mentions", "Change", "Rank", "Obs"],
                [_ticker_row(e, bool(momentum)) for e in entities],
            )
        )
    else:
        lines.append("No observations in the current window.")

    lines.extend(
        [
            "",
            "## Alert queue",
            "",
        ]
    )
    alerts = result.get("top_alerts", [])
    if alerts:
        lines.append(
            markdown_table(
                ["Ticker", "Score", "Band", "Next step", "Signals"],
                [
                    [
                        a["ticker"],
                        a["alert_score"],
                        a["alert_band"],
                        a["next_step"],
                        _signals_text(a["signals"]),
                    ]
                    for a in alerts
                ],
            )
        )
    else:
        lines.append("No alerts in the current window.")

    lines.extend(
        [
            "",
            "## How the numbers are calculated",
            "",
            "- The current window covers the window_days calendar days ending on the as-of date; the prior window is the same length immediately before it.",
            ("- Actor labels never supply a sentiment score. Use an independent `sentiment_score` or `metric_value` from -100 to 100."
             if "scored_current" in m else
             "- Each observation score is 100 for bullish, 0 for neutral and -100 for bearish. When a `sentiment_score` or `metric_value` column is present, that number from -100 to 100 is used instead."),
            "- A ticker sentiment index is the mean observation score weighted by `mentions_24h` in the window. Rows without mentions get a weight of 1. When every weight is zero, the plain mean is used.",
            "- The change compares the current index with the prior-window index. New tickers with no prior observations have no delta.",
            "- Alert points come from the bearish index, the drop against the prior window, mention change, rank gain, mixed bullish and bearish observations, and thin coverage. Adjust weights in `alert-config.json`.",
            "- This report is generated locally from the CSV you supply. No data leaves your machine.",
        ]
    )
    return "\n".join(lines) + "\n"


def entity_table(rows: Sequence[Dict[str, object]]) -> str:
    if not rows:
        return "No matching tickers in the current window.\n"
    momentum = _momentum_column(rows)
    return unicode_table(
        ["Ticker", "Label", *momentum, "Index", "Prior", "Delta", "Dir", "Mentions", "Change", "Rank", "Obs"],
        [
            [
                r["ticker"],
                r["label"] or "n/a",
                *([r.get("momentum_signal", "n/a")] if momentum else []),
                signed(r["sentiment_index"]),
                signed(r["prior_sentiment_index"]),
                signed(r["sentiment_delta"]),
                r["direction"] or "n/a",
                number(r["mentions_24h"]),
                signed_pct(r["mention_change_pct"]),
                r["rank"] if r["rank"] is not None else "-",
                r["observations"],
            ]
            for r in rows
        ],
    ) + "\n"


def alert_table(rows: Sequence[Dict[str, object]]) -> str:
    if not rows:
        return "No matching alerts in the current window.\n"
    momentum = _momentum_column(rows)
    return unicode_table(
        ["Ticker", "Score", "Band", *momentum, "Index", "Delta", "Next step", "Signals"],
        [
            [
                r["ticker"],
                r["alert_score"],
                r["alert_band"],
                *([r.get("momentum_signal", "n/a")] if momentum else []),
                signed(r["sentiment_index"]),
                signed(r["sentiment_delta"]),
                r["next_step"],
                _signals_text(r["signals"]),
            ]
            for r in rows
        ],
    ) + "\n"


ENTITY_COLUMNS = [
    "ticker",
    "name",
    "label",
    "latest_signal",
    "sentiment_index",
    "prior_sentiment_index",
    "sentiment_delta",
    "direction",
    "observations",
    "mentions_24h",
    "mention_change_pct",
    "rank",
    "rank_gain",
    "engagement_ratio",
    "sources",
]

ALERT_COLUMNS = [
    "ticker",
    "name",
    "alert_score",
    "alert_band",
    "label",
    "latest_signal",
    "sentiment_index",
    "sentiment_delta",
    "direction",
    "mentions_24h",
    "mention_change_pct",
    "rank",
    "rank_gain",
    "observations",
    "next_step",
    "signals",
]


def rows_csv(rows: Sequence[Dict[str, object]], columns: Sequence[str]) -> str:
    out = io.StringIO()
    if _momentum_column(rows):
        columns = [*columns, "momentum_signal"]
    writer = csv.DictWriter(out, fieldnames=list(columns), extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        flat = dict(row)
        if "signals" in flat and isinstance(flat["signals"], list):
            flat["signals"] = _signals_text(flat["signals"])
        if "sources" in flat and isinstance(flat["sources"], list):
            flat["sources"] = ";".join(str(s) for s in flat["sources"])
        writer.writerow(flat)
    return out.getvalue()


def json_text(value: object) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"
