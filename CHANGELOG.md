# Changelog

All notable changes to this project are documented here.

## [1.2.0] - 2026-12-28

### Added

- A `--date YYYY-MM-DD` option with `--daily` to preview the quote of the
  day for any date.
- A `--plain` option that prints only the quote text, one per line.
- `python -m random_quote` support and a `Quote.as_dict()` helper.
- Search now matches author names as well as quote text.

### Fixed

- Asking for more quotes than the collection holds no longer prints the
  same quote twice in a row where one shuffled pass ends and the next
  begins.

## [1.1.0] - 2026-12-14

### Added

- A `--search` option that prints quotes containing a word or phrase,
  ignoring case, and exits with status 1 when nothing matches.
- A `--json` option that prints quotes as a JSON array of text and author
  objects in every mode: random, `--count`, `--daily`, `--list`, and
  `--search`.

### Fixed

- `main()` now accepts an argv list, so calling it from tests no longer
  depends on the arguments pytest itself was started with.
- Blank quote text or author, and non-positive or non-integer counts in
  `get_random_quotes`, are rejected with a clear error.

## [1.0.0]

- Initial release: random quotes, `--count`, `--seed`, `--daily`, `--list`,
  and `--version`.
