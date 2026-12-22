"""Local read-only JSON API for takeoffops bid revision review."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import parse_qs, unquote, urlparse

from . import __version__
from .core import ValidationError
from .review import (
    FLAG_COLUMNS,
    OPTIONAL_COLUMNS,
    PRODUCT_NAME,
    REQUIRED_COLUMNS,
    attribution,
    review_details,
)

TOOL_NAME = "takeoffops"
ROUTES = [
    "/health",
    "/schema",
    "/summary",
    "/observations",
    "/observations/{id}",
    "/series",
    "/changes",
]


def schema_payload(threshold: float) -> Dict[str, Any]:
    return {
        "tool": TOOL_NAME,
        "version": __version__,
        "product": PRODUCT_NAME,
        "required_columns": list(REQUIRED_COLUMNS),
        "optional_columns": list(OPTIONAL_COLUMNS),
        "flag_columns": list(FLAG_COLUMNS),
        "default_threshold_percent": 10,
        "rules": [
            "Group readings by id and unit, then order them by captured_at in UTC.",
            "Compare each reading with the previous one in its series.",
            "change_percent = (metric_value - previous) / previous * 100, rounded half-up to 2 decimals.",
            "Flag a change when its absolute percent change is at or above the threshold in either direction.",
            "metric_value must be a finite number greater than 0.",
            "captured_at must be an ISO 8601 date or timestamp; datetimes need a time zone.",
            "Identical duplicate readings at one timestamp are skipped and counted; conflicting values at one timestamp stop the run with the line number.",
            "The default threshold is 10 percent in either direction.",
        ],
        "routes": ROUTES,
        "threshold_percent": threshold,
    }


def _parse_limit(query: Dict[str, List[str]]) -> Optional[int]:
    raw = (query.get("limit") or [""])[0].strip()
    if not raw:
        return None
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValidationError([f"limit must be a whole number >= 1, got {raw!r}"]) from exc
    if value < 1:
        raise ValidationError([f"limit must be a whole number >= 1, got {raw!r}"])
    return value


def _parse_bool(value: str, name: str) -> bool:
    text = (value or "").strip().lower()
    if text in ("1", "true", "yes", "y"):
        return True
    if text in ("0", "false", "no", "n"):
        return False
    raise ValidationError([f"{name} must be true or false, got {value!r}"])


def build_api_state(path: Path, threshold: float = 10.0) -> Dict[str, Any]:
    report, all_changes, observations = review_details(path, threshold=threshold)
    return {
        "schema": schema_payload(report["threshold_percent"]),
        "summary": {
            "generated_by": report["generated_by"],
            "product": report["product"],
            "threshold_percent": report["threshold_percent"],
            "summary": report["summary"],
            "attribution": report["attribution"],
        },
        "observations": observations,
        "series": report["series"],
        "all_changes": all_changes,
        "material_changes": report["changes"],
    }


class TakeoffHandler(BaseHTTPRequestHandler):
    api_state: Dict[str, Any] = {}

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
        body = (json.dumps(payload, indent=2) + "\n").encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _route(self) -> Tuple[int, Dict[str, Any]]:
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        query = parse_qs(parsed.query, keep_blank_values=False)
        state = self.api_state
        try:
            if path == "/health":
                summary = state["summary"]["summary"]
                return 200, {
                    "status": "ok",
                    "tool": TOOL_NAME,
                    "version": __version__,
                    "observations": summary["observations"],
                    "material_changes": summary["material_changes"],
                }
            if path == "/schema":
                return 200, state["schema"]
            if path == "/summary":
                return 200, state["summary"]
            if path == "/observations":
                rows = list(state["observations"])
                if query.get("id"):
                    wanted = query["id"][0]
                    rows = [row for row in rows if row["id"] == wanted]
                if query.get("unit"):
                    wanted = query["unit"][0]
                    rows = [row for row in rows if row["unit"] == wanted]
                limit = _parse_limit(query)
                returned = rows[:limit] if limit is not None else rows
                return 200, {
                    "count": len(rows),
                    "returned": len(returned),
                    "observations": returned,
                }
            if path.startswith("/observations/"):
                row_id = unquote(path[len("/observations/"):])
                matching = [item for item in state["observations"] if item["id"] == row_id]
                if not matching:
                    return 404, {"error": "not_found", "id": row_id}
                return 200, {
                    "id": row_id,
                    "count": len(matching),
                    "observations": matching,
                }
            if path == "/series":
                return 200, {"count": len(state["series"]), "series": state["series"]}
            if path == "/changes":
                rows = list(state["all_changes"])
                if query.get("id"):
                    wanted = query["id"][0]
                    rows = [row for row in rows if row["id"] == wanted]
                if query.get("unit"):
                    wanted = query["unit"][0]
                    rows = [row for row in rows if row["unit"] == wanted]
                if query.get("direction"):
                    wanted = query["direction"][0].lower()
                    if wanted not in ("increase", "decrease", "flat"):
                        raise ValidationError(
                            [f"direction must be increase, decrease or flat, got {wanted!r}"]
                        )
                    rows = [row for row in rows if row["direction"] == wanted]
                if query.get("material"):
                    wanted = _parse_bool(query["material"][0], "material")
                    rows = [row for row in rows if row["material"] is wanted]
                limit = _parse_limit(query)
                returned = rows[:limit] if limit is not None else rows
                return 200, {
                    "threshold_percent": state["summary"]["threshold_percent"],
                    "count": len(rows),
                    "returned": len(returned),
                    "changes": returned,
                }
        except ValidationError as exc:
            return 400, {"error": "invalid_query", "detail": "; ".join(exc.errors)}
        return 404, {"error": "not_found", "path": path}

    def do_GET(self) -> None:  # noqa: N802
        status, payload = self._route()
        self._send_json(status, payload)

    def _method_not_allowed(self) -> None:
        self.send_response(405)
        body = json.dumps({"error": "method_not_allowed", "allowed": ["GET"]}).encode("utf-8")
        self.send_header("Allow", "GET")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_POST = _method_not_allowed  # noqa: N815
    do_PUT = _method_not_allowed  # noqa: N815
    do_PATCH = _method_not_allowed  # noqa: N815
    do_DELETE = _method_not_allowed  # noqa: N815


def build_server(
    path: Path,
    port: int = 0,
    threshold: float = 10.0,
    host: str = "127.0.0.1",
) -> Tuple[ThreadingHTTPServer, Dict[str, Any]]:
    state = build_api_state(path, threshold=threshold)
    handler = type("BoundTakeoffHandler", (TakeoffHandler,), {"api_state": state})
    server = ThreadingHTTPServer((host, port), handler)
    return server, state
