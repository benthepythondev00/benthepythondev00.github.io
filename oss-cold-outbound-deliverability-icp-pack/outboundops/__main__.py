"""Allow running the CLI with python -m outboundops."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
