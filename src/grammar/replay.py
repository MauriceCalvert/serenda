"""The da capo replay: composition-level return, not a MIDI copy (A004 does
not apply -- the notes are re-emitted by the same pure renderers, shifted).
The final `cadence.bars` bars belong to the shared cadence engine, so the
replay hands them over at a LIMB SEAM: `truncated_at` drops the whole trailing
Epilog cells rather than clipping note-tails, so the replay ends on a musical
unit boundary and the Epilog's climb+close cell is not orphaned mid-figure
(finding #0148). Bar 174 of the witness does exactly this -- the da capo's last
cells are recomposed as the close (bwv1054_grammar.md S1). The caller
(`RitornelloModel._truncation_seam`) guarantees the boundary is a bar/cell
seam, so no note straddles it; this function asserts that invariant.
"""

from dataclasses import replace
from fractions import Fraction

from common.domain import Note


def shifted(notes: list[Note], *, shift_whole_notes: Fraction) -> list[Note]:
    return [replace(n, onset=n.onset + shift_whole_notes) for n in notes]


def truncated_at(notes: list[Note], *, boundary: Fraction) -> list[Note]:
    """Keep whole cells before `boundary`, drop whole cells at/after it. The
    boundary is a limb seam (the caller asserts it), so a kept note never
    crosses it -- clipping a note-tail here would mean the cut fell mid-cell,
    the register-cliff defect #0148 fixed. That is asserted, not clipped."""
    out: list[Note] = []
    for n in notes:
        if n.onset >= boundary:
            continue
        assert n.onset + n.duration <= boundary, (
            f"da-capo truncation at {boundary} would split a note "
            f"(onset {n.onset}, duration {n.duration}): the seam is not a limb "
            f"boundary -- drop whole cells, never clip a tail (finding #0148)"
        )
        out.append(n)
    return out
