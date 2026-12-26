"""Generate the deployment-specific contracts for the two engine collectors."""

import json

from billing import ORIGIN, PLANS, TERMS


def bindings(path="/var/lib/medfeed/accounts.db"):
    return {
        "google_conversions": {
            "source": "medfeed",
            "prefix": "medfeed",
            "default_db": path,
            "default_plan": "starter",
            "plan_usd": {code: term["amount"] for code, term in TERMS.items()},
        },
        "lifecycle_emails": {
            "kind": "b2b",
            "brand": "MedFeed",
            "url": ORIGIN,
            "checkout_url": ORIGIN + "/#pricing",
            "db": path,
            "product_short": "US healthcare provider feed",
            "monthly_plans": list(PLANS),
            "annual_savings": {
                key: [
                    f"${tier['monthly']:,}/mo",
                    f"${TERMS[key + '_annual']['amount']:,}/yr",
                    f"${tier['monthly'] * 2:,}",
                ]
                for key, tier in PLANS.items()
            },
        },
    }


if __name__ == "__main__":
    print(json.dumps(bindings(), indent=2))
