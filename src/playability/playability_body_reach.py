"""A body's REACH: a keyboard's hands at a stated span (`body_reach`), whether one player's actuators can hold a
vertical (`body_can_hold`), and the consort voices' sounding compasses the canon's seat test reads
(`voice_compasses`).

What is left of the former vertical veto after the parts core's K1 (nvoice_parts.md S9.1 S91): the veto
itself, its body-name reach loader (a body is a formation id now, not an instrument-file stem) and the
narrowest-compass reader had no production caller and were deleted. `body_reach` is the reach machinery of the
S2 `playability_inner_seat.inner_seat_reach`, moved here at the parts core's K8 without its "inner seat" framing
(S9.1 S46): it judges a keyboard's hands at a SPAN THE CALLER STATES. The kept S0 census tools pass R8's ruled
span, `common.constants_texture.R8_HAND_SPAN`, its one home until KB3 moves it into the keyboard formation's
`hand_span` (S47), when the reach is read off the formation's body.
"""
from __future__ import annotations

import dataclasses
import itertools

from common.constants import INSTRUMENTS_DIR
from playability.playability_reach_model import ActuatorReach, InstrumentReach
from playability.playability_schema_loader import load_instrument_reach

_HAND_METHOD: str = "span"   # the reach method of a keyboard hand (playability_reach_model.VALID_REACH_METHODS)
_KEYBOARD_HANDS_MIN: int = 2   # a keyboard declares two or more actuators, its hands (mix.consort_stereo.is_keyboard)


def body_reach(*, instrument: str, hand_span: int) -> InstrumentReach:
    """*instrument*'s reach (its file stem under data/instruments/) with every hand's span set to *hand_span*.

    A hand span is a KEYBOARD hand's. A keyboard is an instrument declaring two or more actuators, its hands (the
    test `mix.consort_stereo.is_keyboard` and the brief resolver read), and a hand reaches by `span`. Anything else
    is refused by name, never handed a span it cannot use: a bow's string geometry or a wind's one breath has no
    hand span, and the harp's single `span` actuator is its two hands' whole spread, not one hand's stretch."""
    assert isinstance(hand_span, int) and not isinstance(hand_span, bool) and hand_span > 0, (
        f"body_reach: hand_span {hand_span!r} must be a positive semitone count")
    reach = load_instrument_reach(INSTRUMENTS_DIR / f"{instrument}.yaml")
    others = [(a.name, a.method) for a in reach.actuators if a.method != _HAND_METHOD]
    assert len(reach.actuators) >= _KEYBOARD_HANDS_MIN and not others, (
        f"body_reach: {instrument} declares {[(a.name, a.method) for a in reach.actuators]}; a hand span is a "
        f"keyboard hand's -- {_KEYBOARD_HANDS_MIN} or more actuators, each a {_HAND_METHOD!r} hand -- and only a "
        f"keyboard hand has a span to set to {hand_span}. Judge the body on a keyboard instrument")
    return dataclasses.replace(
        reach, actuators=tuple(dataclasses.replace(a, span=hand_span) for a in reach.actuators))


def body_can_hold(pitches: tuple[int, ...], reach: InstrumentReach) -> bool:
    """Can this physical instrument's actuators hold `pitches` together?

    Brute-force feasibility: try every assignment of pitches to actuators
    and accept if any one is legal for all actuators at once. Verticals are
    a handful of notes over one or two actuators, so the search is tiny.
    A single note is trivially holdable (the #0074 range gate owns whether
    it is in compass; this seam owns simultaneity)."""
    if len(pitches) <= 1:
        return True
    n_act: int = len(reach.actuators)
    for assignment in itertools.product(range(n_act), repeat=len(pitches)):
        groups: list[list[int]] = [[] for _ in range(n_act)]
        for pitch, act_idx in zip(pitches, assignment):
            groups[act_idx].append(pitch)
        if all(
            reach.actuators[i].can_hold(tuple(groups[i]))
            for i in range(n_act)
        ):
            return True
    return False


def voice_compasses(instrumentation: tuple[str, ...]) -> list[tuple[int, int]]:
    """The absolute (lo, hi) sounding compass of each consort voice, in instrumentation
    order (A006: reach the instrument through its data file).

    Each instrumentation voice rides one monophonic body whose single actuator's
    sounding range is its hard playable compass (#0074). The subject is stated
    in every voice (and as an octave answer), so the seat test (#0098) reads
    every voice's absolute range, not only the narrowest's width."""
    assert instrumentation, "voice_compasses: instrumentation must name at least one instrument"
    compasses: list[tuple[int, int]] = []
    for name in instrumentation:
        reach: InstrumentReach = load_instrument_reach(
            INSTRUMENTS_DIR / f"{name}.yaml"
        )
        assert len(reach.actuators) == 1, (
            f"voice_compasses: a consort voice rides ONE monophonic actuator, "
            f"but {reach.name!r} has {len(reach.actuators)}; instrumentation is for "
            f"single-line instruments"
        )
        actuator: ActuatorReach = reach.actuators[0]
        compasses.append((actuator.lo, actuator.hi))
    return compasses
