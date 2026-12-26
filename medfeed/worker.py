"""One scheduled delivery/retention pass. Only the engine starts the timer."""

import os
import time
from datetime import datetime, timezone
from pathlib import Path

from billing import database, deliver, initialize


def purge(db, now):
    with db:
        db.execute("DELETE FROM links WHERE expires<=?", (now,))
        db.execute("DELETE FROM events WHERE created_at<datetime(?,'unixepoch','-90 days')", (now,))
        db.execute(
            "DELETE FROM processed WHERE created_at<datetime(?,'unixepoch','-90 days')", (now,)
        )
        db.execute(
            "DELETE FROM mail WHERE created<? OR (id LIKE 'access-%' AND created<?)",
            (now - 90 * 86400, now - 900),
        )
        db.execute(
            """UPDATE subscriptions SET gclid=NULL,attribution=NULL,sid=NULL
                  WHERE created_at<datetime(?,'unixepoch','-90 days')""",
            (now,),
        )
        db.execute(
            """DELETE FROM subscriptions WHERE
            (status='pending' AND created_at<datetime(?,'unixepoch','-48 hours')) OR
            (status IN ('canceled','incomplete_expired') AND updated_at<datetime(?,'unixepoch','-90 days'))""",
            (now, now),
        )
        for table in ("links", "mail", "usage"):
            db.execute(f"DELETE FROM {table} WHERE owner NOT IN (SELECT id FROM subscriptions)")
        month = datetime.fromtimestamp(now, timezone.utc).strftime("%Y-%m")
        db.execute("DELETE FROM usage WHERE month<?", (month,))


if __name__ == "__main__":
    with database(Path(os.environ["MEDFEED_DATA"]) / "accounts.db") as db:
        initialize(db)
        purge(db, int(time.time()))
        deliver(db, os.environ["RESEND_API_KEY"])
