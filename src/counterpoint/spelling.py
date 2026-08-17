# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Warrant-aware realised-pitch spelling (design S5).

`pc[v,c] = (KEY_PC[the cell's slot local_key] + semitone(deg, mode)) mod 12`,
anchored on the KEY tonic pc, NOT the chord root (the engine's own
diatonic_pos_to_midi bases pc on the key tonic; basing it on slot.root_pc would
mis-spell every non-tonic slot). For a dominant-function slot in a minor key,
degree 7 takes the warranted raise (slot.raised_natural_pcs: +1 semitone -> the
leading tone). "Diatonic" here means WARRANT-AWARE, never natural-minor-only.

The two-stage split is copied from the realisation path (theory.diatonic_pos_to_midi
spells natural, realizer.spun_cell._sounding_pc applies the +1/-1 warrant): the base
scale is NATURAL (major / natural minor) and the chromatic raise/lowering is applied
on top from the slot, so a minor leading tone is reachable and a held note keeps the
spelling of the slot it was attacked in.
"""

from common.domain import HarmonicSlot
from theory.harmony_scale import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)

# Diatonic positions scanned when building a cell's (pos, midi) table. Generous
# enough for any keyboard register; positions outside the voice compass are
# dropped by the [lo, hi] filter.
_POS_SCAN_LO: int = -40
_POS_SCAN_HI: int = 40


def tonic_and_mode(key: str) -> tuple[int, str]:
    """(key tonic pc, "major"|"minor") for a serenda key string."""
    return parse_key(key)


def _scale(mode: str) -> tuple[int, ...]:
    return MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST


def natural_midi(pos: int, tonic_pc: int, mode: str) -> int:
    """Natural (unwarranted) MIDI for a diatonic position in the key."""
    return diatonic_pos_to_midi(pos=pos, root_pc=tonic_pc, scale=_scale(mode))


def realised_midi(pos: int, slot: HarmonicSlot, tonic_pc: int, mode: str) -> int:
    """Sounding MIDI: natural, then the slot's warrant raise/lowering applied to the
    natural pc (mirrors realizer.spun_cell._sounding_pc). A raised leading tone sounds
    one semitone above its natural degree; the degree identity (pos) is unchanged."""
    base: int = natural_midi(pos=pos, tonic_pc=tonic_pc, mode=mode)
    pc: int = base % 12
    if pc in slot.raised_natural_pcs:
        return base + 1
    if pc in slot.lowered_natural_pcs:
        return base - 1
    return base


def cell_pos_midi_table(
    slot: HarmonicSlot, key: str, lo: int, hi: int,
) -> list[tuple[int, int]]:
    """The allowed (diatonic pos, realised MIDI) pairs for one cell of one voice,
    filtered to the voice's concert-MIDI compass [lo, hi]. Bound to the model as an
    AddAllowedAssignments table at attack cells; on sustain the pos/midi carry."""
    tonic_pc, mode = tonic_and_mode(key)
    table: list[tuple[int, int]] = []
    for pos in range(_POS_SCAN_LO, _POS_SCAN_HI + 1):
        midi: int = realised_midi(pos=pos, slot=slot, tonic_pc=tonic_pc, mode=mode)
        if lo <= midi <= hi:
            table.append((pos, midi))
    assert table, (
        f"no diatonic position in {key!r} lands in the compass [{lo}, {hi}] for the "
        f"slot at {slot.start}; the voice register cannot state this harmony"
    )
    return table
