"""Command-line interface for the random quote generator."""

import argparse
import random
import sys

from . import __version__
from .quotes import (
    QUOTES,
    format_quote,
    get_daily_quote,
    get_random_quotes,
    search_quotes,
)


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="quote",
        description="Display a random inspirational quote.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List every quote in the collection.",
    )
    parser.add_argument(
        "--daily",
        action="store_true",
        help="Print the quote of the day instead of a random quote.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Seed for reproducible random selection.",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=None,
        help="Number of quotes to print (default: 1).",
    )
    parser.add_argument(
        "--search",
        metavar="TEXT",
        default=None,
        help="Print quotes whose text contains TEXT, ignoring case.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=__version__,
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the command-line application."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.count is not None and args.count < 1:
        parser.error("--count must be at least 1")
    modes = [
        name
        for name, enabled in (
            ("--list", args.list),
            ("--daily", args.daily),
            ("--search", args.search is not None),
        )
        if enabled
    ]
    if len(modes) > 1:
        parser.error(f"{modes[0]} and {modes[1]} cannot be used together")
    if modes:
        mode = modes[0]
        if args.count is not None:
            parser.error(f"--count cannot be used with {mode}")
        if args.seed is not None:
            parser.error(f"--seed cannot be used with {mode}")
    if args.search is not None and not args.search.split():
        parser.error("--search must not be blank")
    if args.list:
        for index, quote in enumerate(QUOTES, start=1):
            print(f'{index}. "{quote.text}" \u2014 {quote.author}')
        return 0
    if args.daily:
        print(format_quote(get_daily_quote()))
        return 0
    if args.search is not None:
        matches = search_quotes(args.search)
        if not matches:
            print(f'No quotes match "{args.search.strip()}".', file=sys.stderr)
            return 1
        for index, quote in enumerate(matches, start=1):
            print(f'{index}. "{quote.text}" \u2014 {quote.author}')
        return 0
    rng = random.Random(args.seed) if args.seed is not None else None
    count = args.count if args.count is not None else 1
    for quote in get_random_quotes(count, rng):
        print(format_quote(quote))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
