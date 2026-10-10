"""Ornament realisation for the rendered .mid (S001: render-time, post-score).

The engraved page carries the SIGN (`Note.ornament`, notation_output.md S8);
the rendered .mid must SOUND it. Realisation is pure and DETERMINISTIC
(A005: the render may not invent surface -- this is the one sanctioned
notation-to-sound expansion, the exact inverse of D008's writer rule): the
Baroque cadential trill starts on the UPPER auxiliary -- the diatonic step
above the main note in the slot's local key, raised where the slot raises
it -- and alternates in strict 32nds, ending on the main note. The .note
engraving and the checker keep the signed surface; only the .mid renders
consume this expansion.
"""

from fractions import Fraction

from common.constants import ORNAMENT_HEADROOM_ST, ORNAMENT_TRILL
from common.domain import HarmonicGrid, HarmonicSlot, Note
from theory.grid_harmony import natural_scale_pcs, slot_at

_TRILL_UNIT: Fraction = Fraction(1, 32)


def _upper_auxiliary(note: Note, slot: HarmonicSlot) -> int:
    """MIDI of the diatonic step above the trilled note (slot raises apply)."""
    aux_pc: int = natural_scale_pcs(key=slot.local_key)[note.degree % 7]
    if aux_pc in slot.raised_natural_pcs:
        aux_pc = (aux_pc + 1) % 12
    step: int = (aux_pc - note.pitch) % 12
    assert 1 <= step <= ORNAMENT_HEADROOM_ST, (
        f"trill at onset {note.onset} (voice {note.voice}): upper auxiliary "
        f"pc {aux_pc} sits {step} semitones above midi {note.pitch} (max "
        f"{ORNAMENT_HEADROOM_ST}, a whole tone) -- the degree/key frame is inconsistent"
    )
    return note.pitch + step


def _trill(note: Note, grid: HarmonicGrid) -> list[Note]:
    slot: HarmonicSlot = slot_at(grid=grid, onset=note.onset)
    aux_midi: int = _upper_auxiliary(note, slot)
    aux_degree: int = note.degree % 7 + 1
    count: Fraction = note.duration / _TRILL_UNIT
    assert count.denominator == 1 and int(count) % 2 == 0, (
        f"trill at onset {note.onset}: duration {note.duration} is not an "
        f"even multiple of the 32nd trill unit -- off the composed grid"
    )
    out: list[Note] = []
    for k in range(int(count)):
        upper: bool = k % 2 == 0  # upper-auxiliary start, main-note end
        out.append(Note(
            pitch=aux_midi if upper else note.pitch,
            onset=note.onset + k * _TRILL_UNIT,
            duration=_TRILL_UNIT,
            voice=note.voice,
            degree=aux_degree if upper else note.degree,
        ))
    return out


def realise_ornaments(*, notes: list[Note], grid: HarmonicGrid) -> list[Note]:
    """The sounding surface for the .mid renders: signs expanded, everything
    else passed through untouched (the .note engraving never sees this).

    An ornamented note never strikes a grip (G3d design S7.5): `_trill` mints
    fresh Notes, so a grip tone sounding with it would lose its line note and
    its marker. Refused, naming the grip channel (a grip tone itself can carry
    no sign: `Note.__post_init__`)."""
    gripped: set[tuple[int, int]] = {(n.voice, n.onset.ticks) for n in notes if n.grip}
    out: list[Note] = []
    for n in notes:
        if n.ornament is None:
            out.append(n)
            continue
        assert n.ornament == ORNAMENT_TRILL, (
            f"no .mid realisation for ornament {n.ornament!r} yet"
        )
        assert (n.voice, n.onset.ticks) not in gripped, (
            f"the {n.ornament} at onset {n.onset} (voice {n.voice}, pitch {n.pitch}) strikes a grip: an ornamented "
            f"note carries no grip tone (G3d S7.5) -- the grip channel must never grip an ornamented line note"
        )
        out.extend(_trill(n, grid))
    return out
