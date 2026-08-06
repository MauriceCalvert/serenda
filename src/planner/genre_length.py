"""The debt draw: a MINED genre length, not an authored range (S4.3b).

`GENRE_BARS_RANGE`'s tuples -- invention (30, 40), prelude (30, 40), fugue (44, 52) -- are
AUTHORED NUMBERS NOBODY MEASURED. The same canonical population that gave the close its
length carries a bar count per movement per genre, so replacing the range with a mined
distribution makes every piece's length a corpus fact for the first time.

**What this is, and is not.** It is a better INPUT. It is NOT the conversion: a length
drawn up front is still a number decided before the music, which every planner downstream
still carves. R1's statement is *piece length is an OUTPUT*, and this does not deliver
that. It is the transitional route for a model that has not yet converted, and
`_LENGTH_DEBT_MODELS` remains the list of who still owes the real thing.

**Inverse-CDF, not mean-plus-jitter.** A mean with randomness around it is a symmetric
model laid over a skewed distribution -- R4b's exact objection. Bar counts are skewed the
same way as close lengths: a long tail upward, a hard floor below.
"""
import random
from dataclasses import dataclass
from pathlib import Path

import yaml

from axis_draw.axis_artefact import CorpusStampFields, parse_corpus_stamp
from close.close_length import ClosePlan, inverse_cdf
from common.constants import HULL_MIN_POPULATION, MIN_BODY_BARS, SEED_FORM_BARS_SALT

GENRE_LENGTH_PATH: Path = (
    Path(__file__).resolve().parents[2] / "data" / "grammars" / "genre_length.yaml"
)
_TOP_KEYS: frozenset[str] = frozenset({"corpus", "counts", "lengths"})
_CACHE: dict[str, "GenreLengths"] = {}


@dataclass(frozen=True)
class GenreLengths:
    """Per-genre empirical distributions of PIECE total bars, from the canonical corpus."""

    corpus: CorpusStampFields
    cdfs:   dict[str, tuple[tuple[int, float], ...]]   # genre -> (bars, cumulative), ascending
    counts: dict[str, int]                             # genre -> movements behind its CDF


def _cdf(*, raw: object, genre: str, source: str) -> tuple[tuple[int, float], ...]:
    assert isinstance(raw, list) and raw, f"{source}: {genre}'s lengths must be non-empty"
    out: list[tuple[int, float]] = []
    for entry in raw:
        assert isinstance(entry, list) and len(entry) == 2, (
            f"{source}: each {genre} row must be [bars, cumulative], got {entry!r}")
        out.append((int(entry[0]), float(entry[1])))
    for (prev_bars, prev_mass), (bars, mass) in zip(out, out[1:]):
        assert bars > prev_bars, f"{source}: {genre}'s cdf is not ascending in bars at {bars}"
        assert mass >= prev_mass, f"{source}: {genre}'s cumulative mass falls at {bars}"
    assert abs(out[-1][1] - 1.0) < 1e-6, (
        f"{source}: {genre}'s last cumulative is {out[-1][1]}, not 1")
    return tuple(out)


def parse_genre_lengths(*, data: object, source: str) -> GenreLengths:
    """Pure parse+validate. A genre with too few movements is not mined AT ALL.

    `counts[g] >= HULL_MIN_POPULATION` for every genre carried, so a thin genre is absent
    from the file rather than present with a distribution nobody should trust -- and
    absent means the authored route, explicitly.
    """
    assert isinstance(data, dict), f"{source}: genre lengths must be a mapping"
    assert set(data) == _TOP_KEYS, (
        f"{source}: unknown or missing span(s) {sorted(set(data) ^ _TOP_KEYS)}; legal set "
        f"is exactly {sorted(_TOP_KEYS)}")
    counts_raw = data["counts"]
    lengths_raw = data["lengths"]
    assert isinstance(counts_raw, dict) and isinstance(lengths_raw, dict), (
        f"{source}: counts and lengths must both be mappings")
    counts = {str(g): int(n) for g, n in counts_raw.items()}
    cdfs = {str(g): _cdf(raw=raw, genre=str(g), source=source)
            for g, raw in lengths_raw.items()}
    assert set(cdfs) <= set(counts), (
        f"{source}: genre(s) {sorted(set(cdfs) - set(counts))} carry a distribution with "
        f"no movement count behind it")
    for genre in sorted(cdfs):
        assert counts[genre] >= HULL_MIN_POPULATION, (
            f"{source}: {genre} carries a distribution backed by {counts[genre]} "
            f"movements, below HULL_MIN_POPULATION ({HULL_MIN_POPULATION}); a thin genre "
            f"is omitted from this file and takes the authored route instead")
    return GenreLengths(corpus=parse_corpus_stamp(raw=data["corpus"], source=source),
                        cdfs=cdfs, counts=counts)


def load_genre_lengths(*, path: Path = GENRE_LENGTH_PATH) -> GenreLengths:
    """Load the mined per-genre lengths. Cached one entry per path per process."""
    key: str = str(path)
    if key in _CACHE:
        return _CACHE[key]
    assert path.is_file(), (
        f"genre lengths not found: {path}. Regenerate with "
        f"`python tools/mine_genre_length.py`")
    _CACHE[key] = parse_genre_lengths(data=yaml.safe_load(path.read_text(encoding="utf-8")),
                                      source=str(path))
    return _CACHE[key]


def draw_debt_body_bars(*, genre: str, seed: int, close: ClosePlan, lengths: GenreLengths,
                        bars_range: tuple[int, int],
                        authored: dict[str, tuple[int, int]]) -> int:
    """The body length for a model that has not yet converted (S4.2 case (c)).

    Two routes, no third state, and neither is a fallback: a mined CDF where one exists,
    the authored range otherwise. Both are declared, enumerated and equally valid
    transitional states; neither repairs the other's failure, and the authored table
    shrinks entry by entry as genres are mined.

    *authored* is `formal_planner.GENRE_BARS_RANGE`, passed rather than imported: S4.3b's
    body names that table directly, but `formal_planner` imports THIS module, so reading
    it back would be a cycle. It is a required argument, never defaulted, so route two's
    assertion can never be skipped by omission.
    """
    rng = random.Random(seed + SEED_FORM_BARS_SALT)
    if genre in lengths.cdfs:
        total: int = inverse_cdf(cdf=lengths.cdfs[genre], u=rng.random())
    else:
        assert genre in authored, (
            f"{genre} has neither a mined length distribution nor an authored "
            f"GENRE_BARS_RANGE entry. Mine it with `python tools/mine_genre_length.py` "
            f"(already mined: {sorted(lengths.cdfs)}), or add an authored range. There "
            f"is no third route and no default length")
        total = rng.randint(*bars_range)
    # The mined CDF is over whole Bach movements, which include their own closes, so the
    # drawn number is a PIECE total and the close's bars come off it. Same meaning --bars
    # carries (S4.4).
    body: int = total - close.span_bars
    assert body >= MIN_BODY_BARS, (
        f"{genre}: a drawn total of {total} bars less the close's {close.span_bars} "
        f"leaves a body of {body}, below MIN_BODY_BARS ({MIN_BODY_BARS})")
    return body
