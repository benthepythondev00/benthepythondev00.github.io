"""WSGI entrypoint for medfeed.listingrail.com. No live credentials in QA mode."""

import hashlib
import json
import logging
import os
import re
import secrets
import sqlite3
import time
from pathlib import Path

import requests
import stripe
from flask import (
    Flask,
    Response,
    abort,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
)

import billing
import feed

log = logging.getLogger(__name__)
HOST = "medfeed.listingrail.com"
KEY = hashlib.sha256(f"ie-indexnow:{HOST}".encode()).hexdigest()[:32]
PUBLIC = ("/", "/sample", "/method")
PLANS, TERMS = billing.PLANS, billing.TERMS
TEST = os.getenv("MEDFEED_MODE") == "qa"
DATA = Path(os.environ["MEDFEED_DATA"]).resolve()
DATA.mkdir(mode=0o700, parents=True, exist_ok=True)
ACCOUNTS = DATA / "accounts.db"
SNAPSHOT = DATA / "feed.db"
app = Flask(__name__)
app.config.update(
    SECRET_KEY=secrets.token_hex(32) if TEST else os.environ["MEDFEED_SECRET"],
    MAX_CONTENT_LENGTH=131072,
    SESSION_COOKIE_SECURE=not TEST,
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=86400,
)
STRIPE = "" if TEST else os.environ["STRIPE_SECRET_KEY"]
WEBHOOK = "" if TEST else os.environ["STRIPE_WEBHOOK_SECRET"]
RESEND = "" if TEST else os.environ["RESEND_API_KEY"]
if not TEST and not all((STRIPE, WEBHOOK, RESEND, app.secret_key)):
    raise RuntimeError("Missing production configuration")
with billing.database(ACCOUNTS) as initial:
    billing.initialize(initial)
initial.close()


def db():
    if "db" not in g:
        g.db = billing.database(ACCOUNTS)
    return g.db


def records():
    if "records" not in g:
        if TEST:
            from refresh import schema

            g.records = billing.database(":memory:")
            schema(g.records)
            g.records.executemany(
                "INSERT INTO records VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                [tuple(r.values()) for r in feed.sample_rows()],
            )
        else:
            g.records = sqlite3.connect(SNAPSHOT.as_uri() + "?mode=ro&immutable=1", uri=True)
            g.records.row_factory = sqlite3.Row
    return g.records


@app.teardown_appcontext
def close_connections(_exc):
    for name in ("db", "records"):
        if name in g:
            g.pop(name).close()


def current():
    return (
        db()
        .execute(
            "SELECT * FROM subscriptions WHERE id=? AND status='active' AND paid_until>?",
            (session.get("owner"), time.time()),
        )
        .fetchone()
    )


def issued_attribution(source):
    return {k: str(source[k])[:150] for k in billing.ATTRS if source.get(k)}


def visitor(source):
    sid = request.headers.get("X-IE-Session") or source.get("sid") or session.get("sid", "")
    if not isinstance(sid, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{16,80}", sid):
        sid = secrets.token_urlsafe(18)
    attrs = {**session.get("attrs", {}), **issued_attribution(source)}
    session.update(sid=sid, attrs=attrs)
    return sid, attrs


def page(view, **values):
    sid, attrs = visitor(request.args)
    return render_template(
        "site.jinja",
        view=view,
        plans=PLANS,
        terms=TERMS,
        sid=sid,
        attrs=attrs,
        qa=TEST,
        year=feed.YEAR,
        origin=billing.ORIGIN,
        **values,
    )


@app.before_request
def protect():
    if (
        request.method == "POST" and request.path != "/stripe/webhook"
    ) or request.path == "/export":
        if request.headers.get("Sec-Fetch-Site") == "cross-site":
            abort(403)
        if request.headers.get("Origin") and request.headers["Origin"] != (
            request.host_url.rstrip("/") if TEST else billing.ORIGIN
        ):
            abort(403)


@app.after_request
def secure(response):
    response.headers.update(
        {
            "Referrer-Policy": "strict-origin",
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Cache-Control": "private,no-store",
        }
    )
    if request.path not in PUBLIC:
        response.headers["X-Robots-Tag"] = "noindex"
    return response


@app.get("/")
def home():
    return page("home", record=feed.sample_rows()[0])


@app.get("/sample")
def sample():
    return page("sample", rows=feed.sample_rows())


@app.get("/method")
def method():
    return page("method")


@app.get("/privacy")
def privacy():
    return page("privacy")


@app.get("/sample.csv")
def sample_csv():
    return download(feed.sample_rows(), True)


def download(rows, sample=False):
    return Response(
        feed.csv_text(rows, sample),
        content_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="medfeed-{}.csv"'.format(
                "sample" if sample else "providers"
            )
        },
    )


def fresh():
    return TEST or SNAPSHOT.is_file() and 0 <= time.time() - SNAPSHOT.stat().st_mtime < 10 * 86400


@app.get("/lookup")
def lookup():
    npi = request.args.get("npi", "").strip()
    if not re.fullmatch("[0-9]{10}", npi):
        return page("home", record=None, error="Enter all 10 digits of the NPI.", npi=npi)
    try:
        if not fresh():
            raise RuntimeError("Snapshot requires refresh")
        if TEST:
            row = next((r for r in feed.sample_rows() if r["npi"] == npi), None)
        else:
            row = feed.lookup(records(), npi)
    except Exception:
        log.exception("Federal lookup unavailable")
        return page(
            "home", record=None, npi=npi, error="Lookup temporarily unavailable. Try again later."
        )
    return page(
        "home", npi=npi, record=row, error="" if row else "No active provider found. Check the NPI."
    )


@app.post("/event")
def events():
    body = request.get_json()
    if not isinstance(body, dict) or body.get("event") not in (
        "landing",
        "pricing_view",
        "checkout_start",
        "signup",
        "sample_download",
        "lookup",
        "lead",
    ):
        abort(400)
    if request.headers.get("X-IE-Probe") == "1" and not TEST:
        return "", 204
    sid, attrs = visitor(body)
    with db():
        db().execute(
            "INSERT INTO events(sid,event,attribution) VALUES(?,?,?)",
            (sid, body["event"], json.dumps(attrs)),
        )
    if not TEST and os.getenv("IE_DISABLE_FUNNEL_FORWARD") != "1":
        endpoint = os.getenv("IE_FUNNEL_STEP_URL", "http://127.0.0.1:8796/api/funnel/step")
        try:
            response = requests.post(
                endpoint,
                timeout=1.5,
                headers={"X-IE-Session": sid},
                json={
                    "product": "medfeed",
                    "session_id": sid,
                    "step": body["event"],
                    "consent": body.get("consent") is not False,
                },
            )
            response.raise_for_status()
        except requests.RequestException:
            log.warning("Funnel unavailable, retained event locally")
    return "", 204


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    code = request.values.get("plan", "starter")
    if code not in TERMS:
        abort(400)
    t = TERMS[code]
    if request.method == "GET":
        return page("checkout", plan=t)
    if current():
        return redirect("/account", 303)
    email = request.form.get("email", "").lower().strip()
    if len(email) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        return page("checkout", plan=t, error="Check your email address.")
    if not fresh():
        return page("checkout", plan=t, error="Subscriptions are paused while we refresh the feed.")
    sid, attrs = visitor(request.form)
    args = billing.checkout_args(code, email, sid, attrs)
    if TEST:
        session_id = "qa_" + secrets.token_hex(10)
        url = "/qa/payment/" + session_id
    else:
        try:
            checkout_session = stripe.checkout.Session.create(
                **args,
                api_key=STRIPE,
                idempotency_key=billing.digest(
                    json.dumps(args, sort_keys=True) + str(int(time.time()) // 300)
                ),
            )
            session_id, url = checkout_session.id, checkout_session.url
        except stripe.StripeError as exc:
            log.error("Checkout failed HTTP %s, code %s", exc.http_status, exc.code)
            return page(
                "checkout",
                plan=t,
                error="Checkout temporarily unavailable. Please try again later.",
            )
    with db():
        db().execute(
            """INSERT INTO subscriptions(stripe_session_id,email,plan,status,amount_usd,
                        billing_interval,gclid,attribution,sid) VALUES(?,?,?,'pending',?,?,?,?,?) ON CONFLICT(stripe_session_id) DO NOTHING""",
            (
                session_id,
                email,
                code,
                t["amount"],
                t["interval"],
                attrs.get("gclid"),
                json.dumps(attrs),
                sid,
            ),
        )
    return redirect(url, 303)


@app.post("/stripe/webhook")
def webhook():
    if TEST:
        abort(404)
    try:
        event = stripe.Webhook.construct_event(
            request.get_data(), request.headers.get("Stripe-Signature", ""), WEBHOOK
        )
    except (ValueError, stripe.SignatureVerificationError):
        return "", 400
    if not event.livemode:
        return "", 400
    billing.handle_webhook(db(), event.to_dict(), STRIPE)
    return "", 204


@app.route("/account", methods=["GET", "POST"])
def account():
    user = current()
    if request.method == "POST" and not user:
        email = request.form.get("email", "").strip().lower()
        row = (
            db()
            .execute(
                """SELECT id FROM subscriptions WHERE email=? AND status='active'
                            AND paid_until>? ORDER BY paid_until DESC LIMIT 1""",
                (email, time.time()),
            )
            .fetchone()
        )
        url = billing.login_link(db(), row["id"]) if row else None
        return page(
            "account",
            user=None,
            sent=True,
            login=url.removeprefix(billing.ORIGIN) if TEST and url else None,
        )
    return page("account", user=user, plan=TERMS[user["plan"]] if user else None)


@app.get("/access/<token>")
def access(token):
    with db():
        link = (
            db()
            .execute(
                "DELETE FROM links WHERE digest=? AND expires>? RETURNING owner",
                (billing.digest(token), time.time()),
            )
            .fetchone()
        )
    if link:
        session.clear()
        session.permanent = True
        session["owner"] = link["owner"]
    return redirect("/account" if link else "/account?expired=1")


@app.post("/logout")
def logout():
    session.clear()
    return redirect("/account", 303)


@app.post("/portal")
def portal():
    user = current()
    if not user:
        return redirect("/account")
    if TEST:
        return redirect("/account?portal=1")
    try:
        portal = stripe.billing_portal.Session.create(
            customer=user["stripe_customer_id"],
            return_url=billing.ORIGIN + "/account",
            api_key=STRIPE,
        )
    except stripe.StripeError as exc:
        log.error("Portal unavailable HTTP %s", exc.http_status)
        return redirect("/account?unavailable=1")
    return redirect(portal.url, 303)


@app.post("/key")
def create_key():
    user = current()
    if not user or not TERMS[user["plan"]]["api"]:
        return redirect("/account")
    value = secrets.token_urlsafe(32)
    with db():
        db().execute(
            "UPDATE subscriptions SET api_hash=? WHERE id=?", (billing.digest(value), user["id"])
        )
    return page("account", user=user, plan=TERMS[user["plan"]], api_key=value)


@app.get("/export")
@app.get("/v1/providers")
def export():
    api = request.path.startswith("/v1/")
    if api:
        token = request.headers.get("Authorization", "")
        user = (
            db()
            .execute(
                """SELECT * FROM subscriptions WHERE api_hash=? AND status='active'
                          AND paid_until>?""",
                (billing.digest(token[7:]), time.time()),
            )
            .fetchone()
            if token.startswith("Bearer ")
            else None
        )
        if not user or not TERMS[user["plan"]]["api"]:
            return jsonify(error="Valid API access required."), 401
    else:
        user = current()
        if not user:
            return redirect("/account")
    plan = TERMS[user["plan"]]
    state = request.args.get("state", "").strip().upper()
    specialty = request.args.get("specialty", "").strip()
    after = request.args.get("after", "").strip()
    limit = request.args.get("limit", type=int) if "limit" in request.args else 1000
    if (
        not re.fullmatch("[A-Z]{2}", state)
        or len(specialty) > 140
        or after
        and not re.fullmatch("[0-9]{10}", after)
        or limit is None
        or not 1 <= limit <= 10000
    ):
        return jsonify(
            error="Use a two-letter state, optional NPI cursor and 1 to 10,000 rows."
        ), 400
    if not fresh():
        return jsonify(error="Feed temporarily unavailable."), 503
    rows = [
        dict(r)
        for r in records().execute(
            """SELECT * FROM records WHERE state=? AND npi>?
              AND (?='' OR specialty=? COLLATE NOCASE) ORDER BY npi LIMIT ?""",
            (state, after, specialty, specialty, limit),
        )
    ]
    if not billing.reserve(db(), user["id"], plan, len(rows)):
        return (
            (jsonify(error="Monthly export allowance exceeded."), 429)
            if api
            else redirect("/account?limit=1")
        )
    if api:
        return jsonify(records=rows, after=rows[-1]["npi"] if rows else None)
    return download(rows) if rows else redirect("/account?empty=1")


@app.get("/favicon.ico")
def favicon():
    return app.send_static_file("mark.svg")


@app.get("/robots.txt")
def robots():
    return Response(
        f"User-agent: *\nAllow: /\nSitemap: {billing.ORIGIN}/sitemap.xml\n", mimetype="text/plain"
    )


@app.get("/" + KEY + ".txt")
def indexnow():
    return Response(KEY, mimetype="text/plain")


@app.get("/llms.txt")
def guide():
    return Response(
        f"# MedFeed\nUS provider records and {feed.YEAR} Medicare totals. {feed.NOTICE}\n"
        f"- [Sample]({billing.ORIGIN}/sample)\n- [Data definitions]({billing.ORIGIN}/method)\n",
        mimetype="text/plain",
    )


@app.get("/sitemap.xml")
def sitemap():
    links = "".join(f"<url><loc>{billing.ORIGIN}{path}</loc></url>" for path in PUBLIC)
    return Response(
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{links}</urlset>',
        mimetype="application/xml",
    )


if TEST:

    @app.route("/qa/payment/<reference>", methods=["GET", "POST"])
    def payment(reference):
        row = (
            db()
            .execute("SELECT * FROM subscriptions WHERE stripe_session_id=?", (reference,))
            .fetchone()
        )
        if not row:
            abort(404)
        if request.method == "POST":
            with db():
                db().execute(
                    "UPDATE subscriptions SET status='active',paid_until=? WHERE id=?",
                    (time.time() + 86400, row["id"]),
                )
            return redirect("/account?welcome=1")
        return page("payment", plan=TERMS[row["plan"]], email=row["email"])
