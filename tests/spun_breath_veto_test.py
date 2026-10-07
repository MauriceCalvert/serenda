"""realizer.spun_breath_veto: G's breath veto beside the family's D013 veto (the BR design's S5.3), reading the part's
own previous planned note -- G's pick in the window, else its seed -- and never searching for a pitch.

MUST REJECT: a landing that repeats the pitch just played; an upper landing not a step from its previous note (in the
window, or across it from the seed); a leading tone outside `LEADING_TONE_APPROACH` of its previous note (a tritone,
an octave, a repeat; in the window or from the seed); a thinning comma's tonic at the arrival not a step from the leading tone; an on-beat carried
note forming a METRIC-class pair with the runner one beat back (`is_metric_parallel_pair`, read). MUST PASS: the
landing an octave from the pitch just played; a step into an upper landing; the leading tone by step or from the
tonic's upper step; an oblique octave re-voicing (outside the class); any onset without a role.
"""
from fractions import Fraction

import pytest

from realizer.spun_breath import BreathRole
from common.constants_breath import BREATH_LAST_LEADING_TONE, BREATH_LAST_STEP, BREATH_ROLE_CARRY, BREATH_ROLE_LAND
from realizer.spun_breath_segments import Segment
from realizer.spun_breath_veto import breath_vetoed, metric_member
from realizer.spun_request import SpunOnset, SpunWindow
from realizer.spun_vertical import spun_onset
from tests.breath_window_fixture import C3, C5, COMMA, G5, HOLDS, PLAIN, THINNING, a_breath_window, a_note, a_touch

_F = Fraction
_FIRST, _HERE = _F(1), _F(5, 4)


def _role(kind: str, *, first: bool = False, last: bool = False, chord: bool = False, ends_on: str | None = None,
          step_in: bool = False, opens_on_tonic: bool = False) -> BreathRole:
    segment = Segment(start=_F(1), end=_F(3, 2), kind=kind, last=ends_on, step_in=step_in,
                      opens_on_tonic=opens_on_tonic)
    return BreathRole(kind=kind, segment=segment, end=_F(3, 2), first=first, last=last, penult=False, chord=chord)


def _onsets(window: SpunWindow) -> tuple[SpunOnset, SpunOnset]:
    times = (_FIRST, _HERE)
    return (spun_onset(window=window, j=0, onsets=times, end=_HERE),
            spun_onset(window=window, j=1, onsets=times, end=_F(3, 2)))


def _vetoed(window: SpunWindow, role: BreathRole | None, prev: int | None, pos: int) -> bool:
    first, here = _onsets(window)
    return breath_vetoed(onset=here, role=role, picks=() if prev is None else ((first, prev),), pos=pos)


_LOWER = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=True, base_pos=C3)
_UPPER = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=False, base_pos=C5)


def check_a_landing_never_repeats_the_pitch_just_played() -> None:
    assert _vetoed(_LOWER, _role(BREATH_ROLE_LAND), prev=21, pos=21)
    assert not _vetoed(_LOWER, _role(BREATH_ROLE_LAND), prev=21, pos=28)


def check_an_upper_landing_is_reached_by_step_in_the_window_or_from_the_seed() -> None:
    land = _role(BREATH_ROLE_LAND, step_in=True)
    assert _vetoed(_UPPER, land, prev=39, pos=37) and not _vetoed(_UPPER, land, prev=38, pos=37)
    seeded = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=False, base_pos=C5,
                             prev_second=(a_note(onset=_F(7, 8), pitch=79),))
    stepped = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=False, base_pos=C5,
                              prev_second=(a_note(onset=_F(7, 8), pitch=77),))
    assert _vetoed(seeded, land, prev=None, pos=37) and not _vetoed(stepped, land, prev=None, pos=37)
    assert not _vetoed(_UPPER, land, prev=None, pos=37)


_V = a_breath_window(touch=a_touch(kind=COMMA, mode=HOLDS), runner_above=False, base_pos=G5, bounds=(_F(1), _F(3, 2)))
_LT = _role(BREATH_ROLE_CARRY, last=True, ends_on=BREATH_LAST_LEADING_TONE)


@pytest.mark.parametrize("prev", [40, 42, 43], ids=["A5 a step below", "C6 the tonic above", "D6 the tonic's step"])
def check_the_leading_tone_is_reached_by_step_or_from_the_tonics_upper_step(prev: int) -> None:
    assert not _vetoed(_V, _LT, prev=prev, pos=41)


@pytest.mark.parametrize("prev", [38, 48, 41, 37], ids=["F5 a tritone", "B6 an octave", "B5 a repeat", "E5 a 4th"])
def check_a_leading_tone_reached_otherwise_is_vetoed(prev: int) -> None:
    assert _vetoed(_V, _LT, prev=prev, pos=41)


@pytest.mark.parametrize(("seed", "vetoed"), [(81, False), (86, False), (77, True), (83, True)],
                         ids=["A5 a step below", "D6 the tonic's step", "F5 a tritone", "B5 a repeat"])
def check_a_leading_tone_opening_its_window_is_reached_from_the_seed(seed: int, vetoed: bool) -> None:
    # The leading tone as the window's first pick: its previous note is the part's seed (the BR design's S5.3, "the
    # part's previous note"), held to the same approach positions.
    seeded = a_breath_window(touch=a_touch(kind=COMMA, mode=HOLDS), runner_above=False, base_pos=G5,
                             bounds=(_F(1), _F(3, 2)), prev_second=(a_note(onset=_F(7, 8), pitch=seed),))
    assert _vetoed(seeded, _LT, prev=None, pos=41) is vetoed
    assert not _vetoed(_V, _LT, prev=None, pos=41)                    # no seed: nothing to reach it from


def check_the_thinning_resolution_rises_by_step_from_the_leading_tone() -> None:
    w = a_breath_window(touch=a_touch(kind=THINNING, mode=HOLDS), runner_above=False, base_pos=C5,
                        bounds=(_F(1), _F(2)))
    resolution = _role(BREATH_ROLE_CARRY, first=True, opens_on_tonic=True, ends_on=BREATH_LAST_STEP)
    assert not _vetoed(w, resolution, prev=34, pos=35)
    assert _vetoed(w, resolution, prev=32, pos=35)


def _over(runner: tuple[tuple[Fraction, Fraction, int, int], ...]) -> SpunWindow:
    return a_breath_window(touch=a_touch(kind=PLAIN), runner_above=False, base_pos=C5, runner_notes=runner)


def _member(window: SpunWindow, role: BreathRole | None, prev: int | None, pos: int) -> bool:
    first, here = _onsets(window)
    return metric_member(onset=here, role=role, picks=() if prev is None else ((first, prev),), pos=pos)


def check_an_on_beat_carried_note_reads_its_metric_member_as_a_fault_never_a_veto() -> None:
    """G4 over C4 then A4 over D4 a beat later: parallel fifths, both moved -- a member; C5 over D4 is a tenth. From the
    seed alone the same pair is a member. An oblique octave re-voicing (C5 then C6 over a held C4) is no member. Must
    reject the member VETOED (a warning kind, a cost since 2026-10-07)."""
    moving = _over(((_F(1), _F(1, 4), 60, 1), (_F(5, 4), _F(1, 4), 62, 2)))
    chord = _role(BREATH_ROLE_CARRY, chord=True)
    assert _member(moving, chord, prev=32, pos=33) and not _member(moving, chord, prev=32, pos=35)
    assert not _vetoed(moving, chord, prev=32, pos=33)
    seeded = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=False, base_pos=C5,
                             runner_notes=((_F(1), _F(1, 4), 60, 1), (_F(5, 4), _F(1, 4), 62, 2)),
                             prev_second=(a_note(onset=_F(1), pitch=67, duration=_F(1, 4)),))
    assert _member(seeded, chord, prev=None, pos=33)
    held = _over(((_F(1), _F(1, 2), 60, 1),))
    assert not _member(held, chord, prev=35, pos=42)
    assert not _member(moving, None, prev=32, pos=33), "off a carried note, no member is read"


def check_an_onset_without_a_role_is_never_vetoed_by_the_breath() -> None:
    assert not _vetoed(_LOWER, None, prev=21, pos=21)
