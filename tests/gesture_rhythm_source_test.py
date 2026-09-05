"""The subject composer's RHYTHM SOURCE (spec S1.2/S2.3): the invention constants kept exactly,
the canon table drawn from within its own shares, and every corruption of that table refused (E007).

The canon draws are exercised against a HAND table injected into the loader's cache, so these
fixtures neither read the committed mine nor depend on the corpus.
"""

import random
from fractions import Fraction

import pytest

from counterpoint import gesture_rhythm_table as grt
from counterpoint.duration_window import default_window
from counterpoint.gesture_rhythm import RhythmSource

_MINIM_SHARE = 0.4
_REST_SHARE = 0.5


def _table(*, minim: float = _MINIM_SHARE, rest: float = _REST_SHARE,
           long_share: dict | None = None, rest_share: dict | None = None) -> dict:
    return {"classes": {"simple": {"canonic": {
        "movements": 9,
        "two_bar_window": {"with_minim": minim, "with_quarter": 0.8, "with_rest": rest},
        "long_value_share": long_share or {"1/4": 0.7, "1/2": 0.3},
        "rest_length_share": rest_share or {"1/4": 0.5, "1/8": 0.5},
    }}}}


def _install(monkeypatch, doc: dict) -> None:
    """Serve `doc` in place of the committed mine: these fixtures test the DRAW and the loader's
    refusals, not the corpus, and must not move when the corpus is re-mined (E008)."""
    monkeypatch.setattr(grt, "_document", lambda: doc)


def _canon(monkeypatch, doc: dict | None = None) -> RhythmSource:
    _install(monkeypatch, doc or _table())
    return RhythmSource(name="canon", metre=(4, 4))


# ---- the invention source is the old constants, for every rng --------------------------------

def check_the_invention_source_is_constant() -> None:
    """Every non-canon caller must be byte-identical: window (1/4, 1/4), a 4-cell breath and a
    4-cell close arrival, whatever the rng."""
    source = RhythmSource(name="inventions", metre=(4, 4))
    draws = [source.draw(rng=random.Random(seed)) for seed in range(50)]
    assert all(d.window == default_window() for d in draws)
    assert all((d.breath_cells, d.close_final_cells, d.rest_cells) == (4, 4, 0) for d in draws)


def check_an_unknown_source_refuses_naming_the_legal_ones() -> None:
    with pytest.raises(AssertionError, match="unknown subject_rhythm_source"):
        RhythmSource(name="preludes", metre=(4, 4))


# ---- the canon source draws inside its own table ---------------------------------------------

def check_the_canon_minim_share_lands_within_the_table_value(monkeypatch) -> None:
    source = _canon(monkeypatch)
    draws = [source.draw(rng=random.Random(seed)) for seed in range(200)]
    minims = sum(1 for d in draws if d.window.longest == Fraction(1, 2)) / len(draws)
    assert abs(minims - _MINIM_SHARE) < 0.1


def check_every_canon_draw_is_window_legal_and_on_the_sixteenth_grid(monkeypatch) -> None:
    source = _canon(monkeypatch)
    for seed in range(200):
        drawn = source.draw(rng=random.Random(seed))
        assert drawn.window.unit == Fraction(1, 16)
        held = drawn.breath_cells * drawn.window.unit
        arrival = drawn.close_final_cells * drawn.window.unit
        assert held <= drawn.window.longest and arrival <= drawn.window.longest


def check_the_canon_rest_share_lands_within_the_table_value(monkeypatch) -> None:
    source = _canon(monkeypatch)
    draws = [source.draw(rng=random.Random(seed)) for seed in range(200)]
    rests = sum(1 for d in draws if d.rest_cells) / len(draws)
    assert abs(rests - _REST_SHARE) < 0.1


def check_a_rest_never_silences_the_whole_breath(monkeypatch) -> None:
    """The breath is a NOTE that stops early, not a hole: it must still sound for one cell."""
    source = _canon(monkeypatch, _table(rest=1.0, rest_share={"1": 1.0}))
    for seed in range(50):
        drawn = source.draw(rng=random.Random(seed))
        assert 0 <= drawn.rest_cells < drawn.breath_cells


# ---- the table's own refusals (E007) ---------------------------------------------------------

def check_an_insufficient_class_refuses_rather_than_falling_back(monkeypatch) -> None:
    _install(monkeypatch, {"classes": {"simple": {"canonic": {"insufficient_n": True,
                                                              "movements": 2}}}})
    with pytest.raises(AssertionError, match="too few movements"):
        RhythmSource(name="canon", metre=(4, 4)).draw(rng=random.Random(0))


def check_an_absent_class_refuses_naming_the_classes_it_has(monkeypatch) -> None:
    _install(monkeypatch, _table())
    with pytest.raises(AssertionError, match="has no metre class"):
        RhythmSource(name="canon", metre=(12, 8)).draw(rng=random.Random(0))


def check_a_share_that_does_not_sum_to_one_refuses(monkeypatch) -> None:
    _install(monkeypatch, _table(long_share={"1/4": 0.5, "1/2": 0.2}))
    with pytest.raises(AssertionError, match="shares sum to"):
        RhythmSource(name="canon", metre=(4, 4)).draw(rng=random.Random(0))


def check_a_value_off_the_cell_grid_refuses(monkeypatch) -> None:
    _install(monkeypatch, _table(long_share={"1/4": 0.5, "1/24": 0.5}))
    with pytest.raises(AssertionError, match="off the composer's"):
        RhythmSource(name="canon", metre=(4, 4)).draw(rng=random.Random(0))
