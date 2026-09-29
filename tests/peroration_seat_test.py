"""The peroration stretto's pinned seat -- ruling (a) of 2026-09-23 (fingerprints_w2_devices.md
S4.4a): the leader aims at the highest level its voice has entered at, the follower a double octave
away, and the instrument band still outranks both."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import EntrySpec
from common.testing.dto_builders import a_entry_spec, a_instrument, a_pair, a_scoring
from planner.entry_planner_lines import _fit_and_assign
from planner.entry_planner_octaves import _degree_octave_midi
from planner.peroration_seat import PinnedSeat, peroration_seat
from tests.formed_scoring import formed

_PAIR = a_pair()           # subject [1, 2, 3, 1] in C: its first note is the key's tonic


def _entry(*, lead: int, octave: int, key: str = "C", treatment: str = "statement") -> EntrySpec:
    return a_entry_spec(local_key=key, lead_voice=lead, treatment=treatment,
                        octaves={lead: [octave], 1 - lead: [octave - 1]})


def _first_midi(*, octaves: dict[int, list[int]], voice: int) -> int:
    return _degree_octave_midi(degree=_PAIR.subject_degrees[0], octave=octaves[voice][0], key="C")


def check_the_seat_aims_at_the_lead_voices_highest_subject_entry() -> None:
    """C4 in C, then G4 in G: the highest level voice 0 has entered at is G4 (67). The other voice's
    higher entry and voice 0's inversion are not its subject levels."""
    entries = [
        _entry(lead=0, octave=4),                        # C4 = 60
        _entry(lead=1, octave=6),                        # voice 1's, not the lead's
        _entry(lead=0, octave=4, key="G"),               # G4 = 67
        _entry(lead=0, octave=5, treatment="inversion"),  # the inverted subject: not a level
    ]
    seat = peroration_seat(entries=entries, lead_voice=0, pair=_PAIR, treatment="stretto")
    assert seat == PinnedSeat(lead_first=67, spread=24)


def check_a_tonal_answer_counts_at_the_seat_the_planner_gave_it() -> None:
    """The exposition's tonal answer was seated by the same arithmetic (the subject's first degree
    at its first octave in its local key), so its level counts, though its head SOUNDS at the
    fourth. It is the only entry the sinfonia's middle voice may lead before the peroration."""
    answer = replace(_entry(lead=0, octave=6), key_windows=((Fraction(0), "C"), (Fraction(1, 4), "G")))
    seat = peroration_seat(entries=[_entry(lead=0, octave=4), answer], lead_voice=0, pair=_PAIR,
                           treatment="stretto")
    assert seat is not None and seat.lead_first == 84


def check_only_the_self_stretto_peroration_is_pinned() -> None:
    entries = [_entry(lead=0, octave=4)]
    for treatment in ("statement", "mirror_stretto", "inversion"):
        assert peroration_seat(entries=entries, lead_voice=0, pair=_PAIR, treatment=treatment) is None


def check_a_lead_voice_that_led_no_subject_entry_is_refused() -> None:
    """Must reject: the exposition gives every voice an entry, so a peroration led by a voice with
    none behind it means the plan lost one."""
    with pytest.raises(AssertionError, match="led no subject entry"):
        peroration_seat(entries=[_entry(lead=1, octave=3)], lead_voice=0, pair=_PAIR,
                        treatment="stretto")


def _fit(*, register: dict[int, tuple[int, int]], lead_target: int | None, scoring=None) -> dict[int, int]:
    """The seat `_fit_and_assign` gives lead 0 and follower 1 on keyboard_2 (the follower's side is the
    formation's, `Formation.partner_side`: below the upper part), the scoring's hand-built instruments and
    pinned bands kept."""
    _fitted, octaves = _fit_and_assign(
        treatment="stretto", pair=_PAIR, key="C", register=register, lead_voice=0, cs_voice=1,
        scoring=formed(scoring if scoring is not None else a_scoring(), formation="keyboard_2"), bar=1,
        cs_anchor=24 if lead_target is not None else 9, lead_target=lead_target)
    return {v: _first_midi(octaves=octaves, voice=v) for v in (0, 1)}


def check_a_pinned_seat_puts_the_follower_a_double_octave_below() -> None:
    """Unpinned, the follower's first clean anchor sits an octave below the leader (the "smeared
    doubling" Bob heard); pinned, the leader opens on its aim and the follower two octaves down."""
    register = {0: (60, 76), 1: (40, 55)}
    assert _fit(register=register, lead_target=None) == {0: 72, 1: 60}
    assert _fit(register=register, lead_target=74) == {0: 72, 1: 48}


def check_the_arc_window_does_not_clamp_a_pinned_aim() -> None:
    """Must reject the clamp: a post-climax arc window of (48, 55) would pull the aim to at most a
    fifth above it (62, C4). The aim is the piece's own measured seat, so the leader reaches C5."""
    assert _fit(register={0: (48, 55), 1: (36, 47)}, lead_target=72)[0] == 72


def check_the_instrument_band_outranks_a_pinned_aim() -> None:
    """A band whose ceiling is E5 (76) cannot hold the subject from C6: the leader keeps C5 although
    the aim is C6 (84). No band is relaxed for the seat."""
    scoring = a_scoring(assignments={
        0: a_instrument(name="rh", sounding_low=53, sounding_high=89, tessitura_high=76),
        1: a_instrument(name="lh", sounding_low=29, sounding_high=65),
    })
    assert _fit(register={0: (60, 76), 1: (40, 55)}, lead_target=84, scoring=scoring)[0] == 72
