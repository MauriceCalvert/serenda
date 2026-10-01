"""realizer.spun_breath_filter: the candidate filters of a phrase breath's roles, at source (the BR design's S5.3).

Each role kind keeps the family's positions to what it may sound, the family's order kept: the hold the root; the
landing its member (the lower part the root; the upper the third then the root, the tonic alone at a full comma),
never the pitch just played; a carry never the held root, its thinning resolution the tonic, a comma's last the
leading tone, its last before an upper landing a step from a landing tone in compass, the note before the leading tone
within `LEADING_TONE_APPROACH` of one, a carried principal's on-beat note a chord tone off the runner's pitch class
with the landing's own tone last. The leading tone is admitted at a comma's last carried onset. MUST REJECT: an empty
filter (an AssertionError naming the role, the window and the fix, never the unfiltered set); an on-beat chord tone on
the runner's pitch class; the landing's tone ranked before another chord tone.
"""
from fractions import Fraction

import pytest

from realizer.spun_breath import BreathRole
from realizer.spun_breath_filter import admitted, filtered
from common.constants_breath import (
    BREATH_LAST_LEADING_TONE,
    BREATH_LAST_STEP,
    BREATH_ROLE_CARRY,
    BREATH_ROLE_HOLD,
    BREATH_ROLE_LAND,
)
from realizer.spun_breath_segments import Segment
from realizer.spun_request import SpunWindow
from realizer.spun_vertical import spun_onset
from tests.breath_window_fixture import C3, C5, COMMA, G5, HOLDS, PLAIN, THINNING, a_breath_window, a_touch

_F = Fraction
_ONSET = _F(5, 4)


def _role(kind: str, *, first: bool = False, last: bool = False, penult: bool = False, chord: bool = False,
          ends_on: str | None = None, avoid_root: bool = False, opens_on_tonic: bool = False) -> BreathRole:
    """A role of *kind*; *ends_on* is its segment's `last` (what the segment's last onset must be)."""
    segment = Segment(start=_F(1), end=_F(3, 2), kind=kind, last=ends_on, avoid_root=avoid_root,
                      opens_on_tonic=opens_on_tonic)
    return BreathRole(kind=kind, segment=segment, end=_F(3, 2), first=first, last=last, penult=penult, chord=chord)


def _keep(window: SpunWindow, role: BreathRole, positions: list[int], prev_pos: int | None = None) -> list[int]:
    return filtered(window=window, onset=_ONSET, role=role, positions=positions, prev_pos=prev_pos)


_LOWER = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=True, base_pos=C3)
_UPPER = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=False, base_pos=C5)
_V_UPPER = a_breath_window(touch=a_touch(kind=COMMA, mode=HOLDS), runner_above=False, base_pos=G5,
                           bounds=(_F(1), _F(3, 2)))


def check_a_hold_keeps_the_root() -> None:
    assert _keep(_LOWER, _role(BREATH_ROLE_HOLD), [23, 21, 25, 28, 14]) == [21, 28, 14]


def check_a_lower_landing_keeps_the_root_never_the_pitch_just_played() -> None:
    assert _keep(_LOWER, _role(BREATH_ROLE_LAND), [23, 21, 28, 25]) == [21, 28]
    assert _keep(_LOWER, _role(BREATH_ROLE_LAND), [23, 21, 28, 25], prev_pos=21) == [28]


def check_an_upper_landing_keeps_the_third_then_the_root_and_the_tonic_alone_at_a_full_comma() -> None:
    assert _keep(_UPPER, _role(BREATH_ROLE_LAND), [35, 37, 39, 42, 44]) == [37, 44, 35, 42]
    comma = a_breath_window(touch=a_touch(kind=COMMA, mode=HOLDS), runner_above=False, base_pos=C5,
                            bounds=(_F(3, 2), _F(2)))
    assert _keep(comma, _role(BREATH_ROLE_LAND), [35, 37, 39, 42]) == [35, 42]


def check_a_comma_carry_never_sounds_the_held_root_and_ends_on_the_leading_tone() -> None:
    """Over the held G the carry avoids every G; its last note is a B (the dominant's third)."""
    middle = _role(BREATH_ROLE_CARRY, avoid_root=True, ends_on=BREATH_LAST_LEADING_TONE)
    assert _keep(_V_UPPER, middle, [39, 40, 41, 46]) == [40, 41]
    assert _keep(_V_UPPER, _role(BREATH_ROLE_CARRY, last=True, avoid_root=True, ends_on=BREATH_LAST_LEADING_TONE),
                 [39, 40, 41, 48]) == [41, 48]


def check_the_thinning_resolution_is_the_tonic_though_the_carry_avoids_the_root() -> None:
    w = a_breath_window(touch=a_touch(kind=THINNING, mode=HOLDS), runner_above=False, base_pos=C5,
                        bounds=(_F(5, 4), _F(2)))
    role = _role(BREATH_ROLE_CARRY, first=True, opens_on_tonic=True, avoid_root=True, ends_on=BREATH_LAST_STEP)
    assert _keep(w, role, [35, 36, 37, 42]) == [35, 42]


def check_the_last_note_before_an_upper_landing_is_a_step_from_a_landing_tone() -> None:
    """The upper landing tone is E: D5 and F5 step to E5, C5 and G5 do not."""
    assert _keep(_UPPER, _role(BREATH_ROLE_CARRY, last=True, ends_on=BREATH_LAST_STEP), [35, 36, 38, 39]) == [36, 38]


def check_the_note_before_the_leading_tone_reaches_it_by_step_or_from_the_tonics_upper_step() -> None:
    """The leading tones in compass are B4 (34) and B5 (41): A5 below B5, C6 and D6 above it reach B5; E5 and E6 do
    not reach either."""
    role = _role(BREATH_ROLE_CARRY, penult=True, ends_on=BREATH_LAST_LEADING_TONE, avoid_root=True)
    assert _keep(_V_UPPER, role, [37, 40, 42, 43, 44]) == [40, 42, 43]


def _sounding(pitch: int) -> SpunWindow:
    return a_breath_window(touch=a_touch(kind=PLAIN), runner_above=False, base_pos=C5,
                           runner_notes=((_F(1), _F(1, 2), pitch, 1),))


def check_a_carried_on_beat_note_is_a_chord_tone_off_the_runners_pitch_class_the_landing_tone_last() -> None:
    """Must reject: the runner's pitch class on the beat (E under a runner's E4; G under its G3); the landing's own
    tone (E) ranked before another chord tone."""
    chord = _role(BREATH_ROLE_CARRY, chord=True)
    assert _keep(_sounding(64), chord, [35, 37, 38, 39, 42]) == [35, 39, 42]
    got = _keep(_sounding(55), chord, [37, 35, 38, 39, 42])
    assert got == [35, 42, 37] and 39 not in got and got.index(37) > got.index(35)


def check_an_empty_filter_refuses_and_names_the_fix() -> None:
    """Must reject: a hold with no root among its candidates -- never the unfiltered set."""
    with pytest.raises(AssertionError, match=r"window \(2, 0\) onset 5/4: .*hold.*never sound the unfiltered set"):
        _keep(_LOWER, _role(BREATH_ROLE_HOLD), [23, 25])


def check_the_leading_tone_is_admitted_at_a_commas_last_carried_onset() -> None:
    """The family's order keeps its own ranks, the leading tones it lacks appended; its candidates gain them in
    position order; any other role is untouched."""
    onset = spun_onset(window=_V_UPPER, j=0, onsets=(_ONSET,), end=_F(3, 2))
    lt = _role(BREATH_ROLE_CARRY, last=True, ends_on=BREATH_LAST_LEADING_TONE)
    assert admitted(onset=onset, role=lt, positions=[41, 39, 37], ranked=True) == [41, 39, 37, 34]
    assert admitted(onset=onset, role=lt, positions=[41, 39, 37], ranked=False) == [34, 37, 39, 41]
    assert admitted(onset=onset, role=_role(BREATH_ROLE_LAND), positions=[41, 39], ranked=True) == [41, 39]
    assert admitted(onset=onset, role=None, positions=[41, 39], ranked=False) == [41, 39]
