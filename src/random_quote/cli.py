"""Command-line interface for the random quote generator."""

import argparse
from datetime import date
import json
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


def _parse_date(value: str) -> date:
    """Parse a YYYY-MM-DD date for argparse, with a clear error."""
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"invalid date {value!r}, expected YYYY-MM-DD"
        ) from None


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
        "--date",
        type=_parse_date,
        default=None,
        metavar="YYYY-MM-DD",
        help="With --daily, print the quote of the day for this date.",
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
        help="Print quotes whose text or author contains TEXT, ignoring case.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print quotes as a JSON array of text and author objects.",
    )
    parser.add_argument(
        "--plain",
        action="store_true",
        help="Print only the quote text, one per line, for scripts.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=__version__,
    )
    return parser


def _print_quotes(quotes, *, as_json: bool, numbered: bool = False, plain: bool = False) -> None:
    """Print quotes as JSON, a numbered list, or formatted blocks."""
    if as_json:
        payload = [{"text": quote.text, "author": quote.author} for quote in quotes]
        print(json.dumps(payload, indent=2))
        return
    if plain:
        for quote in quotes:
            print(quote.text)
        return
    if numbered:
        for index, quote in enumerate(quotes, start=1):
            print(f'{index}. "{quote.text}" \u2014 {quote.author}')
        return
    for quote in quotes:
        print(format_quote(quote))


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
    if args.plain and args.json:
        parser.error("--plain and --json cannot be used together")
    if args.date is not None and not args.daily:
        parser.error("--date can only be used with --daily")
    if args.search is not None and not args.search.split():
        parser.error("--search must not be blank")
    if args.list:
        _print_quotes(QUOTES, as_json=args.json, numbered=True, plain=args.plain)
        return 0
    if args.daily:
        _print_quotes([get_daily_quote(args.date)], as_json=args.json, plain=args.plain)
        return 0
    if args.search is not None:
        matches = search_quotes(args.search)
        if not matches:
            if args.json:
                print("[]")
            else:
                print(f'No quotes match "{args.search.strip()}".', file=sys.stderr)
            return 1
        _print_quotes(matches, as_json=args.json, numbered=True, plain=args.plain)
        return 0
    rng = random.Random(args.seed) if args.seed is not None else None
    count = args.count if args.count is not None else 1
    _print_quotes(get_random_quotes(count, rng), as_json=args.json, plain=args.plain)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
