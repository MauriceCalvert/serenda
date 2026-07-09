"""The da capo replay: composition-level return, not a MIDI copy (A004 does
not apply -- the notes are re-emitted by the same pure renderers, shifted).
The final `cadence.bars` bars belong to the shared cadence engine, so the
replay truncates there (R016 semantics: clip a crossing note, drop a later
one). Bar 174 of the witness does exactly this -- the da capo's last bar is
recomposed as the close (bwv1054_grammar.md S1).
"""

from dataclasses import replace
from fractions import Fraction

from common.domain import Note


def shifted(notes: list[Note], *, shift_whole_notes: Fraction) -> list[Note]:
    return [replace(n, onset=n.onset + shift_whole_notes) for n in notes]


def truncated_at(notes: list[Note], *, boundary: Fraction) -> list[Note]:
    out: list[Note] = []
    for n in notes:
        if n.onset >= boundary:
            continue
        if n.onset + n.duration > boundary:
            out.append(replace(n, duration=boundary - n.onset))
            continue
        out.append(n)
    return out
