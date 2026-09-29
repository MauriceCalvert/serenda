"""The repetition invariant (operator ruling 2026-08-14): a shape may repeat once
transposed, but the 3rd consecutive bar must change BOTH melody and rhythm.

Falsifiable: the checker MUST flag a run of >2 bars identical on either axis (rhythm
profile, or transposition-invariant contour), and MUST NOT flag a legal two-bar
transposed repeat or a bar that changes by the third.
"""

import re
from dataclasses import replace
from fractions import Fraction

import pytest

from functools import partial

from checker import piece_checker
from checker.pair_scope import PAIR_DEFAULT
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = partial(piece_checker.check_piece, pairs=PAIR_DEFAULT)
from checker.repetition_invariant import (
    BarShape,
    RepetitionFault,
    contour_of,
    repetition_faults,
)
from common.domain import Note
from common.testing.dto_builders import a_brief, a_figuration_spec, a_plan, a_scoring, a_textured
from driver_pipeline import _runner_by_bar


def _bar_notes(
    *, bar: int, pitches: tuple[int, ...], dur: Fraction, voice: int = 0,
) -> list[Note]:
    """A run filling the start of `bar` (1-based) with equal-`dur` notes in `voice`."""
    base: Fraction = Fraction(bar - 1)          # bar_length = 1 whole note in 4/4
    return [
        Note(pitch=p, onset=base + i * dur, duration=dur, voice=voice, degree=1)
        for i, p in enumerate(pitches)
    ]

_16: Fraction = Fraction(1, 16)
_8: Fraction = Fraction(1, 8)
_4: Fraction = Fraction(1, 4)
_R4_16: tuple[Fraction, ...] = (_16, _16, _16, _16)


def check_contour_is_transposition_invariant() -> None:
    """A transposed line has the identical contour -- that is the whole point."""
    assert contour_of((60, 64, 67, 72)) == contour_of((67, 71, 74, 79)) == (4, 3, 5)


def check_flags_uniform_rhythm_run() -> None:
    """Three bars of the same rhythm profile, even with different melodies -> the
    measured prelude fault (82% sixteenths). Rhythm axis only."""
    shapes = {0: [
        BarShape(1, contour_of((60, 64, 67, 72)), _R4_16),
        BarShape(2, contour_of((60, 62, 64, 65)), _R4_16),
        BarShape(3, contour_of((67, 64, 60, 55)), _R4_16),
    ]}
    faults = repetition_faults(shapes)
    assert faults == [RepetitionFault(voice=0, axis="rhythm", start_bar=1, run=3)], faults


def check_flags_transposed_contour_run() -> None:
    """Three bars of the same contour (transposed repeats), even with different
    rhythms -> melody axis only."""
    c = contour_of((60, 62, 64))
    shapes = {0: [
        BarShape(1, c, (_8, _8, _8)),
        BarShape(2, c, (_16, _16, _16)),
        BarShape(3, c, (_4, _4, _4)),
    ]}
    faults = repetition_faults(shapes)
    assert faults == [RepetitionFault(voice=0, axis="melody", start_bar=1, run=3)], faults


def check_allows_two_bar_transposed_repeat() -> None:
    """B1 and one transposed repeat B1+1 are legal; B1+2 changes both axes."""
    c = contour_of((60, 64, 67))
    r = (_8, _8, _8)
    shapes = {0: [
        BarShape(1, c, r),
        BarShape(2, c, r),                                   # transposed/literal repeat: allowed
        BarShape(3, contour_of((60, 62, 60)), (_4, _4, _4)),  # both melody and rhythm change
    ]}
    assert repetition_faults(shapes) == []


def check_a_change_on_only_one_axis_still_breaks_that_axis_run() -> None:
    """If the 3rd bar keeps the rhythm but changes melody, the rhythm run still
    flags -- 'change melody AND rhythm' means neither axis may be constant over 3."""
    shapes = {0: [
        BarShape(1, contour_of((60, 62, 64, 65)), _R4_16),
        BarShape(2, contour_of((60, 62, 64, 65)), _R4_16),
        BarShape(3, contour_of((72, 70, 68, 67)), _R4_16),   # melody changed, rhythm did NOT
    ]}
    faults = repetition_faults(shapes)
    assert faults == [RepetitionFault(voice=0, axis="rhythm", start_bar=1, run=3)], faults


def check_different_note_count_breaks_the_run() -> None:
    """A bar with a different number of notes has different-length tuples, so it can
    never match -- a genuine change breaks the run."""
    shapes = {0: [
        BarShape(1, contour_of((60, 62, 64, 65)), _R4_16),
        BarShape(2, contour_of((60, 62, 64, 65)), _R4_16),
        BarShape(3, contour_of((60, 62, 64)), (_16, _16, _16)),   # 3 notes, not 4
    ]}
    assert repetition_faults(shapes) == []


def check_voices_are_independent() -> None:
    """A run in one voice does not implicate the other."""
    shapes = {
        0: [BarShape(1, (3,), (_8, _8)), BarShape(2, (3,), (_8, _8))],   # 2 bars: legal
        1: [BarShape(1, (2,), _R4_16), BarShape(2, (5,), _R4_16),
            BarShape(3, (-3,), _R4_16)],                                 # rhythm run of 3
    }
    faults = repetition_faults(shapes)
    assert faults == [RepetitionFault(voice=1, axis="rhythm", start_bar=1, run=3)], faults


def check_reports_the_whole_run_length() -> None:
    """A ten-bar unbroken sixteenth stream is one fault naming the full run."""
    shapes = {0: [BarShape(b, contour_of((60, 62, 64, 65)), _R4_16) for b in range(1, 11)]}
    faults = repetition_faults(shapes)
    # melody is also constant here, so both axes flag; each names run=10 from bar 1.
    assert {(f.axis, f.run, f.start_bar) for f in faults} == {
        ("rhythm", 10, 1), ("melody", 10, 1),
    }, faults


# --- integration: the check is wired into check_piece as a non-gating WARNING ---


def check_piece_spares_idiomatic_uniform_rhythm() -> None:
    """Three bars of one rhythm but DIFFERENT contours -> no warning. Uniform rhythm
    under a moving contour is Bach's defining prelude technique (calibration 2026-08-14);
    the rhythm axis is corpus-refuted and excluded from the live check."""
    notes = (
        _bar_notes(bar=1, pitches=(60, 64, 67, 72), dur=_16)
        + _bar_notes(bar=2, pitches=(60, 62, 64, 65), dur=_16)
        + _bar_notes(bar=3, pitches=(67, 64, 60, 55), dur=_16)
    )
    faults = _check_piece(notes=notes, metre=(4, 4))
    assert [f for f in faults if f.kind == "bar_shape_repeat"] == [], faults


def check_piece_flags_repeated_lead_contour_as_a_warning() -> None:
    """Three bars of the same contour (transposed) in the lead -> exactly one warning."""
    notes = (
        _bar_notes(bar=1, pitches=(60, 64, 67, 72), dur=_16)
        + _bar_notes(bar=2, pitches=(62, 66, 69, 74), dur=_16)   # transposed: same contour
        + _bar_notes(bar=3, pitches=(64, 68, 71, 76), dur=_16)   # transposed again: run of 3
    )
    faults = _check_piece(notes=notes, metre=(4, 4))
    repeats = [f for f in faults if f.kind == "bar_shape_repeat"]
    assert len(repeats) == 1, faults
    assert repeats[0].severity == "warning", repeats[0]


def check_piece_ignores_accompaniment_contour_repetition() -> None:
    """Only the LEAD (highest mean pitch) is checked: a repeating lower arpeggio while
    the upper voice varies its contour draws no warning (BWV 846's lower voices are a
    fixed shape for 32 bars -- idiomatic)."""
    upper = (                                                    # lead: contour varies each bar
        _bar_notes(bar=1, pitches=(72, 76, 79, 84), dur=_16, voice=0)
        + _bar_notes(bar=2, pitches=(72, 74, 76, 77), dur=_16, voice=0)
        + _bar_notes(bar=3, pitches=(79, 76, 72, 67), dur=_16, voice=0)
    )
    lower = (                                                    # accompaniment: same contour x3
        _bar_notes(bar=1, pitches=(48, 52, 55), dur=_16, voice=1)
        + _bar_notes(bar=2, pitches=(50, 54, 57), dur=_16, voice=1)
        + _bar_notes(bar=3, pitches=(52, 56, 59), dur=_16, voice=1)
    )
    faults = _check_piece(notes=upper + lower, metre=(4, 4))
    assert [f for f in faults if f.kind == "bar_shape_repeat"] == [], faults


def check_piece_spares_a_varied_lead() -> None:
    """A two-bar transposed repeat then a contour change in the lead -> no warning."""
    notes = (
        _bar_notes(bar=1, pitches=(60, 64, 67, 72), dur=_16)
        + _bar_notes(bar=2, pitches=(62, 66, 69, 74), dur=_16)   # transposed repeat: legal
        + _bar_notes(bar=3, pitches=(60, 62, 60), dur=_8)        # contour changes
    )
    faults = _check_piece(notes=notes, metre=(4, 4))
    assert [f for f in faults if f.kind == "bar_shape_repeat"] == []


# ---- S1.0 C18: the PLANNED runner seat (RQ5) --------------------------------------------------------------------

def _repeats(notes: list[Note], runner_by_bar: dict[int, int] | None = None) -> list[tuple[int, int]]:
    """(voice, start bar) of every bar_shape_repeat warning."""
    return [(f.voices[0], int(f.onset) + 1) for f in _check_piece(notes=notes, metre=(4, 4), runner_by_bar=runner_by_bar)
            if f.kind == "bar_shape_repeat"]


def _varied_upper(bars: range) -> list[Note]:
    shapes = ((72, 76, 79, 84), (72, 74, 76, 77), (79, 76, 72, 67), (84, 79, 76, 72))
    return [n for b in bars for n in _bar_notes(bar=b, pitches=shapes[(b - 1) % 4], dur=_16, voice=0)]


def _repeating(voice: int, bars: range, base: int) -> list[Note]:
    """One contour, transposed up a tone each bar."""
    return [n for b in bars for n in _bar_notes(bar=b, pitches=tuple(base + 2 * b + d for d in (0, 4, 7)), dur=_16,
                                                 voice=voice)]


def check_no_runner_map_is_heads_highest_lead() -> None:
    """None reproduces HEAD: the repeating LOWER voice is not the highest, so nothing is warned."""
    notes = _varied_upper(range(1, 5)) + _repeating(1, range(1, 5), 40)
    assert _repeats(notes) == _repeats(notes, None) == []


def check_a_bass_led_run_is_warned_only_with_the_map() -> None:
    """The plan seats the LOWER voice as runner (a bass-led turn): its repeating contour is the lead's, warned
    once -- where the highest-mean rule looked at the varied upper voice and saw nothing."""
    notes = _varied_upper(range(1, 5)) + _repeating(1, range(1, 5), 40)
    assert _repeats(notes, {b: 1 for b in range(1, 5)}) == [(1, 1)]


def check_a_run_never_crosses_a_runner_change() -> None:
    """RQ5, across a swap: two bars of one contour in v0's turn, two more of the SAME contour in v1's -- four
    bars of one shape, but no run crosses the hand-over, so nothing is warned. Three inside one turn are."""
    swap = _repeating(0, range(1, 3), 60) + _repeating(1, range(3, 5), 36) + _varied_upper(range(3, 5)) + [
        n for b in (1, 2) for n in _bar_notes(bar=b, pitches=(40, 45, 41), dur=_8, voice=1)]
    assert _repeats(swap, {1: 0, 2: 0, 3: 1, 4: 1}) == []
    three = _repeating(0, range(1, 4), 60) + _repeating(1, range(1, 4), 36)
    assert _repeats(three, {1: 0, 2: 0, 3: 0}) == [(0, 1)]


def check_an_unplanned_bar_is_not_audited_and_breaks_the_run() -> None:
    """Bars outside every planned span (the close) are not audited: a run of four with bar 3 unplanned is two
    runs of one and two, and warns nothing."""
    notes = _repeating(0, range(1, 5), 60) + _repeating(1, range(1, 5), 36)
    assert _repeats(notes, {1: 0, 2: 0, 3: 0, 4: 0}) == [(0, 1)]
    assert _repeats(notes, {1: 0, 2: 0, 4: 0}) == []


@pytest.mark.parametrize("runner_by_bar", [{1: 0, 2: 1}, {1: 0, 5: 0}, {0: 0}], ids=["silent runner", "past the piece",
                                                                                   "bar 0"])
def check_a_runner_map_the_notes_cannot_bear_is_refused(runner_by_bar: dict[int, int]) -> None:
    """Must-reject: a runner that sounds nothing in ITS bar (v1 sounds in bar 1, not in bar 2 -- a check of
    "the voice sounds somewhere" would pass it), and a key outside the piece."""
    notes = _repeating(0, range(1, 3), 60) + _bar_notes(bar=1, pitches=(40, 43), dur=_8, voice=1)
    with pytest.raises(AssertionError, match="sounds nothing in it"):
        _repeats(notes, runner_by_bar)


def _textured(*, start: int, runner: int):
    """A two-bar spun-gesture span led by part *runner*, its texture planned as `plan_texture` stamps it."""
    return a_textured(spec=replace(a_figuration_spec(start_bar=start, bars=2, lead_part=runner),
                                   figure_family="spun_gesture"), scoring=a_scoring())


def check_the_driver_keys_the_map_on_the_briefs_texture_not_figurations() -> None:
    """A genre with no texture preset (the canon Forms carry figurations and no texture) keeps HEAD's rule
    (None); a texture preset's spans map each bar to its texture's runner."""
    bare = a_figuration_spec(start_bar=1, bars=2)
    assert _runner_by_bar(plan=a_plan(figurations=[bare]), brief=a_brief()) is None
    textured = a_plan(figurations=[_textured(start=1, runner=0), _textured(start=3, runner=1)])
    assert _runner_by_bar(plan=textured, brief=a_brief()) is None   # keyed on the brief, never the spans
    assert _runner_by_bar(plan=textured, brief=replace(a_brief(), texture="runner_companions_2v")) == {
        1: 0, 2: 0, 3: 1, 4: 1}


def check_a_texture_preset_with_an_unplanned_span_is_refused() -> None:
    """Must-reject (S1.0 C21): planner.texture_plan stamps every span of a spun-path Form, so a bare span there
    is a planner fault, never a span the warning silently reads by the old rule."""
    plan = a_plan(figurations=[a_figuration_spec(start_bar=1, bars=2), _textured(start=3, runner=1)])
    with pytest.raises(AssertionError, match=re.escape("the spans at bars [1] carry no planned texture")):
        _runner_by_bar(plan=plan, brief=replace(a_brief(), texture="runner_companions_2v"))

