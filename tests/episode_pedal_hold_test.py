# Degree convention: 1-based. Duration convention: whole-note units.
"""The dominant pedal HOLDS the whole build-up as one note (#0465).

Operator ruling: "the bass holds one note through the entire build-up and the upper hand
moves over it". The corpus agrees (`tools/research/probe_dominant_pedal.py` over the two-part
inventions): of six parks under a moving upper voice four are ONE note, the two that
re-strike carry at most 1.71 attacks a bar, and Bach's one dominant park -- BWV 774 b29 --
is a single note over 2.17 bars.

Two pieces are tested, the two the realisation rests on:

* `prep_zone` -- which stretch the device owns. Contiguous prep slots are ONE build-up
  however many chords they spell (a V/V slot and the V after it), a non-prep slot between
  them makes TWO, and the answer is clipped to the episode that emits the note;
* `hold_pedals` (`render_finalise`, beside the suspension tie it is the sibling of) -- the
  emit-side join. The pedal is emitted repetition by repetition because the rhythm grid is
  drawn per statement span, before the zone is known, so the attack pattern cannot carry
  the intent.

Falsifiable fixtures `hold_pedals` MUST NOT merge: notes outside any zone, notes of a
voice no zone names, a different pitch inside the zone, and a gap between two notes at the
pedal's own pitch. Each is a repeated note somebody meant, and joining it would make this
a fixer of arbitrary surfaces rather than the reconstruction of one device's notation.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot, Note
from episode.render_finalise import hold_pedals
from episode.render_seams import prep_zone

_BAR: Fraction = Fraction(1)


def _slot(start: Fraction, end: Fraction, *, prep: bool) -> HarmonicSlot:
    """One grid slot; only `is_dominant_prep` and the bounds matter here."""
    return HarmonicSlot(
        start=start, end=end, local_key="E", function="D", numeral="V",
        root_pc=11, chord_pcs=frozenset({11, 3, 6}),
        raised_natural_pcs=frozenset(), is_dominant_prep=prep,
    )


def _grid(*slots: HarmonicSlot) -> HarmonicGrid:
    return HarmonicGrid(slots=tuple(slots))


def _note(pitch: int, onset: Fraction, duration: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=5)


def check_contiguous_prep_slots_are_one_zone() -> None:
    """Two prep slots that touch are one build-up: V/V then V, the classic idiom, and the
    pedal must hold across BOTH or it is not a dominant pedal."""
    grid = _grid(
        _slot(Fraction(0), _BAR, prep=False),
        _slot(_BAR, 2 * _BAR, prep=True),
        _slot(2 * _BAR, 3 * _BAR, prep=True),
        _slot(3 * _BAR, 4 * _BAR, prep=False),
    )
    assert prep_zone(
        harmonic_grid=grid, onset=Fraction(5, 2), lo=Fraction(0), hi=4 * _BAR,
    ) == (_BAR, 3 * _BAR), "contiguous prep slots must read as ONE zone"


def check_a_non_prep_slot_splits_two_zones() -> None:
    """A gap in the prep run is two separate build-ups; joining them would hold a pedal
    under harmony that is not preparing anything."""
    grid = _grid(
        _slot(Fraction(0), _BAR, prep=True),
        _slot(_BAR, 2 * _BAR, prep=False),
        _slot(2 * _BAR, 3 * _BAR, prep=True),
    )
    assert prep_zone(
        harmonic_grid=grid, onset=Fraction(0), lo=Fraction(0), hi=3 * _BAR,
    ) == (Fraction(0), _BAR), "a non-prep slot must end the run"


def check_the_zone_is_clipped_to_the_episode() -> None:
    """The run is a fact about the HARMONY and may start before this episode or run past
    it; the pedal is a note this episode emits, and R016 bounds it to the episode."""
    grid = _grid(_slot(Fraction(0), 4 * _BAR, prep=True))
    assert prep_zone(
        harmonic_grid=grid, onset=2 * _BAR, lo=_BAR, hi=3 * _BAR,
    ) == (_BAR, 3 * _BAR), "the zone must be clipped to the episode's own span"


def check_contiguous_pedal_notes_in_one_zone_become_one() -> None:
    """Four half-bar strikes of B2 across a two-bar build-up are the one held note the
    device is -- the invention E/1126 case the finding was filed on."""
    zone = frozenset({(1, Fraction(0), 2 * _BAR)})
    notes = [_note(47, Fraction(k, 2), Fraction(1, 2), 1) for k in range(4)]
    merged = hold_pedals(notes=notes, zones=zone)
    assert len(merged) == 1, f"the zone's four strikes must join, got {len(merged)}"
    assert merged[0].duration == 2 * _BAR, (
        f"the held note must span the whole zone, got {merged[0].duration}")


def check_notes_outside_the_zone_are_left_alone() -> None:
    """MUST NOT MERGE. The third note starts after the zone ends: it is an ordinary
    repeated note, and joining it would extend the device past the build-up."""
    zone = frozenset({(1, Fraction(0), _BAR)})
    notes = [_note(47, Fraction(k, 2), Fraction(1, 2), 1) for k in range(3)]
    merged = hold_pedals(notes=notes, zones=zone)
    assert len(merged) == 2, f"only the two notes inside the zone may join, got {merged}"
    assert merged[0].duration == _BAR and merged[1].onset == _BAR


def check_another_voice_is_left_alone() -> None:
    """MUST NOT MERGE. The zone names voice 1; voice 0's repeated note is its own line's
    business and the pedal join has no authority over it."""
    zone = frozenset({(1, Fraction(0), 2 * _BAR)})
    notes = [_note(64, Fraction(k, 2), Fraction(1, 2), 0) for k in range(4)]
    assert len(hold_pedals(notes=notes, zones=zone)) == 4, (
        "a voice no zone names must be untouched")


def check_a_different_pitch_inside_the_zone_is_left_alone() -> None:
    """MUST NOT MERGE. A pedal sounds ONE pitch; two different pitches inside the zone are
    a line, and joining them would delete a note."""
    zone = frozenset({(1, Fraction(0), 2 * _BAR)})
    notes = [
        _note(47, Fraction(0), Fraction(1, 2), 1),
        _note(47, Fraction(1, 2), Fraction(1, 2), 1),
        _note(49, Fraction(1), Fraction(1, 2), 1),
        _note(47, Fraction(3, 2), Fraction(1, 2), 1),
    ]
    merged = hold_pedals(notes=notes, zones=zone)
    assert [n.pitch for n in merged] == [47, 49, 47], (
        f"a change of pitch must break the hold, got {[n.pitch for n in merged]}")


def check_a_gap_breaks_the_hold() -> None:
    """MUST NOT MERGE. Two strikes of the pedal pitch with silence between them are two
    notes; a held note has no hole in it, and closing one would invent sound."""
    zone = frozenset({(1, Fraction(0), 2 * _BAR)})
    notes = [
        _note(47, Fraction(0), Fraction(1, 4), 1),
        _note(47, Fraction(1), Fraction(1, 4), 1),
    ]
    assert len(hold_pedals(notes=notes, zones=zone)) == 2, (
        "a gap between two pedal notes must not be closed")
