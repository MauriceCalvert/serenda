# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Realised-pitch spelling and the cell (pos, midi) table (design S5, stage E).

`pc[v,c] = (KEY_PC[the cell's slot local_key] + semitone(deg, mode)) mod 12`,
anchored on the KEY tonic pc, NOT the chord root (the engine's own
diatonic_pos_to_midi bases pc on the key tonic; basing it on slot.root_pc would
mis-spell every non-tonic slot). The base scale is NATURAL (major / natural minor).

In a MINOR key the cell table offers degree 6 and degree 7 in BOTH spellings (natural
and raised) for every slot; `law_leading_tone` picks one from melodic context (the
purely-melodic rule of theory.leading_tone), so the leading-tone raise is decided by the
LINE, not the harmonic warrant -- superseding the old V-slot unconditional raise. A MAJOR
key (degree 7 is already the leading tone) and the minor degrees 1-5 keep the single
warranted spelling `realised_midi` returns, so they are byte-identical to before stage E.
A held note keeps the spelling of the cell it was attacked in (the pos/midi carry).
"""

from functools import cache

from common.domain import HarmonicSlot
from theory.harmony_scale import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)
from theory.leading_tone import LEADING_TONE_DEGREE, SUBMEDIANT_DEGREE

# Diatonic positions scanned when building a cell's (pos, midi) table, and the domain of the
# model's position variables. Position 0 is the tonic at MIDI 12 + its pitch class
# (theory.harmony_scale.diatonic_pos_to_midi), so -14 sounds at or below MIDI 0 and 67 at or above
# MIDI 127 in every key: the scan covers the whole MIDI compass, and a voice's own [lo, hi] filter
# (the solver's register-neutral domain, counterpoint.solve_register) decides what it may sound.
# The former -40..40 was centred on MIDI 12, sounding nothing above 81 in C.
MIDI_LO: int = 0
MIDI_HI: int = 127
POS_SCAN_LO: int = -14
POS_SCAN_HI: int = 67


def tonic_and_mode(key: str) -> tuple[int, str]:
    """(key tonic pc, "major"|"minor") for a serenda key string."""
    return parse_key(key)


def _scale(mode: str) -> tuple[int, ...]:
    return MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST


@cache
def natural_midi(pos: int, tonic_pc: int, mode: str) -> int:
    """Natural (unwarranted) MIDI for a diatonic position in the key."""
    return diatonic_pos_to_midi(pos=pos, root_pc=tonic_pc, scale=_scale(mode))


def realised_midi(pos: int, slot: HarmonicSlot, tonic_pc: int, mode: str) -> int:
    """Sounding MIDI: natural, then the slot's warrant raise applied to the natural pc
    (mirrors realizer.spun_cell.sounding_pc). A raised leading tone sounds one semitone
    above its natural degree; the degree identity (pos) is unchanged. There is no lowering
    branch -- the slot declares raises only (#0360, sharp-only internal)."""
    base: int = natural_midi(pos=pos, tonic_pc=tonic_pc, mode=mode)
    pc: int = base % 12
    if pc in slot.raised_natural_pcs:
        return base + 1
    return base


# The two minor degrees whose spelling the melodic leading-tone law decides (stage E):
# the cell table offers BOTH the natural and the raised form for every slot, and
# `law_leading_tone` (a hard constraint on gm.pos deltas) picks one. Majors carry no
# alteration (degree 7 is the leading tone naturally), so they keep the single warranted
# spelling byte-identically. See theory.leading_tone for the pure rule and definitions.md sec 9.
_LAW_DECIDED_MINOR_DEGREES: frozenset[int] = frozenset({SUBMEDIANT_DEGREE, LEADING_TONE_DEGREE})


def _spellings(pos: int, slot: HarmonicSlot, tonic_pc: int, mode: str) -> list[int]:
    """The realised MIDIs a diatonic position may sound. In a minor key degrees 6 and 7
    offer BOTH the natural and the raised form (natural first) -- law_leading_tone decides;
    every other position, and every major position, is the single warranted spelling
    (realised_midi), so majors and minor degrees 1-5 are byte-identical to before stage E."""
    natural: int = natural_midi(pos=pos, tonic_pc=tonic_pc, mode=mode)
    if mode == "minor" and (pos % 7 + 1) in _LAW_DECIDED_MINOR_DEGREES:  # lawcheck: L028 diatonic position mod 7, +1 -> 1-based degree (an identity, not a period clock)
        return [natural, natural + 1]
    return [realised_midi(pos=pos, slot=slot, tonic_pc=tonic_pc, mode=mode)]


def cell_pos_midi_table(
    slot: HarmonicSlot, key: str, lo: int, hi: int,
) -> list[tuple[int, int]]:
    """The allowed (diatonic pos, realised MIDI) pairs for one cell of one voice,
    filtered to the voice's concert-MIDI compass [lo, hi]. Bound to the model as an
    AddAllowedAssignments table at attack cells; on sustain the pos/midi carry. In a minor
    key a degree-6 or degree-7 position contributes BOTH spellings (stage E). The table is a function of its
    arguments, built once per process; every call gets its own copy."""
    return list(_cell_table(slot, key, lo, hi))


@cache
def _cell_table(slot: HarmonicSlot, key: str, lo: int, hi: int) -> tuple[tuple[int, int], ...]:
    tonic_pc, mode = tonic_and_mode(key)
    assert MIDI_LO <= lo <= hi <= MIDI_HI, (
        f"the voice compass [{lo}, {hi}] is not a MIDI range inside [{MIDI_LO}, {MIDI_HI}]; the position scan "
        f"POS_SCAN_LO..POS_SCAN_HI covers exactly that compass in every key")
    table: list[tuple[int, int]] = []
    for pos in range(POS_SCAN_LO, POS_SCAN_HI + 1):
        for midi in _spellings(pos=pos, slot=slot, tonic_pc=tonic_pc, mode=mode):
            if lo <= midi <= hi:
                table.append((pos, midi))
    assert table, (
        f"no diatonic position in {key!r} lands in the compass [{lo}, {hi}] for the "
        f"slot at {slot.start}; the voice register cannot state this harmony"
    )
    return tuple(table)


def degree_positions(degree: int) -> tuple[int, ...]:
    """Every diatonic position in the model's pos domain whose 1-based degree is *degree*
    (an octave-periodic set) -- law_leading_tone reifies 'the note sounding here is degree
    N' as membership of gm.pos in this set."""
    assert 1 <= degree <= 7, f"degree {degree} outside 1..7"
    return tuple(p for p in range(POS_SCAN_LO, POS_SCAN_HI + 1) if p % 7 + 1 == degree)  # lawcheck: L028 diatonic position mod 7, +1 -> 1-based degree (an identity, not a period clock)


def raised_rows(key: str, lo: int, hi: int) -> list[tuple[int, int]]:
    """The (pos, MIDI) rows that are the RAISED spelling of a law-decided minor degree,
    within the compass [lo, hi] -- law_leading_tone reifies 'this cell sounds raised' as
    membership of (gm.pos, gm.midi) in this set. Empty in a major key (no raised spelling
    is offered), so the law is a no-op there."""
    tonic_pc, mode = tonic_and_mode(key)
    rows: list[tuple[int, int]] = []
    if mode != "minor":
        return rows
    for degree in sorted(_LAW_DECIDED_MINOR_DEGREES):
        for pos in degree_positions(degree):
            midi: int = natural_midi(pos=pos, tonic_pc=tonic_pc, mode=mode) + 1
            if lo <= midi <= hi:
                rows.append((pos, midi))
    return rows
