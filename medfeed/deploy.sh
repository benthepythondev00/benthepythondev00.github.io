#!/bin/bash
# Called only by the approved release runner. Never writes to the catalog webroot.
set -euo pipefail
cd "$(dirname "$0")"
case "${1:-}" in
  --check)
    : "${TMPDIR:?per-run temporary directory required}"
    stage=$(mktemp -d "$TMPDIR/medfeed-config-XXXXXX")
    trap 'rm -rf "$stage"' EXIT
    export MEDFEED_DATA="$stage/data" MEDFEED_MODE=qa
    ;;
  --install)
    : "${MEDFEED_DATA:?private persistent directory required}"
    : "${MEDFEED_SECRET:?session key required}"
    : "${STRIPE_SECRET_KEY:?Stripe required}"
    : "${STRIPE_WEBHOOK_SECRET:?signed webhooks required}"
    : "${RESEND_API_KEY:?email delivery required}"
    test "${MEDFEED_MODE:-}" != qa
    stage="$MEDFEED_DATA/runtime"
    ;;
  *) echo 'Expected --check or --install' >&2; exit 2;;
esac
umask 077
if command -v uv >/dev/null; then
  uv venv --quiet --allow-existing "$stage/env"
  uv pip install --python "$stage/env/bin/python" -r requirements.txt
else
  python3 -m venv "$stage/env"
  "$stage/env/bin/python" -m pip install -r requirements.txt
fi
"$stage/env/bin/python" -m gunicorn --check-config app:app
if [ "$1" = --check ]; then
  "$stage/env/bin/python" -m pytest -q -p no:cacheprovider tests
  "$stage/env/bin/python" -c 'from app import app; assert app.test_client().get("/").status_code==200'
else
  "$stage/env/bin/python" refresh.py
fi
