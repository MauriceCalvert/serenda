"""The solo line (S1): one voice admitted, its frame drawn from the slice its genre names, its clef read.

The Form is `solo_line` -- ONE sounding voice carrying its own harmony (cello_prelude.md S8.1).
These are the S1 gates: what the resolver now admits, how a piece's plan material is drawn -- a FRAME from
the slice every roster genre on the Form names (`docs/Tier3_Design/cello_prelude_passage.md` S5.5: the model
files it once drew from are gone) -- and what a solo part's staff does with a low line. Every refusal ships the
input it must reject (E007). The walk is tested in solo_line_walk_test.py, the frame in solo_line_frame_test.py
and the line itself in solo_line_passage_test.py.
"""
from __future__ import annotations

import pytest

from composition_model.solo_line_frame import drawn_frame
from fractions import Fraction
from output.score_types import NotatedNote
from output.staff_assign import assign_staves
from tests.solo_line_frame_fixtures import GENRES, PassageGenre, each_genre

_SEEDS = range(8)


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


def check_a_slice_that_is_a_path_refuses() -> None:
    """The genre's `plan_models:` is one folder name; a path through it is refused before any file is read."""
    for name in ("../grammars", f"{GENRES[0].slice}/..", "a\\b", ".", ".."):
        with pytest.raises(AssertionError, match="plain directory name"):
            drawn_frame(slice_name=name, seed=_SEEDS[0], mode="major")


def check_a_missing_slice_refuses() -> None:
    with pytest.raises(AssertionError, match="no grammars directory"):
        drawn_frame(slice_name="no_such_slice", seed=_SEEDS[0], mode="major")


@pytest.mark.parametrize("genre", each_genre())
def check_one_frame_is_drawn_per_piece_and_the_draw_is_stable(genre: PassageGenre) -> None:
    """A piece draws ONE frame from its genre's slice: the same seed draws the same frame on every call, and the
    seeds reach more than one."""
    mode = next(iter(genre.expected.combinations)).mode
    drawn = [drawn_frame(slice_name=genre.slice, seed=seed, mode=mode) for seed in _SEEDS]
    assert drawn == [drawn_frame(slice_name=genre.slice, seed=seed, mode=mode) for seed in _SEEDS]
    assert len({(d.metre, d.timing, d.head) for d in drawn}) > 1, "one frame for every seed: the pools draw nothing"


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
        min_dwell=None, ledger_limit=0, geometry=None, planned_homes=None)
    marked = [c for c in assignment.clef_here if c is not None]
    assert len(marked) == 1, "a solo part marks exactly one opening clef"
    return marked[0]


def check_a_low_solo_part_reads_in_bass_clef() -> None:
    """A cello line (C2-G4, median around F3) on a treble staff is permanent ledger lines."""
    assert _solo_clef([36, 48, 48, 60]) == "bass"    # C2, C3, C3, C4: median C3


def check_a_high_solo_part_still_reads_in_treble_clef() -> None:
    """The violin case, unchanged by the 2026-09-18 register reading."""
    assert _solo_clef([60, 72, 72, 84]) == "treble"  # C4, C5, C5, C6: median C5
