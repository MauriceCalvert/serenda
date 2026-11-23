"""Chord members and their shared diatonic snap geometry."""

from common.constants import CHROMATIC_RAISE_SEMITONES, DIATONIC_DEGREE_COUNT
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import HarmonicSlot
from register.skeleton import PosMidi


def sounding_pc(*, natural_midi: int, slot: HarmonicSlot) -> int:
    """The pitch class *natural_midi* SOUNDS as in *slot*, after the slot's declared
    alterations. It mirrors ``grid_harmony_spelling.spell_line``'s own test -- a pitch-class
    lookup against ``raised_natural_pcs``, deliberately NOT a degree lookup in ``local_key``
    -- so this reads a note exactly as the speller will, even where the span's frame key and
    the slot's local key differ. There is ONE alteration channel, not two (#0360).

    The speller's melodic exceptions (a raise suppressed on a stepwise descent, the
    cross-voice false-relation suppression) are NOT reproduced here and must not be: those
    decide how one NOTE is spelled in its line, while this decides which DEGREES the chord
    offers -- the planner's declared harmony, which is also what `chord_not_stated` measures
    the piece against."""
    pc: int = natural_midi % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 pitch-class identity
    if pc in slot.raised_natural_pcs:
        return (pc + CHROMATIC_RAISE_SEMITONES) % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 raised pitch-class identity
    return pc


def chord_snap_offsets(
    *, slot: HarmonicSlot, base_pos: int, pos_midi: PosMidi,
) -> frozenset[int]:
    """Which diatonic offsets above *base_pos* are CHORD TONES of *slot* -- the rungs the
    strong-beat snap may land on, derived from the chord instead of assumed to be a triad.

    **Why this exists** (planner_authority.md S11.7a, corrected 2026-08-07). The planner plans
    four-note chords and this renderer could state three: the snap read `_SUPPORT_OFFSETS`,
    so a strong beat landing on the chord's SEVENTH was pushed off it to the root. Measured on
    prelude/C/1000, the drawn cell (2, 2, 1) opened on the third and walked to offsets
    [2, 4, 6, 7] in EVERY bar -- offset 6 is the seventh, it lands on beat 3, and the snap
    deleted it every time. Twelve of the body's `chord_not_stated` faults, one cause.

    Two diatonic degrees can never share a pitch class in a natural scale, so for a TRIAD this
    returns exactly {0, 2, 4} and the snap is byte-identical -- including for an altered triad,
    whose alteration is declared on the natural pc and therefore maps back to the degree it
    alters. Only a four-note chord gains a rung.

    It THROWS on a chord tone no degree can reach. That is the failure this campaign has now
    met four times in other guises -- a rung silently absent, the tone quietly dropped, and the
    checker reporting it bars away from the cause. A pitch class outside the frame's naturals
    with no alteration declared for it is a disagreement between the planner and the slot, and
    it is fixed in the planner that built the slot, never inferred around here."""
    reached: dict[int, int] = {
        d: sounding_pc(natural_midi=pos_midi(base_pos + d), slot=slot)
        for d in range(DIATONIC_DEGREE_COUNT)
    }
    unreachable: frozenset[int] = slot.chord_pcs - frozenset(reached.values())
    assert not unreachable, (
        f"slot at {slot.start} ({slot.numeral} in {slot.local_key!r}) plans pitch class(es) "
        f"{sorted(unreachable)} that no diatonic degree of the span's frame reaches, even "
        f"after its declared alterations (raised {sorted(slot.raised_natural_pcs)}). The chord "
        f"and the alteration channel disagree: a chord tone off the frame's naturals must be "
        f"declared as a RAISE of the natural it alters -- there is no lowering channel (#0360). "
        f"Fix the planner that built this slot -- the degrees reachable "
        f"here are {sorted(set(reached.values()))}."
    )
    return frozenset(d for d, pc in reached.items() if pc in slot.chord_pcs)


def snap_to_chord_tone(*, pos: int, base_pos: int, offsets: frozenset[int]) -> int:
    """The nearest diatonic position to *pos* whose offset from the bar's chord seated at
    *base_pos* is one of *offsets* -- the diminution rule (a strong ACCENTED beat carries a
    chord tone; elaboration_rhetoric.md #1). *offsets* comes from ``chord_snap_offsets``, so
    on a seventh chord the seventh IS a landing place and the rule is satisfied rather than
    loosened. At most a third away, so the cell's shape is essentially kept. Deterministic
    (A005): the search order (0, +1, -1, ...) breaks ties toward the note above."""
    for delta in (0, 1, -1, 2, -2, 3, -3):
        if (pos + delta - base_pos) % DIATONIC_DEGREE_COUNT in offsets:  # lawcheck: L028 diatonic chord-member identity
            return pos + delta
    return pos
