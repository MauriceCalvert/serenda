"""The da capo replay: composition-level return, not a MIDI copy (A004 does
not apply -- the notes are re-emitted by the same pure renderers, shifted). The
replay runs WHOLE to the body's end: the close is APPENDED past it by the close
engine (close_append, unified_close.md Stage 3), so no trailing cell is handed
over to the cadence any more (the #0148 limb-seam truncation this module once
carried went with the carve-out it served).
"""

from dataclasses import replace
from fractions import Fraction

from common.domain import Note


def shifted(notes: list[Note], *, shift_whole_notes: Fraction) -> list[Note]:
    return [replace(n, onset=n.onset + shift_whole_notes) for n in notes]
