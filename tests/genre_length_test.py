"""The debt draw's two routes (planner_authority_specs.md S4.3b, fixtures S14.1b).

Two routes, no third state. The third fixture below is the one that proves route two is a
DECLARED state and not a silent fallback: with no third route, "neither" must be fatal.
"""
import pytest

from close.close_length import ClosePlan
from common.constants import CLOSE_LEAD_IN_BARS, MIN_BODY_BARS
from planner.genre_length import draw_debt_body_bars, parse_genre_lengths

_CORPUS: dict = {"schema": "canonical", "db_label": "canonical.db",
                 "derivations": ["load@2.0.0@2026-08-03T17:58:17"]}
_AUTHORED: dict[str, tuple[int, int]] = {"prelude": (30, 40)}
# lead-in 3 + departure 2 + the resolution bar = 6
_CLOSE: ClosePlan = ClosePlan(bars=2, lead_in_bars=CLOSE_LEAD_IN_BARS)


def _file(*, counts: dict, lengths: dict) -> dict:
    return {"corpus": _CORPUS, "counts": counts, "lengths": lengths}


def _pinned_at_40() -> object:
    """A file whose prelude CDF puts ALL its mass on 40 bars."""
    return parse_genre_lengths(data=_file(counts={"prelude": 96},
                                          lengths={"prelude": [[40, 1.0]]}),
                               source="genre_length.yaml")


def _unmined() -> object:
    """The same file with prelude absent from `lengths`."""
    return parse_genre_lengths(data=_file(counts={}, lengths={}),
                               source="genre_length.yaml")


def check_a_mined_genre_draws_from_its_own_distribution() -> None:
    lengths = _pinned_at_40()
    for seed in range(1000, 1100):
        got = draw_debt_body_bars(genre="prelude", seed=seed, close=_CLOSE,
                                  lengths=lengths, bars_range=(30, 40),
                                  authored=_AUTHORED)
        assert got == 40 - _CLOSE.span_bars, (seed, got)


def check_an_unmined_genre_falls_to_the_authored_range() -> None:
    """Inside the authored range minus the close, and reproducible for a given seed."""
    lengths = _unmined()
    kw = dict(genre="prelude", close=_CLOSE, lengths=lengths, bars_range=(30, 40),
              authored=_AUTHORED)
    for seed in range(1000, 1100):
        got = draw_debt_body_bars(seed=seed, **kw)
        assert 30 - _CLOSE.span_bars <= got <= 40 - _CLOSE.span_bars, (seed, got)
    assert draw_debt_body_bars(seed=1000, **kw) == draw_debt_body_bars(seed=1000, **kw)


def check_a_genre_in_neither_route_is_rejected() -> None:
    """THE fixture that proves route two is declared, not a silent fallback."""
    with pytest.raises(AssertionError, match="mine_genre_length"):
        draw_debt_body_bars(genre="rigaudon", seed=1000, close=_CLOSE,
                            lengths=_unmined(), bars_range=(30, 40), authored=_AUTHORED)


def check_a_thin_genre_is_rejected_at_load() -> None:
    """Fifteen is the census size R5 calls unsafe."""
    with pytest.raises(AssertionError, match="HULL_MIN_POPULATION"):
        parse_genre_lengths(data=_file(counts={"invention": 15},
                                       lengths={"invention": [[32, 1.0]]}),
                            source="genre_length.yaml")


def check_a_distribution_without_a_count_is_rejected() -> None:
    """A distribution with no recorded population is what S17 item 1 already caught."""
    with pytest.raises(AssertionError, match="no movement count"):
        parse_genre_lengths(data=_file(counts={}, lengths={"prelude": [[40, 1.0]]}),
                            source="genre_length.yaml")


def check_the_drawn_total_is_a_piece_total_not_a_body_total() -> None:
    """The mined counts are whole Bach movements INCLUDING their own closes, so the close
    comes off the drawn number: 40 pinned, span_bars 6, body 34."""
    assert _CLOSE.span_bars == 6
    got = draw_debt_body_bars(genre="prelude", seed=1000, close=_CLOSE,
                              lengths=_pinned_at_40(), bars_range=(30, 40),
                              authored=_AUTHORED)
    assert got == 34, got


def check_a_body_below_the_floor_is_rejected() -> None:
    """A drawn total the close would eat is fatal, naming both terms and the floor."""
    tiny = parse_genre_lengths(data=_file(counts={"prelude": 96},
                                          lengths={"prelude": [[8, 1.0]]}),
                               source="genre_length.yaml")
    with pytest.raises(AssertionError, match="MIN_BODY_BARS"):
        draw_debt_body_bars(genre="prelude", seed=1000, close=_CLOSE, lengths=tiny,
                            bars_range=(30, 40), authored=_AUTHORED)
    assert MIN_BODY_BARS == 8
