"""The born-in-compass reservation for the pedal arpeggio (#0298 / #0018).

The cascade and its `cadence_arch` funnel climb to the top rung of a two-octave chord ladder. The
seat must reserve exactly that rung's diatonic offset, or the summit sits above the reserved ceiling
and the born-in-compass guard fires. The reservation is NOT a constant: a triad and a seventh tile
the octave in a different number of rungs (D4), so the top rung lands at a different offset. The
retired fixed reservation was 12, which under-reserved the SEVENTH ladder by one -- exactly the
crash these fixtures pin.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.domain import HarmonicGrid, HarmonicSlot
from common.testing.dto_builders import a_instrument, a_scoring, a_slot
from realizer.realize_arpeggio_seat import rotated_ladder
from realizer.realize_broken_chord import _ARPEGGIO_SPAN_OCTAVES, arpeggio_floor_lift, arpeggio_summit_offset
from realizer.realize_ladder import chord_tone_midi, chord_tone_pos, rungs_per_octave
from register.skeleton import key_pos_midi, voice_base_pos
from register.span_frame import _bar_base_positions

# The reservation the crash-prone code used before this fix -- kept here only as the value the
# SEVENTH fixture must exceed, so the fixture states the bug rather than merely the current numbers.
_RETIRED_FIXED_RESERVATION: int = 12


def _slot(*pcs: int, root_pc: int = 0) -> HarmonicSlot:
    return HarmonicSlot(
        start=Fraction(0), end=Fraction(1), local_key="C", function="D",
        numeral="V", root_pc=root_pc, chord_pcs=frozenset(pcs),
        raised_natural_pcs=frozenset(), is_dominant_prep=False,
    )


def check_the_seventh_ladder_reserves_more_than_the_retired_fixed_offset() -> None:
    """THE #0298 FIXTURE. A dominant seventh tiles the octave in three rungs, so a two-octave
    cascade tops out at rung 5 -- diatonic offset 13, one MORE than the retired fixed reservation of
    12. Seating the arpeggio with only 12 of headroom put its summit one diatonic step above the
    right-hand ceiling; reserving the true 13 re-octaves it down at source."""
    seventh = _slot(7, 11, 2, 5, root_pc=7)             # G B D F, a dominant seventh
    assert rungs_per_octave(slot=seventh) == 3
    assert arpeggio_summit_offset(slot=seventh) == 13
    assert arpeggio_summit_offset(slot=seventh) > _RETIRED_FIXED_RESERVATION, (
        "the seventh ladder's summit must exceed the retired fixed reservation -- that gap is the "
        "crash this reservation exists to close")


def check_the_triad_ladder_reserves_its_own_smaller_reach() -> None:
    """A triad tiles the octave in two rungs, so the same two-octave cascade tops out lower (offset
    11). The reservation is the ladder's, not a constant: over-reserving here is harmless but
    stating the real reach keeps the seat honest."""
    triad = _slot(0, 4, 7)                              # C E G
    assert rungs_per_octave(slot=triad) == 2
    assert arpeggio_summit_offset(slot=triad) == 11


def check_the_reservation_equals_the_actual_top_rung_offset() -> None:
    """Falsifiable against the cascade itself: the reserved offset must be the diatonic offset of
    the exact rung the render climbs to (``span_rungs - 1``), for every ladder. If the span constant
    or the ladder changes, this catches the reservation drifting off what is actually emitted."""
    for slot in (_slot(0, 4, 7), _slot(7, 11, 2, 5, root_pc=7), _slot(0, 3, 7)):
        span_rungs = _ARPEGGIO_SPAN_OCTAVES * rungs_per_octave(slot=slot)
        assert arpeggio_summit_offset(slot=slot) == chord_tone_pos(
            base_pos=0, rung=span_rungs - 1, slot=slot)


def check_the_silent_root_does_not_set_the_seventh_ladder_floor() -> None:
    """The E4 base in A minor is below the recorder, but the first sound is G-sharp 4."""
    seventh = _slot(4, 8, 11, 2, root_pc=4)
    frame_key = "Am"
    floor = 65
    ceiling = 90
    lift = arpeggio_floor_lift(slot=seventh, frame_key=frame_key)
    assert lift == 4  # the raised G-sharp, not the frame's natural G
    seat = voice_base_pos(slot=seventh, frame_key=frame_key, target_midi=76,
                          max_offset=arpeggio_summit_offset(slot=seventh),
                          inst_low=floor - lift, inst_high=ceiling)
    pos_midi = key_pos_midi(key=frame_key)
    assert pos_midi(seat) == 64
    pitches = [chord_tone_midi(base_pos=seat, rung=rung, slot=seventh, pos_midi=pos_midi, include_root=True)[0]
               for rung in range(_ARPEGGIO_SPAN_OCTAVES * rungs_per_octave(slot=seventh, include_root=True))]
    assert all(floor <= pitch <= ceiling for pitch in pitches)
    assert arpeggio_floor_lift(slot=_slot(0, 4, 7), frame_key="C") == 0


@pytest.mark.parametrize("slot, compass, pitches, landing", [
    (_slot(7, 11, 2, root_pc=7), (60, 84), [62, 67, 71, 74, 79, 83], 2),
    (_slot(4, 7, 11, root_pc=4), (65, 91), [67, 71, 76, 79, 83, 88], 0),
])
def check_a_narrow_pedal_ladder_rotates_all_six_rungs_and_lands_on_its_lowest_third(
    slot: HarmonicSlot, compass: tuple[int, int], pitches: list[int], landing: int,
) -> None:
    instrument = a_instrument(sounding_low=compass[0], sounding_high=compass[1])
    base, start, land = rotated_ladder(slot=slot, frame_key="C", instrument=instrument,
                                       root_target=72, rung_count=len(pitches))
    pos_midi = key_pos_midi(key="C")
    assert land == landing
    assert pitches == [chord_tone_midi(base_pos=base, rung=i, slot=slot, pos_midi=pos_midi, include_root=True)[0]
                       for i in range(start, start + len(pitches))]


def check_an_unreachable_complete_pedal_ladder_refuses() -> None:
    instrument = a_instrument(sounding_low=64, sounding_high=76)
    with pytest.raises(AssertionError, match="No full 6-rung arpeggio"):
        rotated_ladder(slot=_slot(0, 4, 7), frame_key="C", instrument=instrument, root_target=72, rung_count=6)


def check_a_gather_preserves_the_last_key_only_when_the_slot_does_not_raise_it() -> None:
    recorder = a_instrument(sounding_low=65, sounding_high=91)
    natural = a_slot()
    raised = a_slot(chord_pcs=frozenset({0, 4, 8}), raised_natural_pcs=frozenset({7}))
    def seat(slot: HarmonicSlot) -> int:
        return _bar_base_positions(
            bar=1, fig_voice=0, scoring=a_scoring(assignments={0: recorder}), bar_length=Fraction(1),
            harmonic_grid=HarmonicGrid(slots=(slot,)), frame_key="C",
            max_offset=arpeggio_summit_offset(slot=slot), fig_target=72, summit_headroom=1,
        )[1]

    base = seat(natural)
    assert key_pos_midi(key="C")(base + arpeggio_summit_offset(slot=natural)) == 91
    with pytest.raises(AssertionError, match="inside instrument range \\[65, 90\\]"):
        seat(raised)
