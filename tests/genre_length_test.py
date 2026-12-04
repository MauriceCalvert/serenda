"""The debt draw's two routes (planner_authority_specs.md S4.3b, fixtures S14.1b).

Two routes, no third state -- and the "no third state" gate is NOT here: `bars_range`
arrives already resolved by `_genre_length_bounds`, which asserts the form is known. These
fixtures exercise only the branch this module owns: mined CDF, or the resolved range.

`_GENRE` is a placeholder, never a real genre name: this module treats the genre as an
opaque dictionary key, so pinning a name from `data/genres/` would assert nothing and
would break the moment the roster changed.

The mined route takes the FINAL cadence's own span off the drawn piece total (#0346), not
the retired S5.3 close budget (lead-in + departure + resolution): the close the engine appends
is the final.
"""
import pytest

from common.constants import MIN_BODY_BARS
from planner.genre_length import draw_debt_body_bars, parse_genre_lengths

_CORPUS: dict = {"schema": "canonical", "db_label": "canonical.db",
                 "derivations": ["load@2.0.0@2026-08-03T17:58:17"]}
_GENRE: str = "placeholder_genre"
# A two-bar final close (a retrieved Bach final, or the standard template close).
_FINAL_BARS: int = 2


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
        got = draw_debt_body_bars(genre=_GENRE, seed=seed, final_bars=_FINAL_BARS,
                                  lengths=lengths, bars_range=(30, 40), authored=False)
        assert got == 40 - _FINAL_BARS, (seed, got)


def check_an_unmined_genre_falls_to_the_authored_range() -> None:
    """Inside the authored range ITSELF, and reproducible for a given seed.

    GENRE_BARS_RANGE is a BODY range (S4.3b), so nothing is subtracted: these are
    authored numbers nobody measured, and reading them as body bars is length-neutral --
    the close appends on top as new music.
    """
    lengths = _unmined()
    kw = dict(genre=_GENRE, final_bars=_FINAL_BARS, lengths=lengths, bars_range=(30, 40), authored=False)
    for seed in range(1000, 1100):
        got = draw_debt_body_bars(seed=seed, **kw)
        assert 30 <= got <= 40, (seed, got)
    assert draw_debt_body_bars(seed=1000, **kw) == draw_debt_body_bars(seed=1000, **kw)


def check_the_authored_route_needs_no_final_span_at_all() -> None:
    """Only the MINED route is a piece total, so only it needs the final's span. Passing None
    must be legal on the authored route."""
    got = draw_debt_body_bars(genre=_GENRE, seed=1000, final_bars=None,
                              lengths=_unmined(), bars_range=(30, 40), authored=False)
    assert 30 <= got <= 40, got


def check_the_mined_route_refuses_a_missing_final_span() -> None:
    """The other half: a mined genre's drawn total IS a piece total, so the final's span is not
    optional there and the coupling stays loud."""
    with pytest.raises(AssertionError, match="PIECE total"):
        draw_debt_body_bars(genre=_GENRE, seed=1000, final_bars=None,
                            lengths=_pinned_at_40(), bars_range=(30, 40), authored=False)


def check_the_authored_route_is_held_to_the_body_floor() -> None:
    """The close-independent floor survives on both routes."""
    with pytest.raises(AssertionError, match="MIN_BODY_BARS"):
        draw_debt_body_bars(genre=_GENRE, seed=1000, final_bars=None, lengths=_unmined(),
                            bars_range=(2, 2), authored=False)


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
    """The mined counts are whole Bach movements INCLUDING their own closes, so the appended
    final comes off the drawn number: 40 pinned, a 3-bar final, body 37 -- and the piece the
    close engine then appends (body + final) is exactly the drawn 40."""
    got = draw_debt_body_bars(genre=_GENRE, seed=1000, final_bars=3,
                              lengths=_pinned_at_40(), bars_range=(30, 40), authored=False)
    assert got == 37, got
    assert got + 3 == 40


def check_a_body_below_the_floor_is_rejected() -> None:
    """A drawn total the close would eat is fatal, naming both terms and the floor."""
    tiny = parse_genre_lengths(data=_file(counts={_GENRE: 96},
                                          lengths={_GENRE: [[9, 1.0]]}),
                               source="genre_length.yaml")
    with pytest.raises(AssertionError, match="MIN_BODY_BARS"):
        draw_debt_body_bars(genre=_GENRE, seed=1000, final_bars=_FINAL_BARS, lengths=tiny,
                            bars_range=(30, 40), authored=False)
    assert MIN_BODY_BARS == 8


def check_a_genre_file_range_outranks_a_mined_population_of_the_same_name() -> None:
    """The mined table pins the genre at 40; a genre file that authors (12, 14) draws inside its own range, and the
    same call without the authored flag still draws the mined 40 (the four-voice fugue drew 155-182 bars from Bach's
    143 fugues after its rename to `fugue`)."""
    for seed in range(1000, 1050):
        got = draw_debt_body_bars(genre=_GENRE, seed=seed, final_bars=_FINAL_BARS, lengths=_pinned_at_40(),
                                  bars_range=(12, 14), authored=True)
        assert 12 <= got <= 14, (seed, got)
    assert draw_debt_body_bars(genre=_GENRE, seed=1000, final_bars=_FINAL_BARS, lengths=_pinned_at_40(),
                               bars_range=(12, 14), authored=False) == 40 - _FINAL_BARS
