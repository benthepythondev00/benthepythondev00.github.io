# Stock sentiment report (2026-12-16)

Window: the 7 days ending 2026-12-16 compared with the 7 days before it.

## Summary

| Metric | Value |
| --- | --- |
| Tickers tracked | 6 |
| Observations (all / current / prior) | 20 / 11 / 9 |
| Weighted sentiment index (current) | +41.64 |
| Weighted sentiment index (prior) | +40.45 |
| Index change | +1.19 |
| Bullish tickers | 3 |
| Neutral tickers | 2 |
| Bearish tickers | 1 |
| Alerts (high / medium / low) | 1 / 2 / 3 |
| Average mentions (latest snapshot) | 167.50 |
| Total mentions (latest snapshot) | 1,005 |

## Highlights

| Highlight | Ticker | Value |
| --- | --- | --- |
| Top bullish | AURG | +100.00 |
| Top bearish | BRVQ | -100.00 |
| Top rising | CDRA | +50.00 |
| Top falling | BRVQ | -200.00 |
| Biggest mention surge | BRVQ | +200.00% |

## Tickers in the current window

| Ticker | Name | Index | Prior | Delta | Direction | Label | Mentions | Change | Rank | Obs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AURG | Aurora Grid Labs | +100.00 | +100.00 | 0.00 | flat | bullish | 180 | +50.00% | 2 | 2 |
| MREX | Mirex Labs | +100.00 | n/a | n/a | new | bullish | 420 | +180.00% | 2 | 2 |
| CDRA | Cedara Robotics | +50.00 | 0.00 | +50.00 | rising | bullish | 90 | +80.00% | 3 | 2 |
| HLIO | Helio Materials | 0.00 | 0.00 | 0.00 | flat | neutral | 25 | +25.00% | 8 | 1 |
| KRVA | Korva Energy | 0.00 | 0.00 | 0.00 | flat | neutral | 50 | -77.27% | 9 | 2 |
| BRVQ | Brevik Instruments | -100.00 | +100.00 | -200.00 | falling | bearish | 240 | +200.00% | 1 | 2 |

## Alert queue

| Ticker | Score | Band | Next step | Signals |
| --- | --- | --- | --- | --- |
| BRVQ | 100 | high | Review negative drivers and sources before acting | sentiment index -100.00 at or below -50 (+35); sentiment fell 200.00 points vs prior window (+30); mentions up +200.00% (+20); rank up 5 place(s) (+15) |
| MREX | 35 | medium | Verify the positive catalyst while chatter is elevated | mentions up +180.00% (+20); rank up 13 place(s) (+15) |
| CDRA | 30 | medium | Compare sources and separate headline noise from social chatter | rank up 5 place(s) (+15); bullish and bearish observations in window (+15) |
| HLIO | 10 | low | Collect another snapshot before acting | only 1 observation(s) in window (+10) |
| KRVA | 10 | low | Low chatter: re-check after the next run | mentions down -77.27% (+10) |
| AURG | 0 | low | No action: keep on the watchlist | no alert signals |

## How the numbers are calculated

- The current window covers the window_days calendar days ending on the as-of date; the prior window is the same length immediately before it.
- Each observation score is 100 for bullish, 0 for neutral and -100 for bearish. When a `sentiment_score` or `metric_value` column is present, that number from -100 to 100 is used instead.
- A ticker sentiment index is the mean observation score weighted by `mentions_24h` in the window. Rows without mentions get a weight of 1. When every weight is zero, the plain mean is used.
- The change compares the current index with the prior-window index. New tickers with no prior observations have no delta.
- Alert points come from the bearish index, the drop against the prior window, mention change, rank gain, mixed bullish and bearish observations, and thin coverage. Adjust weights in `alert-config.json`.
- This report is generated locally from the CSV you supply. No data leaves your machine.
