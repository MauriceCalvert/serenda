"""The chromatic delta a grid slot imposes on an arpeggio's degrees, so the SEAT GATE judges
what will sound (#0504).

`counterpoint.arpeggiate` builds its carrier and support lines purely in DEGREES, and
`theory.harmony_realise.realise_statement_voices` spells a degree in the plain key. Under a slot
that raises a natural -- a secondary dominant, `V/V` -- those two facts disagree with the piece:
the candidate models a D MINOR chord where the piece sounds D MAJOR, one semitone low on the
chord's third. #0504 measured the consequence: the gate realised MIDI 89, exactly on the voice's
ceiling and clean, while the renderer sounded 90, one over, and the piece shipped a hard `range`
error the gate had already passed. Every other check the gate runs -- parallels, dissonance,
masked resolution -- is judged on that same mis-spelled surface wherever a slot carries a raise.

The rule here is the system's own, at the degree level rather than the MIDI level: a degree sounds
one semitone above its natural when that natural's PITCH CLASS is in the slot's
`raised_natural_pcs`, and never lower (internal spelling is sharp-only, operator ruling 2026-09-14,
#0360). `counterpoint_spelling.realised_midi` applies exactly this when the piece is rendered, so a
candidate carrying these alterations is judged as the same notes the renderer will write.

Pitch classes are ABSOLUTE, so the test needs no agreement between the slot's `local_key` and the
episode's frame key -- a modulating episode spelling its to-key slots in the from key asks the same
question and gets the same answer.

Carrying the alteration is ADDITIVE at every seam it crosses. `realise_statement_voices` reads its
voices positionally and takes `alterations` as an OPTIONAL fifth element (`vt[4] if len(vt) > 4`),
so a four-tuple stays byte-identical; `altered_slice` returns the four-tuple unchanged wherever a
line carries no raise at all, which is every slot of every diatonic episode.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Callable

from common.domain import HarmonicGrid
from counterpoint.certify_slice import SliceVoice
from theory.grid_harmony import slot_at

# The diatonic degrees of one octave, for the degree -> scale-index wrap.
_DEGREES: int = 7

# (absolute onset, diatonic degree) -> semitone delta.
AlterationAt = Callable[[Fraction, int], int]


def slot_alteration_at(*, grid: HarmonicGrid, scale: tuple[int, ...]) -> AlterationAt:
    """A closure giving the semitone delta the slot at an absolute onset imposes on a diatonic
    DEGREE of *scale*: +1 where that degree's natural pitch class sounds raised there, else 0."""
    assert len(scale) == _DEGREES, f"a diatonic scale has {_DEGREES} pitch classes, got {scale}"

    def alteration_at(onset: Fraction, degree: int) -> int:
        slot = slot_at(grid=grid, onset=onset)
        natural_pc: int = scale[(degree - 1) % _DEGREES]  # lawcheck: L028 diatonic-degree wrap, an identity not a clock
        return 1 if natural_pc in slot.raised_natural_pcs else 0

    return alteration_at


def altered_slice(*, sliced: SliceVoice, onsets: list[Fraction], start_onset: Fraction,
                  alteration_at: "AlterationAt | None") -> SliceVoice:
    """*sliced* carrying its per-note alterations as the optional fifth element.

    *onsets* are the line's note onsets RELATIVE to *start_onset*, one per note, aligned to the
    slice's degrees. Returns the four-tuple UNCHANGED when no alteration is asked for or when
    every delta is zero, so a diatonic line is byte-identical to what it was before #0504."""
    if alteration_at is None:
        return sliced
    degrees: list[int] = sliced[0]
    assert len(onsets) == len(degrees), (
        f"{len(onsets)} onsets against {len(degrees)} degrees -- the alteration is per NOTE and "
        f"must be aligned to the realised line, not to the chord members behind it")
    alterations: list[int] = [alteration_at(start_onset + rel, degree)
                              for rel, degree in zip(onsets, degrees)]
    return sliced if not any(alterations) else (*sliced, alterations)


def carries_raise(sliced: SliceVoice) -> bool:
    """Whether *sliced* sounds a raised natural -- in a minor key's dominant slot, the leading tone."""
    return len(sliced) > 4 and any(sliced[4])


def raise_stating_first(
    pairs: list[tuple[SliceVoice, SliceVoice]],
) -> list[list[tuple[SliceVoice, SliceVoice]]]:
    """*pairs* split into tiers for the seat: those whose either line sounds a raised natural, then the
    rest (an empty tier is dropped). Where a rep sits over a dominant slot the leading tone is the
    plaintive minor's sound (operator 2026-11-28), and a carrier figure too short for the slot's whole
    chord may omit the third: the seat takes a pair that states it where one seats clean, and the
    others only where none does -- a preference of ORDER, never a veto, so no rep loses its carrier.
    A rep with no raised slot has no such pair and returns its single tier unchanged."""
    stating: list[tuple[SliceVoice, SliceVoice]] = [p for p in pairs if carries_raise(p[0]) or carries_raise(p[1])]
    rest: list[tuple[SliceVoice, SliceVoice]] = [p for p in pairs if p not in stating]
    return [tier for tier in (stating, rest) if tier]
