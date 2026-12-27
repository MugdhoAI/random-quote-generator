"""Allow running the app with python -m random_quote."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
