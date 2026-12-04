"""The debt draw: a MINED genre length, not an authored range (S4.3b).

`GENRE_BARS_RANGE`'s tuples -- invention (30, 40), prelude (30, 40), minuet (16, 16) --
are AUTHORED NUMBERS NOBODY MEASURED. The same canonical population that gave the close its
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
from close.close_length import inverse_cdf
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
        f"`python tools/research/mine_genre_length.py`")
    _CACHE[key] = parse_genre_lengths(data=yaml.safe_load(path.read_text(encoding="utf-8")),
                                      source=str(path))
    return _CACHE[key]


def draw_debt_body_bars(*, genre: str, seed: int, final_bars: int | None,
                        lengths: GenreLengths, bars_range: tuple[int, int], authored: bool) -> int:
    """The body length for a model that has not yet converted (S4.2 case (c)).

    Two routes, no third state, and neither is a fallback: a mined CDF where one exists,
    the authored range otherwise. *authored* (the genre FILE states `body_bars_range:`) takes the
    authored route whatever the mined table holds: a genre file is the authority on its own length,
    and a mined population that merely shares its name is not its population (the four-voice fugue,
    renamed from `fugue4`, drew 155-182 bars from Bach's 143 fugues of every kind, five times his
    one-bar-subject keyboard fugues, and its weave ran past 590 s). Both are declared, enumerated and equally valid
    transitional states; neither repairs the other's failure, and the authored table
    shrinks entry by entry as genres are mined.

    *bars_range* arrives already resolved: the authored route has TWO tables --
    `GENRE_BARS_RANGE` and `_FORM_DEFAULT_BARS_RANGE` -- and `_genre_length_bounds`
    resolves through both before calling here. The "no third state" gate lives there,
    where it asserts `form in _FORM_DEFAULT_MIN_BARS`; re-asking it here would answer the
    same question differently, and wrongly, for every form-defaulted genre.
    """
    rng = random.Random(seed + SEED_FORM_BARS_SALT)
    # THE TWO ROUTES YIELD DIFFERENT QUANTITIES, and that is the whole point.
    if genre in lengths.cdfs and not authored:
        # The mined CDF is measured over whole Bach movements, which contain their own
        # closes, so the drawn number is a PIECE total and the appended close comes off it --
        # the same meaning `--bars` carries (S4.4). What comes off is the FINAL cadence's own
        # span (`final_bars`, #0346): the close the engine actually appends, drawn before the
        # body off its own seeded stream, so the piece comes out at exactly the drawn total.
        # The assert keeps the coupling loud: this is the ONLY route that needs the final's
        # span at length time.
        assert final_bars is not None, (
            f"{genre} is mined, so its drawn total is a PIECE total and the final cadence's "
            f"span must be drawn before the body can be derived from it")
        total: int = inverse_cdf(cdf=lengths.cdfs[genre], u=rng.random())
        body: int = total - final_bars
        assert body >= MIN_BODY_BARS, (
            f"{genre}: a drawn total of {total} bars less the {final_bars}-bar final "
            f"close leaves a body of {body}, below MIN_BODY_BARS ({MIN_BODY_BARS})")
        return body
    # GENRE_BARS_RANGE is a BODY range. Declaring it so is free -- its tuples are
    # authored numbers nobody measured, so there is no measurement to contradict -- and
    # it is length-NEUTRAL: read as a piece range, step 2 would make every authored-route
    # genre 5-26 bars shorter than today and step 3 would hand it back, so a step-2-only
    # tree would compose pieces nobody wants and the confirming compose would judge an
    # artefact of the half-migration. As a body range these lengths do not move, and the
    # close APPENDS as new music -- which is what every other section already says.
    body = rng.randint(*bars_range)
    assert body >= MIN_BODY_BARS, (
        f"{genre}: the authored body range gave {body} bars, below MIN_BODY_BARS "
        f"({MIN_BODY_BARS})")
    return body
