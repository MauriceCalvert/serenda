"""The debt draw's two routes (planner_authority_specs.md S4.3b, fixtures S14.1b).

Two routes, no third state -- and the "no third state" gate is NOT here: `bars_range`
arrives already resolved by `_genre_length_bounds`, which asserts the form is known. These
fixtures exercise only the branch this module owns: mined CDF, or the resolved range.

`_GENRE` is a placeholder, never a real genre name: this module treats the genre as an
opaque dictionary key, so pinning a name from `data/genres/` would assert nothing and
would break the moment the roster changed.
"""
import pytest

from close.close_length import ClosePlan
from common.constants import CLOSE_LEAD_IN_BARS, MIN_BODY_BARS
from planner.genre_length import draw_debt_body_bars, parse_genre_lengths

_CORPUS: dict = {"schema": "canonical", "db_label": "canonical.db",
                 "derivations": ["load@2.0.0@2026-08-03T17:58:17"]}
_GENRE: str = "placeholder_genre"
# lead-in 3 + departure 2 + the resolution bar = 6
_CLOSE: ClosePlan = ClosePlan(bars=2, lead_in_bars=CLOSE_LEAD_IN_BARS)


def _file(*, counts: dict, lengths: dict) -> dict:
    return {"corpus": _CORPUS, "counts": counts, "lengths": lengths}


def _pinned_at_40() -> object:
    """A file whose CDF puts ALL its mass on 40 bars."""
    return parse_genre_lengths(data=_file(counts={_GENRE: 96},
                                          lengths={_GENRE: [[40, 1.0]]}),
                               source="genre_length.yaml")


def _unmined() -> object:
    """The same file with the genre absent from `lengths`."""
    return parse_genre_lengths(data=_file(counts={}, lengths={}),
                               source="genre_length.yaml")


def check_a_mined_genre_draws_from_its_own_distribution() -> None:
    lengths = _pinned_at_40()
    for seed in range(1000, 1100):
        got = draw_debt_body_bars(genre=_GENRE, seed=seed, close=_CLOSE,
                                  lengths=lengths, bars_range=(30, 40))
        assert got == 40 - _CLOSE.span_bars, (seed, got)


def check_an_unmined_genre_falls_to_the_authored_range() -> None:
    """Inside the authored range ITSELF, and reproducible for a given seed.

    GENRE_BARS_RANGE is a BODY range (S4.3b), so nothing is subtracted: these are
    authored numbers nobody measured, and reading them as body bars is length-neutral --
    the close appends on top as new music.
    """
    lengths = _unmined()
    kw = dict(genre=_GENRE, close=_CLOSE, lengths=lengths, bars_range=(30, 40))
    for seed in range(1000, 1100):
        got = draw_debt_body_bars(seed=seed, **kw)
        assert 30 <= got <= 40, (seed, got)
    assert draw_debt_body_bars(seed=1000, **kw) == draw_debt_body_bars(seed=1000, **kw)


def check_the_authored_route_needs_no_close_at_all() -> None:
    """THE fixture that keeps every UNMINED genre composing while `close_shape.yaml` is
    unmineable (#0283): only the MINED route is a piece total, so
    only it needs a close. Passing None must be legal on the authored route."""
    got = draw_debt_body_bars(genre=_GENRE, seed=1000, close=None,
                              lengths=_unmined(), bars_range=(30, 40))
    assert 30 <= got <= 40, got


def check_the_mined_route_refuses_a_missing_close() -> None:
    """The other half: a mined genre's drawn total IS a piece total, so a close is not
    optional there and the coupling stays loud."""
    with pytest.raises(AssertionError, match="PIECE total"):
        draw_debt_body_bars(genre=_GENRE, seed=1000, close=None,
                            lengths=_pinned_at_40(), bars_range=(30, 40))


def check_the_authored_route_is_held_to_the_body_floor() -> None:
    """The close-independent floor survives on both routes."""
    with pytest.raises(AssertionError, match="MIN_BODY_BARS"):
        draw_debt_body_bars(genre=_GENRE, seed=1000, close=None, lengths=_unmined(),
                            bars_range=(2, 2))


def check_a_thin_genre_is_rejected_at_load() -> None:
    """Fifteen is the census size R5 calls unsafe."""
    with pytest.raises(AssertionError, match="HULL_MIN_POPULATION"):
        parse_genre_lengths(data=_file(counts={_GENRE: 15},
                                       lengths={_GENRE: [[32, 1.0]]}),
                            source="genre_length.yaml")


def check_a_distribution_without_a_count_is_rejected() -> None:
    """A distribution with no recorded population is what S17 item 1 already caught."""
    with pytest.raises(AssertionError, match="no movement count"):
        parse_genre_lengths(data=_file(counts={}, lengths={_GENRE: [[40, 1.0]]}),
                            source="genre_length.yaml")


def check_the_drawn_total_is_a_piece_total_not_a_body_total() -> None:
    """The mined counts are whole Bach movements INCLUDING their own closes, so the close
    comes off the drawn number: 40 pinned, span_bars 6, body 34."""
    assert _CLOSE.span_bars == 6
    got = draw_debt_body_bars(genre=_GENRE, seed=1000, close=_CLOSE,
                              lengths=_pinned_at_40(), bars_range=(30, 40))
    assert got == 34, got


def check_a_body_below_the_floor_is_rejected() -> None:
    """A drawn total the close would eat is fatal, naming both terms and the floor."""
    tiny = parse_genre_lengths(data=_file(counts={_GENRE: 96},
                                          lengths={_GENRE: [[8, 1.0]]}),
                               source="genre_length.yaml")
    with pytest.raises(AssertionError, match="MIN_BODY_BARS"):
        draw_debt_body_bars(genre=_GENRE, seed=1000, close=_CLOSE, lengths=tiny,
                            bars_range=(30, 40))
    assert MIN_BODY_BARS == 8
