# Random Quote Generator

A simple command line app that displays a random inspirational quote.

## Installation

```bash
python -m pip install -e ".[test]"
```

## Usage

Print one random quote:

```bash
quote
```

Example:

```text
"Progress matters more than perfection."
— Random Quote Generator
```

Print several quotes at once:

```bash
quote --count 3
```

Print the quote of the day (the same quote all day, changing daily), or
preview the quote for another date:

```bash
quote --daily
quote --daily --date 2026-12-31
```

Make random selection reproducible with a seed:

```bash
quote --seed 42 --count 3
```

List every quote in the collection:

```bash
quote --list
```

Search the collection for quotes whose text or author contains a word or
phrase, ignoring case:

```bash
quote --search progress
```

A search with no matches prints a message to standard error and exits with
status 1. Add `--json` to any mode for machine readable output, a JSON array
of objects with `text` and `author` fields:

```bash
quote --seed 42 --count 2 --json
quote --search progress --json
```

`--list`, `--daily`, and `--search` are separate modes: each one rejects
`--count` and `--seed`, and they cannot be combined with each other.
`--date` only works with `--daily`.

Print only the quote text, one per line, for scripts:

```bash
quote --plain
quote --list --plain
```

The app also runs as a module:

```bash
python -m random_quote --daily
```

## Development

```bash
python -m pytest
```

## License

MIT
