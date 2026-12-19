"""Unit and CLI tests for the sentimentops starter. Standard library only."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ASSET_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ASSET_ROOT))

from sentimentops import __version__, core, render  # noqa: E402

SAMPLE = ASSET_ROOT / "templates" / "sentiment.csv"
CONFIG = ASSET_ROOT / "templates" / "alert-config.json"
EXAMPLES = ASSET_ROOT / "examples"
AS_OF = date(2026, 12, 16)
HEADER = (
    "id,ticker,name,sentiment_signal,mentions_24h,upvotes_24h,rank,rank_24h_ago,"
    "mention_change_pct,engagement_ratio,source,scraped_at\n"
)


def write_csv(directory: Path, body: str, header: str = HEADER, name: str = "sentiment.csv") -> Path:
    path = directory / name
    path.write_text(header + body, encoding="utf-8")
    return path


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "sentimentops", *args],
        cwd=ASSET_ROOT,
        capture_output=True,
        text=True,
    )


class SampleDataTest(unittest.TestCase):
    def setUp(self):
        self.observations = core.read_observations(SAMPLE, as_of=AS_OF)
        self.config = core.load_config(CONFIG)

    def test_sample_has_twenty_rows_and_six_tickers(self):
        self.assertEqual(len(self.observations), 20)
        self.assertEqual({o.ticker for o in self.observations}, {"AURG", "BRVQ", "CDRA", "HLIO", "KRVA", "MREX"})
        self.assertEqual(sum(1 for o in self.observations if o.captured_at.date() >= date(2026, 12, 10)), 11)
        self.assertEqual(sum(1 for o in self.observations if o.captured_at.date() <= date(2026, 12, 9)), 9)

    def test_metrics_match_hand_calculated_values(self):
        result = core.analyze(self.observations, AS_OF, config=self.config)
        metrics = result["metrics"]
        expected = {
            "observations_total": 20,
            "entities_total": 6,
            "observations_current": 11,
            "observations_prior": 9,
            "tickers_current": 6,
            "weighted_index_overall": 41.64,
            "prior_index_overall": 40.45,
            "overall_delta": 1.19,
            "bullish_tickers": 3,
            "neutral_tickers": 2,
            "bearish_tickers": 1,
            "alerts_high": 1,
            "alerts_medium": 2,
            "alerts_low": 3,
            "average_mentions_current": 167.5,
            "total_mentions_current": 1005.0,
        }
        self.assertEqual(metrics, expected)
        self.assertEqual(result["top_bullish"], {"ticker": "AURG", "sentiment_index": 100.0})
        self.assertEqual(result["top_bearish"], {"ticker": "BRVQ", "sentiment_index": -100.0})
        self.assertEqual(result["top_rising"], {"ticker": "CDRA", "sentiment_delta": 50.0})
        self.assertEqual(result["top_falling"], {"ticker": "BRVQ", "sentiment_delta": -200.0})
        self.assertEqual(result["biggest_mention_surge"], {"ticker": "BRVQ", "mention_change_pct": 200.0})
        self.assertEqual(result["window_days"], 7)
        self.assertEqual(result["alert_rule_version"], "weights-v1")

    def test_overall_index_weights_by_mentions(self):
        # Current window numerator: 71000 across 1705 mentions -> 41.6422... -> 41.64
        current = [o for o in self.observations if date(2026, 12, 10) <= o.captured_at.date() <= AS_OF]
        numerator = sum(o.score * o.mentions for o in current)
        weight = sum(o.mentions for o in current)
        self.assertEqual(numerator, 71000.0)
        self.assertEqual(weight, 1705.0)

    def test_entity_values_match_hand_calculations(self):
        rows = {r["ticker"]: r for r in core.entity_rows(self.observations, AS_OF, config=self.config)}
        expected = {
            "AURG": (100.0, 100.0, 0.0, "flat", "bullish", "bullish", 2, 180.0, 50.0, 2, 1, ["all-stocks"], False),
            "BRVQ": (-100.0, 100.0, -200.0, "falling", "bearish", "bearish", 2, 240.0, 200.0, 1, 5, ["all-stocks"], False),
            "CDRA": (50.0, 0.0, 50.0, "rising", "bullish", "bullish", 2, 90.0, 80.0, 3, 5, ["stocks", "wallstreetbets"], True),
            "HLIO": (0.0, 0.0, 0.0, "flat", "neutral", "neutral", 1, 25.0, 25.0, 8, 0, ["all-stocks"], False),
            "KRVA": (0.0, 0.0, 0.0, "flat", "neutral", "neutral", 2, 50.0, -77.27, 9, 0, ["all-stocks"], False),
            "MREX": (100.0, None, None, "new", "bullish", "bullish", 2, 420.0, 180.0, 2, 13, ["all-stocks"], False),
        }
        for ticker, values in expected.items():
            row = rows[ticker]
            actual = (
                row["sentiment_index"],
                row["prior_sentiment_index"],
                row["sentiment_delta"],
                row["direction"],
                row["label"],
                row["latest_signal"],
                row["observations"],
                row["mentions_24h"],
                row["mention_change_pct"],
                row["rank"],
                row["rank_gain"],
                row["sources"],
                row["mixed_signals"],
            )
            with self.subTest(ticker=ticker):
                self.assertEqual(actual, values)

    def test_cdra_index_math(self):
        # (30 * -100 + 90 * 100) / (30 + 90) = 6000 / 120 = 50
        rows = {r["ticker"]: r for r in core.entity_rows(self.observations, AS_OF, config=self.config)}
        self.assertEqual(rows["CDRA"]["sentiment_index"], 50.0)
        self.assertEqual(rows["CDRA"]["prior_sentiment_index"], 0.0)

    def test_entity_sort_and_label_filter(self):
        scores = core.entity_rows(self.observations, AS_OF, config=self.config, sort="score")
        self.assertEqual([r["ticker"] for r in scores], ["AURG", "MREX", "CDRA", "HLIO", "KRVA", "BRVQ"])
        tickers = core.entity_rows(self.observations, AS_OF, config=self.config, sort="ticker")
        self.assertEqual([r["ticker"] for r in tickers], ["AURG", "BRVQ", "CDRA", "HLIO", "KRVA", "MREX"])
        by_delta = core.entity_rows(self.observations, AS_OF, config=self.config, sort="delta")
        self.assertEqual([r["ticker"] for r in by_delta], ["CDRA", "AURG", "HLIO", "KRVA", "BRVQ", "MREX"])
        by_mentions = core.entity_rows(self.observations, AS_OF, config=self.config, sort="mentions")
        self.assertEqual([r["ticker"] for r in by_mentions], ["MREX", "BRVQ", "AURG", "CDRA", "KRVA", "HLIO"])
        bearish = core.entity_rows(self.observations, AS_OF, config=self.config, label="bearish")
        self.assertEqual([r["ticker"] for r in bearish], ["BRVQ"])
        neutral = core.entity_rows(self.observations, AS_OF, config=self.config, label="neutral")
        self.assertEqual([r["ticker"] for r in neutral], ["HLIO", "KRVA"])

    def test_alert_scores_bands_and_next_steps(self):
        rows = core.alert_rows(self.observations, AS_OF, config=self.config)
        self.assertEqual([r["ticker"] for r in rows], ["BRVQ", "MREX", "CDRA", "HLIO", "KRVA", "AURG"])
        by_ticker = {r["ticker"]: r for r in rows}
        expected = {
            "BRVQ": (100, "high", "Review negative drivers and sources before acting", 4),
            "MREX": (35, "medium", "Verify the positive catalyst while chatter is elevated", 2),
            "CDRA": (30, "medium", "Compare sources and separate headline noise from social chatter", 2),
            "HLIO": (10, "low", "Collect another snapshot before acting", 1),
            "KRVA": (10, "low", "Low chatter: re-check after the next run", 1),
            "AURG": (0, "low", "No action: keep on the watchlist", 0),
        }
        for ticker, (score, band, next_step, signal_count) in expected.items():
            row = by_ticker[ticker]
            with self.subTest(ticker=ticker):
                self.assertEqual(row["alert_score"], score)
                self.assertEqual(row["alert_band"], band)
                self.assertEqual(row["next_step"], next_step)
                self.assertEqual(len(row["signals"]), signal_count)

        brvq = by_ticker["BRVQ"]
        self.assertEqual(
            brvq["signals"],
            [
                {"reason": "sentiment index -100.00 at or below -50", "points": 35.0},
                {"reason": "sentiment fell 200.00 points vs prior window", "points": 30.0},
                {"reason": "mentions up +200.00%", "points": 20.0},
                {"reason": "rank up 5 place(s)", "points": 15.0},
            ],
        )
        self.assertEqual(
            by_ticker["CDRA"]["signals"],
            [
                {"reason": "rank up 5 place(s)", "points": 15.0},
                {"reason": "bullish and bearish observations in window", "points": 15.0},
            ],
        )

    def test_alert_band_filter_keeps_higher_bands(self):
        rows = core.alert_rows(self.observations, AS_OF, config=self.config, min_band="medium")
        self.assertEqual([r["ticker"] for r in rows], ["BRVQ", "MREX", "CDRA"])
        high = core.alert_rows(self.observations, AS_OF, config=self.config, min_band="high")
        self.assertEqual([r["ticker"] for r in high], ["BRVQ"])

    def test_window_days_changes_scope(self):
        # A 1-day window only looks at 2026-12-16 (one MREX row) and 2026-12-15 for the prior day.
        rows = core.entity_rows(self.observations, AS_OF, config=self.config, days=1)
        self.assertEqual([r["ticker"] for r in rows], ["MREX"])
        self.assertEqual(rows[0]["observations"], 1)
        # Prior day 2026-12-15 contains AURG S-011, CDRA S-015, KRVA S-018; MREX has no prior observation.
        self.assertIsNone(rows[0]["prior_sentiment_index"])
        self.assertEqual(rows[0]["direction"], "new")

    def test_committed_examples_are_in_sync(self):
        result = core.analyze(self.observations, AS_OF, config=self.config)
        entities = core.entity_rows(self.observations, AS_OF, config=self.config, sort="score")
        alerts = core.alert_rows(self.observations, AS_OF, config=self.config)
        self.assertEqual((EXAMPLES / "sample-report.md").read_text(encoding="utf-8"), render.analysis_markdown(result, entities))
        self.assertEqual((EXAMPLES / "sample-analysis.json").read_text(encoding="utf-8"), render.json_text(result))
        self.assertEqual((EXAMPLES / "sample-entities.json").read_text(encoding="utf-8"), render.json_text(entities))
        self.assertEqual((EXAMPLES / "sample-alerts.json").read_text(encoding="utf-8"), render.json_text(alerts))


class ValidationTest(unittest.TestCase):
    def assert_validation_error(self, path: Path, fragment: str, as_of: date = AS_OF) -> None:
        with self.assertRaises(core.ValidationError) as ctx:
            core.read_observations(path, as_of=as_of)
        self.assertTrue(
            any(fragment in error for error in ctx.exception.errors),
            f"{fragment!r} not in {ctx.exception.errors}",
        )

    def test_missing_required_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), "", header="id,ticker,mentions_24h,scraped_at\n")
            self.assert_validation_error(path, "missing required column")

    def test_bad_rows_report_every_problem(self):
        body = (
            "A-1,AURG,Aurora,BULLISH,10,1,1,1,0.0,1.0,all-stocks,2026-12-15T10:00:00Z\n"
            "A-1,AURG,Aurora,MAYBE,10,1,1,1,0.0,1.0,all-stocks,2026-12-15T10:00:00Z\n"
            "A-2,,Aurora,BEARISH,-5,1,0,1,0.0,1.0,all-stocks,2026-12-15T10:00:00Z\n"
            "A-3,BRVQ,Brevik,,10,1,1,1,0.0,1.0,all-stocks,2026-12-15T10:00:00Z\n"
            "A-4,BRVQ,Brevik,BULLISH,10,1,1,1,0.0,1.0,all-stocks,2026-12-20T10:00:00Z\n"
            "A-5,BRVQ,Brevik,BULLISH,10,1,1,1,0.0,1.0,all-stocks,not-a-date\n"
            "A-6,BRVQ,Brevik,BULLISH,10,1,1,1,0.0,1.0,all-stocks,2026-12-15T10:00:00Z,extra\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), body)
            with self.assertRaises(core.ValidationError) as ctx:
                core.read_observations(path, as_of=AS_OF)
            errors = ctx.exception.errors
        joined = "\n".join(errors)
        self.assertIn("duplicate id 'A-1'", joined)
        self.assertIn("sentiment_signal must be bullish, neutral or bearish", joined)
        self.assertIn("ticker is empty", joined)
        self.assertIn("needs sentiment_signal or sentiment_score/metric_value", joined)
        self.assertIn("is after as_of 2026-12-16", joined)
        self.assertIn("expected ISO 8601 date or datetime", joined)
        self.assertIn("mentions_24h: expected a number >= 0", joined)
        self.assertIn("rank: expected an integer >= 1", joined)

    def test_score_out_of_range(self):
        header = "id,ticker,sentiment_score,captured_at\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), "S-1,AURG,101,2026-12-15\n", header=header)
            self.assert_validation_error(path, "score must be between -100 and 100")

    def test_missing_file(self):
        with self.assertRaises(core.ValidationError) as ctx:
            core.read_observations(Path("/nonexistent/sentiment.csv"), as_of=AS_OF)
        self.assertIn("cannot read", ctx.exception.errors[0])

    def test_config_rejects_unknown_keys_and_bad_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_key = Path(tmp) / "bad-key.json"
            bad_key.write_text(json.dumps({"weights": {"typo": 10}}), encoding="utf-8")
            with self.assertRaises(core.ValidationError) as ctx:
                core.load_config(bad_key)
            self.assertIn("unknown weights key(s): typo", ctx.exception.errors[0])

            negative = Path(tmp) / "negative.json"
            negative.write_text(json.dumps({"weights": {"bearish": -1}}), encoding="utf-8")
            with self.assertRaises(core.ValidationError) as ctx:
                core.load_config(negative)
            self.assertIn("must be >= 0", ctx.exception.errors[0])

            non_numeric = Path(tmp) / "nan.json"
            non_numeric.write_text("{\"thresholds\": {\"bearish\": \"low\"}}", encoding="utf-8")
            with self.assertRaises(core.ValidationError) as ctx:
                core.load_config(non_numeric)
            self.assertIn("must be a finite number", ctx.exception.errors[0])

            not_object = Path(tmp) / "list.json"
            not_object.write_text("[]", encoding="utf-8")
            with self.assertRaises(core.ValidationError):
                core.load_config(not_object)

    def test_days_must_be_positive(self):
        observations = core.read_observations(SAMPLE, as_of=AS_OF)
        with self.assertRaises(core.ValidationError) as ctx:
            core.entity_rows(observations, AS_OF, days=0)
        self.assertIn("days: must be >= 1", ctx.exception.errors[0])


class ActorExportTest(unittest.TestCase):
    actor = ASSET_ROOT / "tests" / "fixtures" / "actor.csv"

    def test_all_five_actor_labels_describe_momentum_only(self):
        observations = core.read_observations(self.actor, as_of=AS_OF)
        self.assertTrue(all(o.score is None and not o.signal for o in observations))
        entities = core.entity_rows(observations, AS_OF)
        self.assertEqual([e["momentum_signal"] for e in entities], [
            "STRONG_BULLISH", "BULLISH", "NEUTRAL", "BEARISH", "STRONG_BEARISH",
        ])
        for e in entities:
            for field in ("sentiment_index", "prior_sentiment_index", "sentiment_delta",
                          "direction", "label", "latest_signal"):
                self.assertIsNone(e[field], (e["ticker"], field))
            self.assertFalse(e["mixed_signals"])
        self.assertEqual(core.entity_rows(observations, AS_OF, label="neutral"), [])
        # AURG changed feeds. Keep the actor's 24h change, without comparing across feeds.
        self.assertIsNone(entities[0]["mentions_prior"])
        self.assertIsNone(entities[0]["rank_prior"])
        self.assertEqual(entities[0]["mention_change_pct"], 300)
        self.assertEqual(entities[0]["rank_gain"], 7)
        result = core.analyze(observations, AS_OF)
        for key in ("top_bullish", "top_bearish", "top_rising", "top_falling"):
            self.assertIsNone(result[key])
        for key in ("weighted_index_overall", "prior_index_overall", "overall_delta"):
            self.assertIsNone(result["metrics"][key])
        for key in ("bullish_tickers", "neutral_tickers", "bearish_tickers", "scored_current", "scored_prior"):
            self.assertEqual(result["metrics"][key], 0)
        self.assertEqual(result["metrics"]["total_mentions_current"], 185)
        alerts = result["top_alerts"]
        self.assertEqual(alerts[0]["alert_score"], 45)  # surge + rank + coverage
        self.assertNotIn("positive", alerts[0]["next_step"])
        self.assertEqual({a["ticker"]: a["alert_score"] for a in alerts}["KRVA"], 20)

    def test_independent_scores_exclude_unscored_weights_and_actor_labels(self):
        header = "ticker,scraped_at,sentiment_signal,rank_change,mentions_24h,sentiment_score\n"
        body = (
            "AURG,2026-12-07,BEARISH,0,10,20\n"
            "AURG,2026-12-13,BULLISH,0,10,-40\n"
            "AURG,2026-12-14,BEARISH,-2,900,\n"
            "AURG,2026-12-15,BULLISH,0,30,-60\n"
            "BRVQ,2026-12-15,NEUTRAL,0,100,\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            observations = core.read_observations(write_csv(Path(tmp), body, header), AS_OF)
        scored, unscored = core.entity_rows(observations, AS_OF)
        self.assertEqual(scored["sentiment_index"], -55)
        self.assertEqual(scored["sentiment_delta"], -75)
        self.assertEqual(scored["latest_signal"], "bearish")
        self.assertEqual(scored["momentum_signal"], "BULLISH")
        self.assertFalse(scored["mixed_signals"])
        self.assertIsNone(unscored["sentiment_index"])
        metrics = core.analyze(observations, AS_OF)["metrics"]
        self.assertEqual(metrics["weighted_index_overall"], -55)
        self.assertEqual(metrics["scored_current"], 2)
        self.assertEqual(metrics["total_mentions_current"], 130)

    def test_actor_rejects_unknown_signals_and_invalid_independent_scores(self):
        header = "ticker,scraped_at,sentiment_signal,mentions_24h_ago,metric_value\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), "AURG,2026-12-15,MAYBE,1,\nBRVQ,2026-12-15,BULLISH,1,nan\n", header)
            with self.assertRaises(core.ValidationError) as ctx:
                core.read_observations(path, AS_OF)
        self.assertIn("MAYBE", ctx.exception.errors[0])
        self.assertIn("finite number", ctx.exception.errors[1])

    def test_actor_zero_prior_rank_does_not_create_a_rank_change(self):
        header = "ticker,scraped_at,sentiment_signal,mentions_24h_ago,rank,rank_24h_ago\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), "AURG,2026-12-15,NEUTRAL,0,9,0\n", header)
            row, = core.entity_rows(core.read_observations(path, AS_OF), AS_OF)
        self.assertIsNone(row["rank_gain"])
        self.assertIsNone(row["label"])

    def test_actor_cli_formats_keep_momentum_separate(self):
        args = (str(self.actor), "--as-of", AS_OF.isoformat())
        self.assertIn("0 rows have a separate sentiment score", run_cli("validate", *args).stdout)
        report = run_cli("analyze", *args).stdout
        self.assertIn("Actor momentum", report)
        self.assertIn("Weighted sentiment index (current) | n/a", report)
        for command in ("entities", "alerts"):
            table = run_cli(command, *args).stdout
            self.assertIn("Momentum", table)
            self.assertNotIn("None", table)
            rows = json.loads(run_cli(command, *args, "--format", "json").stdout)
            self.assertIsNone(rows[0]["latest_signal"])
            self.assertEqual(rows[0]["momentum_signal"], "STRONG_BULLISH")
            exported = run_cli(command, *args, "--format", "csv")
            first = next(csv.DictReader(exported.stdout.splitlines()))
            self.assertEqual(first["sentiment_index"], "")
            self.assertEqual(first["momentum_signal"], "STRONG_BULLISH")


class SchemaVariantsTest(unittest.TestCase):
    def test_weekly_scores_and_counts_are_already_aggregated(self):
        end = date(2026, 9, 14)
        path = ASSET_ROOT / "tests" / "fixtures" / "weekly.csv"
        observations = core.read_observations(path, end)
        aurg, brvq = core.entity_rows(observations, end)
        self.assertEqual((aurg["prior_sentiment_index"], aurg["sentiment_index"]), (-12.5, 17.5))
        self.assertEqual((aurg["mentions_prior"], aurg["mentions_24h"], aurg["mention_change_pct"]), (40, 60, 50))
        self.assertEqual(brvq["mention_change_pct"], 100)
        metrics = core.analyze(observations, end)["metrics"]
        self.assertEqual(metrics["total_mentions_current"], 100)
        self.assertEqual(metrics["weighted_index_overall"], 6.5)

    def test_single_article_weights_do_not_become_window_totals(self):
        header = "ticker,captured_at,sentiment_score,mentions\n"
        body = "AURG,2026-12-05,10,1\nAURG,2026-12-14,50,1\nAURG,2026-12-15,-20,1\n"
        with tempfile.TemporaryDirectory() as tmp:
            observations = core.read_observations(write_csv(Path(tmp), body, header), AS_OF)
        row, = core.entity_rows(observations, AS_OF)
        self.assertEqual(row["sentiment_index"], 15)
        self.assertEqual(row["observations"], 2)
        self.assertEqual((row["mentions_prior"], row["mentions_24h"], row["mention_change_pct"]), (1, 1, 0))
        self.assertEqual(core.analyze(observations, AS_OF)["metrics"]["total_mentions_current"], 1)

    def test_paid_pack_observation_schema_is_accepted(self):
        # The paid pack uses id, entity_name, metric_value, currency, captured_at.
        header = "id,entity_name,metric_value,currency,captured_at\n"
        body = (
            "P-1,AURG,80,USD,2026-12-05\n"
            "P-2,AURG,60,USD,2026-12-12\n"
            "P-3,BRVQ,-40,USD,2026-12-05\n"
            "P-4,BRVQ,-90,USD,2026-12-14\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), body, header=header, name="pack.csv")
            observations = core.read_observations(path, as_of=AS_OF)
        self.assertEqual(len(observations), 4)
        self.assertEqual(observations[0].ticker, "AURG")
        self.assertEqual(observations[0].name, "AURG")
        self.assertEqual(observations[0].score, 80.0)
        rows = {r["ticker"]: r for r in core.entity_rows(observations, AS_OF, config=core.load_config())}
        # Each ticker has one observation per window, so no weighting is applied.
        self.assertEqual(rows["AURG"]["sentiment_index"], 60.0)
        self.assertEqual(rows["AURG"]["prior_sentiment_index"], 80.0)
        self.assertEqual(rows["AURG"]["sentiment_delta"], -20.0)
        self.assertEqual(rows["AURG"]["direction"], "falling")
        self.assertEqual(rows["AURG"]["label"], "bullish")
        self.assertEqual(rows["BRVQ"]["sentiment_index"], -90.0)
        self.assertEqual(rows["BRVQ"]["prior_sentiment_index"], -40.0)
        self.assertEqual(rows["BRVQ"]["sentiment_delta"], -50.0)
        self.assertEqual(rows["BRVQ"]["label"], "bearish")
        # Score-only rows derive their signal from the configured thresholds.
        self.assertEqual(rows["AURG"]["latest_signal"], "bullish")
        self.assertEqual(rows["BRVQ"]["latest_signal"], "bearish")

    def test_zero_mentions_fall_back_to_unweighted_mean(self):
        header = "ticker,sentiment_signal,mentions_24h,scraped_at\n"
        body = "AURG,BULLISH,0,2026-12-14\nAURG,BEARISH,0,2026-12-15\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), body, header=header)
            observations = core.read_observations(path, as_of=AS_OF)
        rows = core.entity_rows(observations, AS_OF, config=core.load_config())
        self.assertEqual(rows[0]["sentiment_index"], 0.0)

    def test_mention_change_and_rank_gain_fallbacks(self):
        header = "ticker,sentiment_signal,mentions_24h,rank,scraped_at\n"
        body = (
            "AURG,BULLISH,100,4,2026-12-05\n"
            "AURG,BULLISH,150,2,2026-12-14\n"
            "BRVQ,NEUTRAL,0,5,2026-12-05\n"
            "BRVQ,NEUTRAL,20,5,2026-12-14\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), body, header=header)
            observations = core.read_observations(path, as_of=AS_OF)
        rows = {r["ticker"]: r for r in core.entity_rows(observations, AS_OF, config=core.load_config())}
        self.assertEqual(rows["AURG"]["mention_change_pct"], 50.0)
        self.assertEqual(rows["AURG"]["rank_gain"], 2)
        self.assertIsNone(rows["BRVQ"]["mention_change_pct"])
        self.assertEqual(rows["BRVQ"]["rank_gain"], 0)

    def test_timezone_timestamps_use_utc_date(self):
        header = "ticker,sentiment_signal,scraped_at\n"
        # 2026-12-09 23:30 at UTC-5 is 2026-12-10 04:30 UTC, inside the current window.
        body = "AURG,BULLISH,2026-12-09T23:30:00-05:00\nAURG,BEARISH,2026-12-03T12:00:00+02:00\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), body, header=header)
            observations = core.read_observations(path, as_of=AS_OF)
        rows = core.entity_rows(observations, AS_OF, config=core.load_config())
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["observations"], 1)
        self.assertEqual(rows[0]["sentiment_index"], 100.0)
        self.assertEqual(rows[0]["prior_sentiment_index"], -100.0)

    def test_observations_outside_windows_are_ignored_in_metrics(self):
        header = "ticker,sentiment_signal,mentions_24h,scraped_at\n"
        body = "AURG,BULLISH,10,2026-11-01\nAURG,BEARISH,10,2026-12-15\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), body, header=header)
            observations = core.read_observations(path, as_of=AS_OF)
        result = core.analyze(observations, AS_OF, config=core.load_config())
        self.assertEqual(result["metrics"]["observations_total"], 2)
        self.assertEqual(result["metrics"]["observations_current"], 1)
        self.assertEqual(result["metrics"]["observations_prior"], 0)
        self.assertEqual(result["metrics"]["weighted_index_overall"], -100.0)
        self.assertIsNone(result["metrics"]["prior_index_overall"])

    def test_config_override_changes_scoring(self):
        config = core.load_config()
        config["weights"]["rank_climb"] = 50
        config["bands"]["high"] = 80
        observations = core.read_observations(SAMPLE, as_of=AS_OF)
        rows = {r["ticker"]: r for r in core.alert_rows(observations, AS_OF, config=config)}
        # CDRA: rank_climb 50 + mixed_signals 15 = 65 -> medium (high band is 80).
        self.assertEqual(rows["CDRA"]["alert_score"], 65)
        self.assertEqual(rows["CDRA"]["alert_band"], "medium")
        # MREX: mention_surge 20 + rank_climb 50 = 70 -> medium.
        self.assertEqual(rows["MREX"]["alert_score"], 70)
        self.assertEqual(rows["MREX"]["alert_band"], "medium")


class CliTest(unittest.TestCase):
    def test_version(self):
        result = run_cli("--version")
        self.assertEqual(result.returncode, 0)
        self.assertIn(f"sentimentops {__version__}", result.stdout)

    def test_validate_reports_counts(self):
        result = run_cli("validate", str(SAMPLE), "--as-of", "2026-12-16")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: 20 observations (6 tickers) validated as of 2026-12-16")

    def test_analyze_json_matches_committed_example(self):
        result = run_cli("analyze", str(SAMPLE), "--as-of", "2026-12-16", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (EXAMPLES / "sample-analysis.json").read_text(encoding="utf-8"))
        parsed = json.loads(result.stdout)
        self.assertEqual(parsed["metrics"]["weighted_index_overall"], 41.64)

    def test_analyze_markdown_matches_committed_example(self):
        result = run_cli("analyze", str(SAMPLE), "--as-of", "2026-12-16")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (EXAMPLES / "sample-report.md").read_text(encoding="utf-8"))
        self.assertIn("| BRVQ | 100 | high | Review negative drivers and sources before acting |", result.stdout)

    def test_entities_table_json_and_csv(self):
        table = run_cli("entities", str(SAMPLE), "--as-of", "2026-12-16", "--sort", "delta")
        self.assertEqual(table.returncode, 0, table.stderr)
        self.assertIn("CDRA", table.stdout)
        self.assertLess(table.stdout.index("CDRA"), table.stdout.index("BRVQ"))

        as_json = run_cli("entities", str(SAMPLE), "--as-of", "2026-12-16", "--format", "json")
        self.assertEqual(as_json.returncode, 0, as_json.stderr)
        self.assertEqual(as_json.stdout, (EXAMPLES / "sample-entities.json").read_text(encoding="utf-8"))

        as_csv = run_cli("entities", str(SAMPLE), "--as-of", "2026-12-16", "--format", "csv")
        self.assertEqual(as_csv.returncode, 0, as_csv.stderr)
        rows = list(csv.DictReader(as_csv.stdout.splitlines()))
        self.assertEqual(len(rows), 6)
        self.assertEqual(
            list(rows[0].keys()),
            [
                "ticker", "name", "label", "latest_signal", "sentiment_index", "prior_sentiment_index",
                "sentiment_delta", "direction", "observations", "mentions_24h", "mention_change_pct",
                "rank", "rank_gain", "engagement_ratio", "sources",
            ],
        )
        self.assertEqual(rows[0]["sources"], "all-stocks")

    def test_alerts_json_csv_and_band_filter(self):
        as_json = run_cli("alerts", str(SAMPLE), "--as-of", "2026-12-16", "--format", "json")
        self.assertEqual(as_json.returncode, 0, as_json.stderr)
        self.assertEqual(as_json.stdout, (EXAMPLES / "sample-alerts.json").read_text(encoding="utf-8"))

        table = run_cli("alerts", str(SAMPLE), "--as-of", "2026-12-16", "--band", "medium")
        self.assertEqual(table.returncode, 0, table.stderr)
        self.assertIn("BRVQ", table.stdout)
        self.assertIn("MREX", table.stdout)
        self.assertIn("CDRA", table.stdout)
        self.assertNotIn("AURG", table.stdout)

        as_csv = run_cli("alerts", str(SAMPLE), "--as-of", "2026-12-16", "--format", "csv")
        self.assertEqual(as_csv.returncode, 0, as_csv.stderr)
        rows = list(csv.DictReader(as_csv.stdout.splitlines()))
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows[0]["ticker"], "BRVQ")
        self.assertIn("sentiment fell 200.00 points vs prior window (+30)", rows[0]["signals"])

    def test_invalid_csv_exits_two_with_error_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), "S-1,AURG,Aurora,MAYBE,10,1,1,1,0.0,1.0,all-stocks,2026-12-15T10:00:00Z\n")
            result = run_cli("validate", str(path), "--as-of", "2026-12-16")
        self.assertEqual(result.returncode, 2)
        self.assertIn("error:", result.stderr)
        self.assertIn("sentiment_signal must be bullish", result.stderr)

    def test_invalid_as_of_and_days_exit_two(self):
        bad_date = run_cli("validate", str(SAMPLE), "--as-of", "16-12-2026")
        self.assertEqual(bad_date.returncode, 2)
        self.assertIn("--as-of: expected YYYY-MM-DD", bad_date.stderr)
        bad_days = run_cli("analyze", str(SAMPLE), "--as-of", "2026-12-16", "--days", "0")
        self.assertEqual(bad_days.returncode, 2)
        self.assertIn("days: must be >= 1", bad_days.stderr)

    def test_scaffold_copies_templates_and_guards_existing_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "workspace"
            first = run_cli("scaffold", str(target))
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(sorted(p.name for p in target.iterdir()), ["README.md", "alert-config.json", "sentiment.csv"])
            self.assertEqual((target / "sentiment.csv").read_text(encoding="utf-8"), SAMPLE.read_text(encoding="utf-8"))

            again = run_cli("scaffold", str(target))
            self.assertEqual(again.returncode, 2)
            self.assertIn("already exists", again.stderr)

            (target / "sentiment.csv").write_text("replaced", encoding="utf-8")
            forced = run_cli("scaffold", str(target), "--force")
            self.assertEqual(forced.returncode, 0, forced.stderr)
            self.assertEqual((target / "sentiment.csv").read_text(encoding="utf-8"), SAMPLE.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
