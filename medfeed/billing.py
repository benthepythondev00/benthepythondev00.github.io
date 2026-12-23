"""Plan terms, subscription lifecycle and transactional delivery."""

import hashlib
import logging
import secrets
import sqlite3
import time
from datetime import datetime, timezone

import requests
import stripe

log = logging.getLogger(__name__)
ORIGIN = "https://medfeed.listingrail.com"
PLANS = {
    "starter": {"name": "Starter", "monthly": 149, "rows": 10000, "api": False},
    "growth": {"name": "Growth", "monthly": 349, "rows": 100000, "api": True},
    "pro": {"name": "Pro", "monthly": 799, "rows": None, "api": True},
}
ATTRS = ("gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content")
TERMS = {}
for key, tier in PLANS.items():
    for annual in (False, True):
        code = key + ("_annual" if annual else "")
        TERMS[code] = dict(
            tier,
            code=code,
            interval="year" if annual else "month",
            amount=tier["monthly"] * (10 if annual else 1),
        )


def database(path):
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    return db


def initialize(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS subscriptions(
        id INTEGER PRIMARY KEY AUTOINCREMENT, stripe_session_id TEXT UNIQUE, email TEXT, plan TEXT,
        stripe_customer_id TEXT, stripe_subscription_id TEXT UNIQUE, status TEXT,
        amount_usd INTEGER, billing_interval TEXT, gclid TEXT, attribution TEXT, sid TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP, updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
        paid_until INTEGER DEFAULT 0, api_hash TEXT UNIQUE);
    CREATE TABLE IF NOT EXISTS events(sid, event, attribution, created_at DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS processed(id TEXT PRIMARY KEY, created_at DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS links(digest TEXT PRIMARY KEY, owner INTEGER, expires INTEGER);
    CREATE TABLE IF NOT EXISTS usage(owner INTEGER, month TEXT, rows INTEGER, PRIMARY KEY(owner,month));
    CREATE TABLE IF NOT EXISTS mail(id TEXT PRIMARY KEY, owner INTEGER, subject TEXT, body TEXT,
        state TEXT DEFAULT 'queued', created INTEGER, attempted INTEGER DEFAULT 0);
    """)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def checkout_args(plan, email, sid, attribution):
    t = TERMS[plan]
    info = {"product": "medfeed", "plan": plan, "sid": sid, **attribution}
    name = "MedFeed " + t["name"]
    return dict(
        mode="subscription",
        customer_email=email,
        client_reference_id=sid,
        success_url=ORIGIN + "/account?welcome=1",
        cancel_url=ORIGIN + "/#pricing",
        metadata=info,
        subscription_data={"metadata": info},
        line_items=[
            {
                "quantity": 1,
                "price_data": {
                    "currency": "usd",
                    "unit_amount": 100 * t["amount"],
                    "recurring": {"interval": t["interval"]},
                    "product_data": {
                        "name": name,
                        "description": "US provider records, Medicare utilization and OIG review flags",
                    },
                },
            }
        ],
    )


def enqueue(db, owner, event_id, subject, body):
    db.execute(
        "INSERT OR IGNORE INTO mail(id,owner,subject,body,created) VALUES(?,?,?,?,?)",
        (event_id, owner, subject, body, int(time.time())),
    )


def deliver(db, key, test=False):
    """Claim once before sending. Retry uncertain outcomes with the same Resend key and payload."""
    now = int(time.time())
    failed = False
    for item in db.execute(
        """SELECT m.*,s.email FROM mail m JOIN subscriptions s ON m.owner=s.id
          WHERE state IN ('queued','sending') AND attempted<? AND created>?""",
        (now - 120, now - 23 * 3600),
    ).fetchall():
        with db:
            if not db.execute(
                """UPDATE mail SET state='sending',attempted=?
                     WHERE id=? AND attempted=? AND state!='sent'""",
                (now, item["id"], item["attempted"]),
            ).rowcount:
                continue
        if not test:
            result = requests.post(
                "https://api.resend.com/emails",
                timeout=12,
                headers={"Authorization": f"Bearer {key}", "Idempotency-Key": item["id"]},
                json={
                    "from": "MedFeed <downloads@listingrail.com>",
                    "to": [item["email"]],
                    "subject": item["subject"],
                    "text": item["body"],
                },
            )
            if not result.ok or not result.json().get("id"):
                log.error(
                    "Email delivery declined, HTTP %s, delivery %s", result.status_code, item["id"]
                )
                failed = True
                continue
        with db:
            db.execute("UPDATE mail SET state='sent',body='' WHERE id=?", (item["id"],))

    if failed:
        raise RuntimeError("Delivery unavailable")


def apply_event(db, event, subscription):
    """Use a current signed-provider subscription read, including for out-of-order events."""
    item = event["data"]["object"]
    meta = subscription.get("metadata") or {}
    if meta.get("product") != "medfeed":
        return
    sub_id = subscription["id"]
    row = db.execute(
        "SELECT * FROM subscriptions WHERE stripe_subscription_id=?", (sub_id,)
    ).fetchone()
    if event["type"] == "checkout.session.completed":
        if item["payment_status"] != "paid":
            return
        row = db.execute(
            "SELECT * FROM subscriptions WHERE stripe_session_id=?", (item["id"],)
        ).fetchone()
        if not row or item["client_reference_id"] != row["sid"] or item["subscription"] != sub_id:
            raise ValueError("Unrecognized purchase")
        if (
            item["customer"] != subscription["customer"]
            or item["currency"] != "usd"
            or (item["amount_total"] != row["amount_usd"] * 100)
        ):
            raise ValueError("Purchase mismatch")
    if not row:
        # A renewal notification can arrive before checkout. Checkout fetches current state.
        return
    plan = TERMS[row["plan"]]
    (entry,) = subscription["items"]["data"]
    price = entry["price"]
    if (
        meta["plan"] != row["plan"]
        or (row["sid"] is not None and meta["sid"] != row["sid"])
        or price["unit_amount"] != plan["amount"] * 100
        or price["currency"] != "usd"
        or price["recurring"]["interval"] != plan["interval"]
        or entry["quantity"] != 1
    ):
        raise ValueError("Subscription price mismatch")
    expires = entry.get("current_period_end") or subscription.get("current_period_end", 0)
    with db:
        if not db.execute("INSERT OR IGNORE INTO processed(id) VALUES(?)", (event["id"],)).rowcount:
            return
        status = subscription["status"]
        db.execute(
            """UPDATE subscriptions SET status=?,stripe_customer_id=?,stripe_subscription_id=?,
                   paid_until=?,updated_at=CURRENT_TIMESTAMP WHERE id=?""",
            (status, subscription["customer"], sub_id, expires, row["id"]),
        )
        if status == "active" and event["type"] == "checkout.session.completed":
            enqueue(
                db,
                row["id"],
                "welcome-" + sub_id,
                "Your MedFeed subscription",
                f"Your {plan['name']} feed is active at ${plan['amount']:,} per {plan['interval']}. "
                f"Sign in to export provider data or manage billing at {ORIGIN}/account",
            )


def handle_webhook(db, event, key):
    kind = event["type"]
    obj = event["data"]["object"]
    if kind in ("checkout.session.completed", "checkout.session.async_payment_succeeded"):
        metadata = obj.get("metadata") or {}
        if metadata.get("product") != "medfeed":
            return
        # A shared Stripe account also receives checkout events from other sites.
        # Bind to the exact locally issued checkout before making a Stripe API call.
        order = db.execute(
            "SELECT sid,plan FROM subscriptions WHERE stripe_session_id=?", (obj.get("id"),)
        ).fetchone()
        if (
            not order
            or not order["sid"]
            or order["sid"] != obj.get("client_reference_id")
            or metadata.get("sid") != order["sid"]
            or metadata.get("plan") != order["plan"]
        ):
            return
        event = dict(event, type="checkout.session.completed")
        sub = obj.get("subscription")
    elif kind in ("invoice.paid", "invoice.payment_failed"):
        sub = obj.get("subscription") or (
            (obj.get("parent") or {}).get("subscription_details") or {}
        ).get("subscription")
    elif kind in ("customer.subscription.updated", "customer.subscription.deleted"):
        sub = obj["id"]
    else:
        return
    if kind.startswith(("customer.subscription.", "invoice.")):
        if not db.execute(
            "SELECT 1 FROM subscriptions WHERE stripe_subscription_id=?", (sub,)
        ).fetchone():
            return
    if sub:
        current = stripe.Subscription.retrieve(sub, api_key=key)
        apply_event(db, event, current.to_dict())


def login_link(db, owner):
    token = secrets.token_urlsafe(32)
    now = int(time.time())
    with db:
        db.execute("DELETE FROM links WHERE expires<=?", (now,))
        if db.execute(
            "SELECT 1 FROM links WHERE owner=? AND expires>?", (owner, now + 840)
        ).fetchone():
            return None
        db.execute("INSERT INTO links VALUES(?,?,?)", (digest(token), owner, now + 900))
        url = f"{ORIGIN}/access/{token}"
        enqueue(
            db,
            owner,
            "access-" + digest(token),
            "Sign in to MedFeed",
            f"Use this link within 15 minutes to open your feed. {url}",
        )
    return url


def reserve(db, owner, plan, count):
    month = datetime.now(timezone.utc).strftime("%Y-%m")
    with db:
        db.execute("INSERT OR IGNORE INTO usage VALUES(?,?,0)", (owner, month))
        return (
            db.execute(
                """UPDATE usage SET rows=rows+? WHERE owner=? AND month=?
                  AND (? IS NULL OR rows+?<=?)""",
                (count, owner, month, plan["rows"], count, plan["rows"]),
            ).rowcount
            == 1
        )
