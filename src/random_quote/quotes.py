"""Quote data and random selection helpers."""

from dataclasses import dataclass
from datetime import date
import random


@dataclass(frozen=True)
class Quote:
    """A quote and its attribution."""

    text: str
    author: str

    def __post_init__(self) -> None:
        text = self.text.strip()
        author = self.author.strip()
        if not text:
            raise ValueError("quote text must not be blank")
        if not author:
            raise ValueError("quote author must not be blank")
        object.__setattr__(self, "text", text)
        object.__setattr__(self, "author", author)

    def as_dict(self) -> dict[str, str]:
        """Return the quote as a plain dictionary, for JSON output."""
        return {"text": self.text, "author": self.author}


QUOTES = (
    Quote("Start where you are. Use what you have. Do what you can.", "Random Quote Generator"),
    Quote("Small steps taken consistently can lead to remarkable progress.", "Random Quote Generator"),
    Quote("A clear goal turns effort into direction.", "Random Quote Generator"),
    Quote("Progress matters more than perfection.", "Random Quote Generator"),
    Quote("The best time to begin is the moment you decide to begin.", "Random Quote Generator"),
    Quote("Keep learning, keep building, and keep moving forward.", "Random Quote Generator"),
    Quote("Difficult work becomes manageable when you take it one step at a time.", "Random Quote Generator"),
    Quote("Consistency gives small actions the power to become big results.", "Random Quote Generator"),
    Quote("Focus is a superpower in a world full of noise.", "Random Quote Generator"),
    Quote("Done is better than perfect when you are still learning.", "Random Quote Generator"),
    Quote("Your future self is built by what you repeat today.", "Random Quote Generator"),
    Quote("Curiosity turns ordinary days into experiments.", "Random Quote Generator"),
    Quote("Ship small, learn fast, and improve steadily.", "Random Quote Generator"),
    Quote("Attention is the rarest resource you own, so spend it deliberately.", "Random Quote Generator"),
)


def get_random_quote(rng: random.Random | None = None) -> Quote:
    """Return a randomly selected quote.

    An optional random number generator makes selection deterministic in tests
    and allows callers to control randomness when needed.
    """
    generator = rng if rng is not None else random
    return generator.choice(QUOTES)


def get_random_quotes(count: int, rng: random.Random | None = None) -> list[Quote]:
    """Return count quotes with no repeats until the collection runs out.

    Quotes are drawn in shuffled passes through the collection, so asking
    for several quotes never prints the same one twice until every quote
    has appeared once, and the same quote never appears twice in a row
    where one pass ends and the next begins.
    """
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count must be an integer")
    if count < 1:
        raise ValueError("count must be at least 1")
    generator = rng if rng is not None else random
    selected: list[Quote] = []
    while len(selected) < count:
        take = min(count - len(selected), len(QUOTES))
        batch = generator.sample(QUOTES, take)
        if selected and len(QUOTES) > 1 and batch[0] == selected[-1]:
            if len(batch) > 1:
                batch[0], batch[1] = batch[1], batch[0]
            else:
                batch = [generator.choice([q for q in QUOTES if q != selected[-1]])]
        selected.extend(batch)
    return selected


def search_quotes(query: str) -> tuple[Quote, ...]:
    """Return quotes whose text or author contains the query, ignoring case.

    Repeated whitespace in the query is collapsed, and a blank query
    matches nothing.
    """
    normalized = " ".join(query.split()).casefold()
    if not normalized:
        return ()
    return tuple(
        quote
        for quote in QUOTES
        if normalized in quote.text.casefold()
        or normalized in quote.author.casefold()
    )


def format_quote(quote: Quote) -> str:
    """Format a quote for terminal output."""
    return f'"{quote.text}"\n— {quote.author}'


def get_daily_quote(day: date | None = None) -> Quote:
    """Return the quote of the day for a date.

    The selection is deterministic: the same date always returns the same
    quote, and the choice cycles through the whole collection.
    """
    chosen_day = day if day is not None else date.today()
    return QUOTES[chosen_day.toordinal() % len(QUOTES)]
