"""The home steer reads what is finally SOUNDED (weave_home_steer, plan_execute.md S7.3.3).

The must-reject fixtures: an inner part whose time-weighted median sits at C5 (72) a hair over half its time is
priced as drift, because the rest pass may remove up to its breath share from the notes above and the median then
falls a scale step to Bb4 (70), out of the window 71-81 (trio_sonata Cm/1021). A bass whose sub-floor notes the demud
may lift past the window's ceiling is priced too. The must-pass fixtures: the same parts with weight to spare.
"""
from __future__ import annotations

from fractions import Fraction as F

from common.domain_part_homes import PartHome, PartHomes
from weave.weave_demud_reach import liftable
from weave.weave_home_steer import HomeSteer
from weave.weave_note import Placed
from weave.weave_parts import WeaveParts
from weave.weave_rest_pass import breath_share

_PARTS = WeaveParts(order=(0, 1, 2), first=0, foundation=2)
_COMPASS = {0: (60, 88), 1: (55, 84), 2: (34, 69)}


def _steer(*homes: PartHome) -> HomeSteer:
    return HomeSteer(homes=PartHomes(homes=homes), end=F(100), exempt=(), share=breath_share(_PARTS),
                     compass=_COMPASS)


def _held(voice: int, *spans: tuple[int, F]) -> list[Placed]:
    """One note per (pitch, duration), laid end to end."""
    out: list[Placed] = []
    at = F(0)
    for pitch, dur in spans:
        out.append(Placed(pitch=pitch, onset=at, duration=dur, voice=voice, degree=1, role="x", prov="x"))
        at += dur
    return out


_INNER = PartHome(part=1, centre=76, half_width=5)      # window 71-81
_BASS = PartHome(part=2, centre=49, half_width=5)       # window 44-54


def check_breath_share_is_the_longest_breath_over_each_parts_target() -> None:
    share = breath_share(_PARTS)
    assert set(share) == {0, 1, 2}
    assert share[2] > share[1] > share[0] > 0, share     # the bass is chopped shortest, so it loses the most


def check_a_median_one_breath_from_leaving_is_drift() -> None:
    # REJECT: 52% of the inner part's time at 72, 48% at 70 -- the median is 72, inside the window, but clipping
    # 4% of the time above it brings 70 to the median, under 71.
    notes = _held(1, (72, F(52, 100)), (70, F(48, 100)))
    assert _steer(_INNER).drift(notes) > 0.0


def check_a_median_with_weight_to_spare_is_no_drift() -> None:
    notes = _held(1, (72, F(70, 100)), (70, F(30, 100)))
    assert _steer(_INNER).drift(notes) == 0.0


_LOW_BASS = PartHome(part=2, centre=43, half_width=5)   # window 38-48: a lift of 39 sounds 51, above it


def check_a_bass_the_demud_could_lift_past_its_ceiling_is_drift() -> None:
    # REJECT: 60% of the bass's time at 39 (under the muddy floor, liftable), 40% at 45. As it stands its median, 39,
    # is in the window; if the demud lifts the 39s they sound 51 and the median leaves it.
    notes = _held(2, (39, F(3, 5)), (45, F(2, 5)))
    assert liftable(notes[0], _COMPASS) and not liftable(notes[1], _COMPASS)
    assert _steer(_LOW_BASS).drift(notes) > 0.0


def check_a_bass_with_nothing_to_lift_is_read_as_it_stands() -> None:
    notes = _held(2, (45, F(3, 5)), (42, F(2, 5)))      # nothing under the floor: the ceiling reads these notes
    assert _steer(_LOW_BASS).drift(notes) == 0.0
    assert _steer(_BASS).drift(_held(2, (50, F(1)))) == 0.0
