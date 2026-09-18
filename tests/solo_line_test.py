"""The solo line (S1): one voice admitted, its plan material drawn, its figure seated, its clef read.

The Form is `solo_line` -- ONE sounding voice carrying its own harmony (cello_prelude.md S8.1).
These are the S1 gates: what the resolver now admits, what the model's plan material does with the
promoted data, and what a solo part's staff does with a low line. Every refusal ships the input it
must reject (E007); the figure itself is a skeleton until S4 and is tested only for its seat.
"""
from __future__ import annotations

import random

import pytest

from composition_model.solo_line_body import (bar_figure, bar_onsets, draw_model_plan, model_bars,
                                              model_plans, walk_degrees)
from fractions import Fraction
from output.score_types import NotatedNote
from output.staff_assign import assign_staves

_CELLO_LOW, _CELLO_HIGH = 36, 74          # data/instruments/cello.yaml
_MODELS = "cello_prelude"


def check_a_one_voice_count_is_admitted() -> None:
    """The one hard refusal S1 lifts: `voice_count: 1` (cello_prelude.md S4)."""
    from brief.brief_resolver_genre import _validate_core
    metre, voices, form, _model = _validate_core(
        merged={"metre": [4, 4], "voice_count": 1, "form": "solo_line"})
    assert (list(metre), voices, form) == ([4, 4], 1, "solo_line")


@pytest.mark.parametrize("voice_count", [0, 5, -1, None])
def check_a_voice_count_outside_one_to_four_still_refuses(voice_count) -> None:
    from brief.brief_resolver_genre import _validate_core
    with pytest.raises(ValueError, match="voice_count must be"):
        _validate_core(merged={"metre": [4, 4], "voice_count": voice_count, "form": "solo_line"})


def check_the_models_are_the_major_ones_the_ruling_admits() -> None:
    """Ruling R5: the 1008 minor model waits for an ear pass, so the directory holds two."""
    plans = model_plans(slice_name=_MODELS)
    assert [p["identity"]["bwv"] for p in plans] == ["1007", "1009"]
    assert [model_bars(plan=p) for p in plans] == [42, 88]


def check_a_model_directory_that_is_a_path_refuses() -> None:
    for name in ("../models", "cello_prelude/..", ".", ".."):
        with pytest.raises(AssertionError, match="plain directory name"):
            model_plans(slice_name=name)


def check_a_missing_model_directory_refuses() -> None:
    with pytest.raises(AssertionError, match="no model directory"):
        model_plans(slice_name="no_such_slice")


def check_one_model_is_drawn_per_piece_and_the_draw_is_stable() -> None:
    """Ruling R4: a piece follows ONE model. The same seed draws the same one every call."""
    drawn = [draw_model_plan(slice_name=_MODELS, rng=random.Random(seed)) for seed in range(8)]
    again = [draw_model_plan(slice_name=_MODELS, rng=random.Random(seed)) for seed in range(8)]
    assert [d["identity"]["bwv"] for d in drawn] == [a["identity"]["bwv"] for a in again]
    assert len({d["identity"]["bwv"] for d in drawn}) == 2, "both models must be reachable"


def check_the_walk_states_one_root_per_bar_from_the_promoted_grammar() -> None:
    degrees = walk_degrees(bars=40, rng=random.Random(3))
    assert len(degrees) == 40, "one chord per bar (S2.2)"
    assert degrees[0] == 1, "the walk opens on the tonic"
    assert all(1 <= d <= 7 for d in degrees)
    assert walk_degrees(bars=40, rng=random.Random(3)) == degrees, "the walk is seeded"


def check_a_walk_of_no_bars_refuses() -> None:
    with pytest.raises(AssertionError, match="at least one bar"):
        walk_degrees(bars=0, rng=random.Random(1))


def check_the_figure_is_seated_inside_the_instrument_band() -> None:
    for degree in range(1, 8):
        figure = bar_figure(degree=degree, key="C", notes_per_bar=4, rising=True,
                            low=_CELLO_LOW, high=_CELLO_HIGH)
        midis = [m for m, _d in figure]
        assert _CELLO_LOW <= min(midis) and max(midis) <= _CELLO_HIGH
        assert [d for _m, d in figure][0] == degree, "the figure opens on its own root"
        assert midis == sorted(midis), "a rising figure rises"


def check_a_falling_figure_is_the_rising_one_reversed() -> None:
    up = bar_figure(degree=1, key="G", notes_per_bar=4, rising=True, low=_CELLO_LOW, high=_CELLO_HIGH)
    down = bar_figure(degree=1, key="G", notes_per_bar=4, rising=False,
                      low=_CELLO_LOW, high=_CELLO_HIGH)
    assert list(down) == list(reversed(up))


def check_a_figure_wider_than_the_band_refuses() -> None:
    """A band too narrow for the whole bar is a seat that cannot be made, not a note to clip."""
    with pytest.raises(AssertionError, match="does not fit"):
        bar_figure(degree=1, key="C", notes_per_bar=8, rising=True, low=60, high=64)


def check_the_onsets_divide_the_bar() -> None:
    onsets = bar_onsets(bar=3, bar_length=Fraction(1), notes_per_bar=4)
    assert onsets == (Fraction(2), Fraction(9, 4), Fraction(5, 2), Fraction(11, 4))


def _line(midis: list[int]) -> tuple[NotatedNote, ...]:
    for m in midis:
        assert m % 12 == 0, f"these fixtures spell C naturals only, got midi {m}"
    return tuple(
        NotatedNote(onset=Fraction(i), duration=Fraction(1), bar=i + 1, voice=0, is_rest=False,
                    midi=m, letter="C", alter=0, octave=m // 12 - 1,
                    tie_start=False, tie_stop=False, degree=1)
        for i, m in enumerate(midis)
    )


def _solo_clef(midis: list[int]) -> str:
    notes = _line(midis)
    assignment = assign_staves(
        notes=notes, scoring=None, policy="single_staff", split=60, hysteresis=0,
        min_dwell=None, ledger_limit=0, geometry=None)
    marked = [c for c in assignment.clef_here if c is not None]
    assert len(marked) == 1, "a solo part marks exactly one opening clef"
    return marked[0]


def check_a_low_solo_part_reads_in_bass_clef() -> None:
    """A cello line (C2-G4, median around F3) on a treble staff is permanent ledger lines."""
    assert _solo_clef([36, 48, 48, 60]) == "bass"    # C2, C3, C3, C4: median C3


def check_a_high_solo_part_still_reads_in_treble_clef() -> None:
    """The violin case, unchanged by the 2026-09-18 register reading."""
    assert _solo_clef([60, 72, 72, 84]) == "treble"  # C4, C5, C5, C6: median C5
