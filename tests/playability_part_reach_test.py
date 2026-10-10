"""Per-part reach (G3d, `playability.playability_part_reach`, design S5.3), the checker's `hand_reach` per part, and
the derived `Instrument.monophonic` (S5.4).

On `keyboard_2` (the harpsichord consort: one part per hand, the body states no hand_span) each part rides ONE hand --
the actuator whose compass is the part's -- and every group it strikes must fit that hand: at most three keys within
the instrument's span (12 since the 2026-10-09 ruling), inside the hand's range. Must-reject (E007): an LH dyad of 13
semitones; four notes in one hand; the duetto's Device D tenth (one hand, 15 semitones). Accept: an octave (12, which
the old span of 10 refused); a chordless part, even one visiting the other hand's keys, reports nothing; a formation
whose body states a hand_span (`keyboard_4_hands`) and a consort of single-actuator instruments have no per-part reach.
"""
from fractions import Fraction

import pytest

from checker.piece_checker_hand_reach import hand_reach_faults
from common.domain import Note, Scoring
from driver_capability import part_instrument
from driver_scoring import scoring_from_formation
from mix.consort import load_consort_binding
from playability.playability_part_reach import PartReach, part_reach_faults, part_reaches

_Q: Fraction = Fraction(1, 4)


def _scoring(consort: str, voices: int) -> Scoring:
    return scoring_from_formation(load_consort_binding(consort, voice_count=voices))


def _parts() -> tuple[PartReach, ...]:
    return part_reaches(_scoring("harpsichord", 2))


def _group(pitches: list[int], voice: int, beat: int = 0) -> list[Note]:
    """One part strikes *pitches* together (its line the lowest, unmarked: a legacy chord)."""
    return [Note(pitch=p, onset=_Q * beat, duration=_Q, voice=voice, degree=1) for p in pitches]


def check_keyboard_2_parts_ride_one_hand_each() -> None:
    parts = _parts()
    assert [(p.voice, p.hand.name, (p.hand.lo, p.hand.hi)) for p in parts] == [
        (0, "right_hand", (53, 89)), (1, "left_hand", (29, 65))]
    assert {(p.hand.span, p.hand.max_simultaneous) for p in parts} == {(12, 3)}, "the ruled span, 2026-10-09"


def check_a_hand_spanned_body_and_a_consort_have_no_per_part_reach() -> None:
    assert part_reaches(_scoring("harpsichord4_hands", 4)) == (), "keyboard_4_hands states hand_span 12"
    assert part_reaches(_scoring("recorder_duo", 2)) == (), "one actuator per instrument: no hand"


def check_an_lh_dyad_of_thirteen_semitones_is_refused() -> None:
    """MUST REJECT: C3 + C#4 in the left hand."""
    hits = part_reach_faults(notes=_group([48, 61], voice=1), parts=_parts())
    assert hits == ((Fraction(0), 1, (48, 61)),)


def check_an_octave_fits_the_ruled_span() -> None:
    """C3 + C4: 12 semitones, which the instrument's old span of 10 refused."""
    assert part_reach_faults(notes=_group([48, 60], voice=1), parts=_parts()) == ()


def check_four_notes_in_one_hand_are_refused() -> None:
    """MUST REJECT: four keys in the right hand, inside an octave."""
    assert part_reach_faults(notes=_group([72, 74, 76, 79], voice=0), parts=_parts())


def check_device_d_s_tenth_is_reported_as_a_hand_reach_warning() -> None:
    """MUST REJECT: the duetto's Device D double -- a tenth over the lower part's line, 15 semitones in one hand."""
    notes = _group([50, 65], voice=1) + _group([72], voice=0)
    faults = hand_reach_faults(notes=notes, metre=(4, 4), bodies=(), parts=_parts())
    assert [(f.kind, f.severity, f.voices, f.onset) for f in faults] == [("hand_reach", "warning", (1,), Fraction(0))]


def check_a_chordless_part_reports_nothing() -> None:
    """One key per attack always fits, even a right-hand line visiting the left hand's keys (S001)."""
    notes = _group([45], voice=0) + _group([79], voice=0, beat=1) + _group([36], voice=1)
    assert part_reach_faults(notes=notes, parts=_parts()) == ()
    assert hand_reach_faults(notes=notes, metre=(4, 4), bodies=(), parts=_parts()) == []


def check_the_groups_are_the_line_rule_s() -> None:
    """The per-part groups are the line rule's (`theory.voice_line`, review R): a marked LH grip is read as its bass
    plus members, and MUST REJECT a group whose marker was lost -- two unmarked members beside a grip tone -- refused
    by name, as every sonority reader refuses it, never silently re-grouped by onset."""
    grip = [Note(pitch=48, onset=Fraction(0), duration=_Q, voice=1, degree=1),
            Note(pitch=61, onset=Fraction(0), duration=_Q, voice=1, degree=1, grip=True)]
    assert part_reach_faults(notes=grip, parts=_parts()) == ((Fraction(0), 1, (48, 61)),)
    lost = grip + [Note(pitch=52, onset=Fraction(0), duration=_Q, voice=1, degree=1)]
    with pytest.raises(AssertionError, match="unmarked members"):
        part_reach_faults(notes=lost, parts=_parts())


def check_monophonic_is_derived_from_max_simultaneous() -> None:
    hand = part_instrument(stem="harpsichord", actuators=("left_hand",), body="keyboard", planning_body="")
    recorder = part_instrument(stem="recorder_alto", actuators=(), body="player_1", planning_body="")
    assert (hand.monophonic, recorder.monophonic) == (False, True)
