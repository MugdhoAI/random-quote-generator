from datetime import date
import os
from pathlib import Path
import subprocess
import sys
import json
import random

import pytest

from random_quote import __version__
from random_quote.cli import main
from random_quote.quotes import (
    QUOTES,
    Quote,
    format_quote,
    get_daily_quote,
    get_random_quote,
    search_quotes,
)


def test_quote_collection_is_not_empty():
    assert QUOTES


def test_random_quote_returns_a_known_quote():
    quote = get_random_quote(random.Random(7))
    assert quote in QUOTES


def test_seeded_random_generator_is_deterministic():
    first = get_random_quote(random.Random(42))
    second = get_random_quote(random.Random(42))
    assert first == second


def test_format_quote():
    quote = Quote("Keep going.", "Test Author")
    assert format_quote(quote) == '"Keep going."\n— Test Author'


def test_cli_prints_a_quote(capsys):
    assert main([]) == 0
    output = capsys.readouterr().out
    assert output.startswith('"')
    assert "— Random Quote Generator" in output


def test_daily_quote_is_deterministic_for_a_date():
    day = date(2026, 11, 7)
    assert get_daily_quote(day) == get_daily_quote(day)
    assert get_daily_quote(day) in QUOTES


def test_cli_count_prints_the_requested_number_of_quotes(capsys):
    assert main(["--count", "3"]) == 0
    output = capsys.readouterr().out
    assert sum(1 for line in output.splitlines() if line.startswith('"')) == 3


def test_cli_seed_makes_output_reproducible(capsys):
    assert main(["--seed", "5", "--count", "2"]) == 0
    first = capsys.readouterr().out
    assert main(["--seed", "5", "--count", "2"]) == 0
    second = capsys.readouterr().out
    assert first == second


def test_cli_daily_prints_one_quote(capsys):
    assert main(["--daily"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 2
    assert lines[0].startswith('"')


def test_random_quotes_have_no_repeats_within_the_collection():
    from random_quote.quotes import get_random_quotes

    for seed in range(20):
        selected = get_random_quotes(len(QUOTES), random.Random(seed))
        assert len(selected) == len(QUOTES)
        assert len(set(selected)) == len(QUOTES)


def test_random_quotes_repeat_only_after_a_full_pass():
    from random_quote.quotes import get_random_quotes

    selected = get_random_quotes(len(QUOTES) + 3, random.Random(3))
    assert len(selected) == len(QUOTES) + 3
    assert len(set(selected[: len(QUOTES)])) == len(QUOTES)


def test_cli_count_prints_distinct_quotes(capsys):
    assert main(["--seed", "2", "--count", "5"]) == 0
    output = capsys.readouterr().out
    printed = [line for line in output.splitlines() if line.startswith('"')]
    assert len(printed) == 5
    assert len(set(printed)) == 5


@pytest.mark.parametrize(
    "argv",
    [
        ["--daily", "--count", "2"],
        ["--daily", "--seed", "5"],
        ["--list", "--count", "2"],
        ["--list", "--seed", "5"],
        ["--list", "--daily"],
        ["--search", "progress", "--count", "2"],
        ["--search", "progress", "--seed", "5"],
        ["--search", "progress", "--list"],
        ["--search", "progress", "--daily"],
    ],
)
def test_cli_rejects_flags_that_would_be_ignored(argv):
    with pytest.raises(SystemExit) as excinfo:
        main(argv)
    assert excinfo.value.code == 2


def test_cli_list_prints_every_quote(capsys):
    assert main(["--list"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == len(QUOTES)
    assert lines[0].startswith("1. ")


def test_cli_version_flag_prints_the_package_version(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(["--version"])
    assert excinfo.value.code == 0
    assert capsys.readouterr().out.strip() == __version__


def test_search_quotes_ignores_case_and_repeated_whitespace():
    matches = search_quotes("  PROGRESS   matters ")
    assert [quote.text for quote in matches] == [
        "Progress matters more than perfection."
    ]


def test_search_quotes_returns_nothing_for_no_match_or_blank_query():
    assert search_quotes("no such words here") == ()
    assert search_quotes("   ") == ()


def test_cli_search_prints_numbered_matches(capsys):
    assert main(["--search", "progress"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 2
    assert lines[0].startswith('1. "Small steps')
    assert lines[1].startswith('2. "Progress matters')


def test_cli_search_without_a_match_exits_nonzero(capsys):
    assert main(["--search", "no such words here"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "No quotes match" in captured.err


def test_cli_search_rejects_a_blank_query():
    with pytest.raises(SystemExit) as excinfo:
        main(["--search", "   "])
    assert excinfo.value.code == 2


def test_cli_json_count_prints_an_array_of_quotes(capsys):
    assert main(["--seed", "5", "--count", "2", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert len(payload) == 2
    assert all(set(item) == {"text", "author"} for item in payload)
    assert all(item["author"] == "Random Quote Generator" for item in payload)


def test_cli_json_daily_and_list_print_arrays(capsys):
    assert main(["--daily", "--json"]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 1
    assert main(["--list", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert [item["text"] for item in payload] == [quote.text for quote in QUOTES]


def test_cli_json_search_prints_matches_or_an_empty_array(capsys):
    assert main(["--search", "progress", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert [item["text"] for item in payload] == [
        "Small steps taken consistently can lead to remarkable progress.",
        "Progress matters more than perfection.",
    ]
    assert main(["--search", "no such words here", "--json"]) == 1
    assert json.loads(capsys.readouterr().out) == []


@pytest.mark.parametrize("text,author", [("", "Author"), ("  ", "Author"),
                                         ("Text.", ""), ("Text.", "  ")])
def test_quote_rejects_blank_text_or_author(text, author):
    with pytest.raises(ValueError):
        Quote(text, author)


def test_quote_strips_surrounding_whitespace():
    assert Quote("  Keep going.  ", "  Test Author  ") == Quote(
        "Keep going.", "Test Author"
    )


@pytest.mark.parametrize("count", [0, -1])
def test_random_quotes_rejects_non_positive_counts(count):
    from random_quote.quotes import get_random_quotes

    with pytest.raises(ValueError):
        get_random_quotes(count, random.Random(1))


@pytest.mark.parametrize("count", [2.5, True, "3"])
def test_random_quotes_rejects_non_integer_counts(count):
    from random_quote.quotes import get_random_quotes

    with pytest.raises(TypeError):
        get_random_quotes(count, random.Random(1))


def test_random_quotes_never_repeat_back_to_back_across_passes():
    from random_quote.quotes import get_random_quotes

    for seed in range(50):
        selected = get_random_quotes(len(QUOTES) * 3 + 1, random.Random(seed))
        assert all(a != b for a, b in zip(selected, selected[1:]))


def test_search_quotes_matches_the_author_too():
    assert search_quotes("random quote generator") == QUOTES
    assert search_quotes("generator") == QUOTES


def test_cli_daily_date_previews_that_days_quote(capsys):
    assert main(["--daily", "--date", "2026-11-07"]) == 0
    expected = get_daily_quote(date(2026, 11, 7))
    assert capsys.readouterr().out == format_quote(expected) + "\n"


@pytest.mark.parametrize(
    "argv",
    [
        ["--date", "2026-11-07"],
        ["--list", "--date", "2026-11-07"],
        ["--daily", "--date", "07-11-2026"],
        ["--daily", "--date", "2026-02-30"],
    ],
)
def test_cli_rejects_date_without_daily_or_invalid_dates(argv):
    with pytest.raises(SystemExit) as excinfo:
        main(argv)
    assert excinfo.value.code == 2


def test_cli_plain_prints_only_quote_text(capsys):
    assert main(["--seed", "5", "--count", "2", "--plain"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 2
    assert all(line in {quote.text for quote in QUOTES} for line in lines)
    assert main(["--list", "--plain"]) == 0
    assert capsys.readouterr().out.splitlines() == [q.text for q in QUOTES]


def test_cli_rejects_plain_with_json():
    with pytest.raises(SystemExit) as excinfo:
        main(["--plain", "--json"])
    assert excinfo.value.code == 2


def test_package_runs_with_python_dash_m():
    src = Path(__file__).resolve().parents[1] / "src"
    env = {**os.environ, "PYTHONPATH": str(src)}
    result = subprocess.run(
        [sys.executable, "-m", "random_quote", "--seed", "5", "--plain"],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout.strip() in {quote.text for quote in QUOTES}


def test_quote_as_dict():
    quote = Quote("Keep going.", "Test Author")
    assert quote.as_dict() == {"text": "Keep going.", "author": "Test Author"}
