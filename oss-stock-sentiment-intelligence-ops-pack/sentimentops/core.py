"""Core parsing, validation, sentiment index and alert scoring for sentimentops."""

from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

TICKER_COLUMNS = ("ticker", "entity_name")
TIMESTAMP_COLUMNS = ("scraped_at", "captured_at")
SCORE_COLUMNS = ("sentiment_score", "metric_value")
MENTIONS_COLUMNS = ("mentions_24h", "mentions")
SIGNAL_VALUES = ("bullish", "neutral", "bearish")
MOMENTUM_VALUES = SIGNAL_VALUES + ("strong_bullish", "strong_bearish")
SIGNAL_SCORES = {"bullish": 100.0, "neutral": 0.0, "bearish": -100.0}

DEFAULT_CONFIG = {
    "weights": {
        "bearish_extreme": 35,
        "bearish": 20,
        "sentiment_drop": 30,
        "mention_surge": 20,
        "rank_climb": 15,
        "mixed_signals": 15,
        "mention_drop": 10,
        "low_coverage": 10,
    },
    "thresholds": {
        "bearish_extreme": -50,
        "bearish": -25,
        "bullish": 25,
        "flat_band": 5,
        "drop_points": 20,
        "surge_pct": 100,
        "drop_pct": -50,
        "rank_climb": 5,
        "min_observations": 2,
    },
    "bands": {
        "high": 60,
        "medium": 30,
    },
}


class ValidationError(ValueError):
    """Raised when an observation file or config does not match the sentimentops schema."""

    def __init__(self, errors: List[str]):
        self.errors = errors
        super().__init__("; ".join(errors))


@dataclass(frozen=True)
class Observation:
    observation_id: str
    ticker: str
    name: str
    source: str
    captured_at: datetime
    signal: str
    score: Optional[float]
    mentions: Optional[float]
    rank: Optional[int]
    rank_24h_ago: Optional[int]
    mention_change_pct: Optional[float]
    engagement_ratio: Optional[float]
    row_number: int
    momentum_signal: Optional[str] = None


def _parse_timestamp(value: str, field: str, errors: List[str]) -> Optional[datetime]:
    text = (value or "").strip()
    if not text:
        errors.append(f"{field}: empty timestamp")
        return None
    normalized = text[:-1] + "+00:00" if text.endswith("Z") else text
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        errors.append(f"{field}: expected ISO 8601 date or datetime, got {value!r}")
        return None
    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)
    return parsed


def _parse_float(value: str, field: str, errors: List[str], *, minimum: Optional[float] = None) -> Optional[float]:
    try:
        number = float(value)
    except ValueError:
        errors.append(f"{field}: expected a number, got {value!r}")
        return None
    if not math.isfinite(number):
        errors.append(f"{field}: expected a finite number, got {value!r}")
        return None
    if minimum is not None and number < minimum:
        errors.append(f"{field}: expected a number >= {minimum:g}, got {value!r}")
        return None
    return number


def _parse_int(value: str, field: str, errors: List[str], *, minimum: int = 1) -> Optional[int]:
    try:
        number = int(value)
    except ValueError:
        errors.append(f"{field}: expected a whole number, got {value!r}")
        return None
    if number < minimum:
        errors.append(f"{field}: expected an integer >= {minimum}, got {value!r}")
        return None
    return number


def _optional(value: Optional[str]) -> str:
    return (value or "").strip()


def _first(row: Dict[str, str], columns: Sequence[str]) -> str:
    for column in columns:
        value = row.get(column, "")
        if value:
            return value
    return ""


def read_observations(path: Path, as_of: Optional[date] = None) -> List[Observation]:
    errors: List[str] = []
    try:
        handle = path.open(newline="", encoding="utf-8-sig")
    except OSError as exc:
        raise ValidationError([f"file: cannot read {path}: {exc}"]) from exc

    with handle:
        reader = csv.DictReader(handle)
        headers = [h.strip() for h in (reader.fieldnames or [])]
        missing = []
        if not any(c in headers for c in TICKER_COLUMNS):
            missing.append("ticker (or entity_name)")
        if not any(c in headers for c in TIMESTAMP_COLUMNS):
            missing.append("scraped_at (or captured_at)")
        if not any(c in headers for c in ("sentiment_signal",) + SCORE_COLUMNS):
            missing.append("sentiment_signal (or sentiment_score / metric_value)")
        if missing:
            raise ValidationError([f"header: missing required column(s): {', '.join(missing)}"])

        # The actor derives even its ordinary BULLISH/NEUTRAL/BEARISH labels
        # from activity. Identify the export by schema, never by label strength.
        actor_export = {"ticker", "scraped_at", "sentiment_signal"}.issubset(headers) and (
            "mentions_24h_ago" in headers or "rank_change" in headers
        )
        valid_signals = MOMENTUM_VALUES if actor_export else SIGNAL_VALUES
        rows: List[Observation] = []
        seen_ids: Dict[str, int] = {}
        for line_no, raw in enumerate(reader, start=2):
            errors_before = len(errors)
            row = {key.strip(): _optional(value) for key, value in raw.items() if key is not None}
            prefix = f"row {line_no}"

            observation_id = row.get("id", "")
            if observation_id:
                if observation_id in seen_ids:
                    errors.append(
                        f"{prefix}: duplicate id {observation_id!r} (first on row {seen_ids[observation_id]})"
                    )
                else:
                    seen_ids[observation_id] = line_no

            ticker_raw = _first(row, TICKER_COLUMNS)
            if not ticker_raw:
                errors.append(f"{prefix}: ticker is empty")
                ticker = ""
            else:
                ticker = ticker_raw.upper()

            captured_at = _parse_timestamp(_first(row, TIMESTAMP_COLUMNS), f"{prefix} captured_at", errors)
            if captured_at is not None and as_of is not None and captured_at.date() > as_of:
                errors.append(
                    f"{prefix}: captured_at {captured_at.date().isoformat()} is after as_of {as_of.isoformat()}"
                )

            signal_raw = row.get("sentiment_signal", "").lower()
            if signal_raw and signal_raw not in valid_signals:
                allowed = ", ".join(valid_signals[:-1]) + " or " + valid_signals[-1]
                hint = " Keep the full actor export for momentum labels." if signal_raw in MOMENTUM_VALUES else ""
                errors.append(f"{prefix}: sentiment_signal must be {allowed}, got {row['sentiment_signal']!r}.{hint}")

            score_raw = _first(row, SCORE_COLUMNS)
            score: Optional[float] = None
            if score_raw:
                score = _parse_float(score_raw, f"{prefix} score", errors)
                if score is not None and not (-100.0 <= score <= 100.0):
                    errors.append(f"{prefix}: score must be between -100 and 100, got {score_raw!r}")
                    score = None
            elif not signal_raw:
                errors.append(f"{prefix}: needs sentiment_signal or sentiment_score/metric_value")
            elif not actor_export and signal_raw in SIGNAL_SCORES:
                score = SIGNAL_SCORES[signal_raw]

            mentions_raw = _first(row, MENTIONS_COLUMNS)
            mentions = _parse_float(mentions_raw, f"{prefix} mentions_24h", errors, minimum=0.0) if mentions_raw else None

            rank = _parse_int(row["rank"], f"{prefix} rank", errors, minimum=1) if row.get("rank") else None
            rank_24h_ago = (
                _parse_int(row["rank_24h_ago"], f"{prefix} rank_24h_ago", errors, minimum=1)
                if row.get("rank_24h_ago") and not (actor_export and row["rank_24h_ago"] == "0")
                else None
            )
            mention_change_pct = (
                _parse_float(row["mention_change_pct"], f"{prefix} mention_change_pct", errors)
                if row.get("mention_change_pct")
                else None
            )
            engagement_ratio = (
                _parse_float(row["engagement_ratio"], f"{prefix} engagement_ratio", errors, minimum=0.0)
                if row.get("engagement_ratio")
                else None
            )

            if len(errors) > errors_before:
                # Keep parsing so the caller gets every problem in one run, but skip the broken row.
                continue

            name = row.get("name", "") or row.get("entity_name", "") or ticker
            rows.append(
                Observation(
                    observation_id=observation_id,
                    ticker=ticker,
                    name=name,
                    source=row.get("source", ""),
                    captured_at=captured_at if captured_at is not None else datetime.min,
                    signal="" if actor_export else signal_raw,
                    momentum_signal=signal_raw.upper() if actor_export and signal_raw else None,
                    score=score,
                    mentions=mentions,
                    rank=rank,
                    rank_24h_ago=rank_24h_ago,
                    mention_change_pct=mention_change_pct,
                    engagement_ratio=engagement_ratio,
                    row_number=line_no,
                )
            )

    if errors:
        raise ValidationError(errors)
    return rows


def load_config(path: Optional[Path] = None) -> Dict[str, Dict[str, float]]:
    config = {
        section: {key: float(value) for key, value in values.items()}
        for section, values in DEFAULT_CONFIG.items()
    }
    if path is None:
        return config
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValidationError([f"config: cannot read {path}: {exc}"]) from exc
    if not isinstance(raw, dict):
        raise ValidationError(["config: top-level value must be an object"])
    for section, defaults in config.items():
        if section not in raw:
            continue
        supplied = raw[section]
        if not isinstance(supplied, dict):
            raise ValidationError([f"config: {section} must be an object"])
        unknown = sorted(set(supplied) - set(defaults))
        if unknown:
            raise ValidationError([f"config: unknown {section} key(s): {', '.join(unknown)}"])
        for key, value in supplied.items():
            if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
                raise ValidationError([f"config: {section}.{key} must be a finite number"])
            if section in ("weights", "bands") and value < 0:
                raise ValidationError([f"config: {section}.{key} must be >= 0"])
            defaults[key] = float(value)
    return config


def window_bounds(as_of: date, days: int) -> Tuple[date, date, date, date]:
    if days < 1:
        raise ValidationError(["days: must be >= 1"])
    current_start = as_of - timedelta(days=days - 1)
    prior_end = current_start - timedelta(days=1)
    prior_start = prior_end - timedelta(days=days - 1)
    return current_start, as_of, prior_start, prior_end


def _weighted_index(rows: Sequence[Observation]) -> Optional[float]:
    rows = [row for row in rows if row.score is not None]
    if not rows:
        return None
    total_weight = 0.0
    total = 0.0
    for row in rows:
        weight = row.mentions if row.mentions is not None else 1.0
        total_weight += weight
        total += weight * row.score
    if total_weight <= 0:
        return round(sum(row.score for row in rows) / len(rows), 2)
    return round(total / total_weight, 2)


def _effective_signal(observation: Observation, thresholds: Dict[str, float]) -> Optional[str]:
    if observation.signal:
        return observation.signal
    if observation.score is None:
        return None
    if observation.score >= thresholds["bullish"]:
        return "bullish"
    if observation.score <= thresholds["bearish"]:
        return "bearish"
    return "neutral"


def _latest(rows: Sequence[Observation]) -> Optional[Observation]:
    if not rows:
        return None
    return max(rows, key=lambda o: (o.captured_at, o.row_number))


def entity_rows(
    observations: Sequence[Observation],
    as_of: date,
    *,
    config: Optional[Dict[str, Dict[str, float]]] = None,
    days: int = 7,
    sort: str = "score",
    label: Optional[str] = None,
) -> List[Dict[str, object]]:
    if config is None:
        config = load_config()
    thresholds = config["thresholds"]
    current_start, current_end, prior_start, prior_end = window_bounds(as_of, days)

    grouped: Dict[str, List[Observation]] = {}
    for observation in observations:
        grouped.setdefault(observation.ticker, []).append(observation)

    out: List[Dict[str, object]] = []
    for ticker in sorted(grouped):
        rows = grouped[ticker]
        current = [o for o in rows if current_start <= o.captured_at.date() <= current_end]
        if not current:
            continue
        prior = [o for o in rows if prior_start <= o.captured_at.date() <= prior_end]

        index = _weighted_index(current)
        prior_index = _weighted_index(prior)
        delta = round(index - prior_index, 2) if index is not None and prior_index is not None else None
        if index is None:
            direction = None
        elif delta is None:
            direction = "new"
        elif delta >= thresholds["flat_band"]:
            direction = "rising"
        elif delta <= -thresholds["flat_band"]:
            direction = "falling"
        else:
            direction = "flat"

        if index is None:
            sentiment_label = None
        elif index >= thresholds["bullish"]:
            sentiment_label = "bullish"
        elif index <= thresholds["bearish"]:
            sentiment_label = "bearish"
        else:
            sentiment_label = "neutral"

        latest = _latest(current)
        assert latest is not None
        # The same ticker can appear in different actor feeds in each window.
        # Only compare snapshots from the same feed for mentions and rank.
        if latest.momentum_signal:
            prior = [o for o in prior if o.source == latest.source and o.momentum_signal]
        latest_prior = _latest(prior)

        mentions = latest.mentions
        mentions_prior = latest_prior.mentions if latest_prior is not None else None
        mention_change_pct = latest.mention_change_pct
        if mention_change_pct is None and mentions is not None and mentions_prior not in (None, 0):
            mention_change_pct = round((mentions - mentions_prior) / mentions_prior * 100.0, 2)

        rank = latest.rank
        rank_prior = latest_prior.rank if latest_prior is not None else None
        rank_gain: Optional[int] = None
        if rank is not None and latest.rank_24h_ago is not None:
            rank_gain = latest.rank_24h_ago - rank
        elif rank is not None and rank_prior is not None:
            rank_gain = rank_prior - rank

        current_signals = {_effective_signal(o, thresholds) for o in current}
        mixed_signals = "bullish" in current_signals and "bearish" in current_signals
        sources = sorted({o.source for o in current if o.source})
        name = latest.name or next((o.name for o in rows if o.name), ticker)

        out.append(
            {
                "ticker": latest.ticker,
                "name": name,
                "sentiment_index": index,
                "prior_sentiment_index": prior_index,
                "sentiment_delta": delta,
                "direction": direction,
                "label": sentiment_label,
                "latest_signal": _effective_signal(latest, thresholds),
                **({"momentum_signal": latest.momentum_signal} if latest.momentum_signal else {}),
                "observations": len(current),
                "mentions_24h": mentions,
                "mentions_prior": mentions_prior,
                "mention_change_pct": mention_change_pct,
                "rank": rank,
                "rank_prior": rank_prior,
                "rank_gain": rank_gain,
                "engagement_ratio": latest.engagement_ratio,
                "sources": sources,
                "mixed_signals": mixed_signals,
            }
        )

    if label:
        out = [row for row in out if row["label"] == label]

    if sort == "delta":
        out.sort(
            key=lambda r: (
                r["sentiment_delta"] is None,
                -(r["sentiment_delta"] if r["sentiment_delta"] is not None else 0.0),
                str(r["ticker"]),
            )
        )
    elif sort == "mentions":
        out.sort(
            key=lambda r: (
                r["mentions_24h"] is None,
                -(r["mentions_24h"] if r["mentions_24h"] is not None else 0.0),
                str(r["ticker"]),
            )
        )
    elif sort == "ticker":
        out.sort(key=lambda r: str(r["ticker"]))
    elif sort == "score":
        out.sort(key=lambda r: (r["sentiment_index"] is None, -(r["sentiment_index"] or 0.0), str(r["ticker"])))
    else:
        raise ValidationError([f"sort: unknown value {sort!r}"])
    return out


def _signal(reason: str, points: float) -> Dict[str, object]:
    return {"reason": reason, "points": points}


def _fmt_signed(value: float) -> str:
    if value > 0:
        return f"+{value:.2f}"
    return f"{value:.2f}"


def score_alert(entity: Dict[str, object], config: Dict[str, Dict[str, float]]) -> Tuple[int, str, str, List[Dict[str, object]]]:
    weights = config["weights"]
    thresholds = config["thresholds"]
    bands = config["bands"]
    signals: List[Dict[str, object]] = []
    score = 0.0

    index = entity["sentiment_index"]
    if index is not None:
        if index <= thresholds["bearish_extreme"]:
            reason = f"sentiment index {_fmt_signed(index)} at or below {thresholds['bearish_extreme']:g}"
            signals.append(_signal(reason, weights["bearish_extreme"]))
            score += weights["bearish_extreme"]
        elif index <= thresholds["bearish"]:
            reason = f"sentiment index {_fmt_signed(index)} at or below {thresholds['bearish']:g}"
            signals.append(_signal(reason, weights["bearish"]))
            score += weights["bearish"]

    delta = entity["sentiment_delta"]
    if delta is not None and delta <= -thresholds["drop_points"]:
        signals.append(_signal(f"sentiment fell {abs(delta):.2f} points vs prior window", weights["sentiment_drop"]))
        score += weights["sentiment_drop"]

    mention_change_pct = entity["mention_change_pct"]
    if mention_change_pct is not None:
        if mention_change_pct >= thresholds["surge_pct"]:
            signals.append(
                _signal(f"mentions up {_fmt_signed(mention_change_pct)}%", weights["mention_surge"])
            )
            score += weights["mention_surge"]
        elif mention_change_pct <= thresholds["drop_pct"]:
            signals.append(
                _signal(f"mentions down {mention_change_pct:.2f}%", weights["mention_drop"])
            )
            score += weights["mention_drop"]

    rank_gain = entity["rank_gain"]
    if rank_gain is not None and rank_gain >= thresholds["rank_climb"]:
        signals.append(_signal(f"rank up {rank_gain} place(s)", weights["rank_climb"]))
        score += weights["rank_climb"]

    if entity["mixed_signals"]:
        signals.append(_signal("bullish and bearish observations in window", weights["mixed_signals"]))
        score += weights["mixed_signals"]

    observations = int(entity["observations"])
    if observations < thresholds["min_observations"]:
        signals.append(_signal(f"only {observations} observation(s) in window", weights["low_coverage"]))
        score += weights["low_coverage"]

    score_int = int(min(100, round(score)))
    if score_int >= bands["high"]:
        band = "high"
    elif score_int >= bands["medium"]:
        band = "medium"
    else:
        band = "low"

    next_step = "No action: keep on the watchlist"
    if index is not None and index <= thresholds["bearish"]:
        next_step = "Review negative drivers and sources before acting"
    elif delta is not None and delta <= -thresholds["drop_points"]:
        next_step = "Review negative drivers and sources before acting"
    elif mention_change_pct is not None and mention_change_pct >= thresholds["surge_pct"]:
        if index is None or entity["latest_signal"] is None:
            next_step = "Check what is driving the increase in mentions"
        elif index < 0 or entity["latest_signal"] == "bearish":
            next_step = "Check what is driving the bearish chatter"
        else:
            next_step = "Verify the positive catalyst while chatter is elevated"
    elif entity["mixed_signals"]:
        next_step = "Compare sources and separate headline noise from social chatter"
    elif rank_gain is not None and rank_gain >= thresholds["rank_climb"]:
        next_step = "Review the rank jump and confirm it is not a single-thread spike"
    elif mention_change_pct is not None and mention_change_pct <= thresholds["drop_pct"]:
        next_step = "Low chatter: re-check after the next run"
    elif observations < thresholds["min_observations"]:
        next_step = "Collect another snapshot before acting"
    return score_int, band, next_step, signals


def alert_rows(
    observations: Sequence[Observation],
    as_of: date,
    *,
    config: Optional[Dict[str, Dict[str, float]]] = None,
    days: int = 7,
    min_band: str = "low",
) -> List[Dict[str, object]]:
    if config is None:
        config = load_config()
    order = {"low": 0, "medium": 1, "high": 2}
    minimum = order[min_band]
    out: List[Dict[str, object]] = []
    for entity in entity_rows(observations, as_of, config=config, days=days, sort="ticker"):
        score, band, next_step, signals = score_alert(entity, config)
        if order[band] < minimum:
            continue
        out.append(
            {
                "ticker": entity["ticker"],
                "name": entity["name"],
                "alert_score": score,
                "alert_band": band,
                "next_step": next_step,
                "signals": signals,
                "label": entity["label"],
                "latest_signal": entity["latest_signal"],
                **({"momentum_signal": entity["momentum_signal"]} if "momentum_signal" in entity else {}),
                "sentiment_index": entity["sentiment_index"],
                "prior_sentiment_index": entity["prior_sentiment_index"],
                "sentiment_delta": entity["sentiment_delta"],
                "direction": entity["direction"],
                "observations": entity["observations"],
                "mentions_24h": entity["mentions_24h"],
                "mention_change_pct": entity["mention_change_pct"],
                "rank": entity["rank"],
                "rank_gain": entity["rank_gain"],
                "sources": entity["sources"],
            }
        )
    out.sort(
        key=lambda r: (
            -int(r["alert_score"]),
            r["sentiment_delta"] if r["sentiment_delta"] is not None else 0.0,
            str(r["ticker"]),
        )
    )
    return out


def analyze(
    observations: Sequence[Observation],
    as_of: date,
    *,
    config: Optional[Dict[str, Dict[str, float]]] = None,
    days: int = 7,
    top: int = 10,
) -> Dict[str, object]:
    if config is None:
        config = load_config()
    current_start, current_end, prior_start, prior_end = window_bounds(as_of, days)
    current_obs = [o for o in observations if current_start <= o.captured_at.date() <= current_end]
    prior_obs = [o for o in observations if prior_start <= o.captured_at.date() <= prior_end]

    entities = entity_rows(observations, as_of, config=config, days=days, sort="score")
    alerts = alert_rows(observations, as_of, config=config, days=days, min_band="low")

    overall_index = _weighted_index(current_obs)
    prior_overall = _weighted_index(prior_obs)
    overall_delta = (
        round(overall_index - prior_overall, 2)
        if overall_index is not None and prior_overall is not None
        else None
    )

    latest_mentions = [e["mentions_24h"] for e in entities if e["mentions_24h"] is not None]
    average_mentions = round(sum(latest_mentions) / len(latest_mentions), 2) if latest_mentions else None
    total_mentions = round(sum(latest_mentions), 2) if latest_mentions else None

    labels = [e["label"] for e in entities]
    metrics: Dict[str, object] = {
        "observations_total": len(observations),
        "entities_total": len({o.ticker for o in observations}),
        "observations_current": len(current_obs),
        "observations_prior": len(prior_obs),
        "tickers_current": len(entities),
        "weighted_index_overall": overall_index,
        "prior_index_overall": prior_overall,
        "overall_delta": overall_delta,
        "bullish_tickers": labels.count("bullish"),
        "neutral_tickers": labels.count("neutral"),
        "bearish_tickers": labels.count("bearish"),
        "alerts_high": sum(1 for a in alerts if a["alert_band"] == "high"),
        "alerts_medium": sum(1 for a in alerts if a["alert_band"] == "medium"),
        "alerts_low": sum(1 for a in alerts if a["alert_band"] == "low"),
        "average_mentions_current": average_mentions,
        "total_mentions_current": total_mentions,
    }

    if any(o.momentum_signal for o in observations):
        metrics["scored_current"] = sum(o.score is not None for o in current_obs)
        metrics["scored_prior"] = sum(o.score is not None for o in prior_obs)

    top_bullish = None
    top_bearish = None
    by_index = [e for e in entities if e["sentiment_index"] is not None]
    if by_index:
        top_bullish = {"ticker": by_index[0]["ticker"], "sentiment_index": by_index[0]["sentiment_index"]}
        top_bearish = {"ticker": by_index[-1]["ticker"], "sentiment_index": by_index[-1]["sentiment_index"]}

    with_delta = [e for e in entities if e["sentiment_delta"] is not None]
    top_rising = None
    top_falling = None
    if with_delta:
        rising = sorted(with_delta, key=lambda e: (-e["sentiment_delta"], str(e["ticker"])))[0]
        falling = sorted(with_delta, key=lambda e: (e["sentiment_delta"], str(e["ticker"])))[0]
        top_rising = {"ticker": rising["ticker"], "sentiment_delta": rising["sentiment_delta"]}
        top_falling = {"ticker": falling["ticker"], "sentiment_delta": falling["sentiment_delta"]}

    with_changes = [e for e in entities if e["mention_change_pct"] is not None]
    biggest_mention_surge = None
    if with_changes:
        surge = sorted(with_changes, key=lambda e: (-e["mention_change_pct"], str(e["ticker"])))[0]
        biggest_mention_surge = {"ticker": surge["ticker"], "mention_change_pct": surge["mention_change_pct"]}

    return {
        "as_of": as_of.isoformat(),
        "window_days": days,
        "metrics": metrics,
        "top_bullish": top_bullish,
        "top_bearish": top_bearish,
        "top_rising": top_rising,
        "top_falling": top_falling,
        "biggest_mention_surge": biggest_mention_surge,
        "top_alerts": alerts[:top],
        "alert_rule_version": "weights-v1",
    }
