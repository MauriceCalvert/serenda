"""PeriodEvent -> Note adapter for the FortspinnungModel (finding 0124).

Turns the tower's ``PeriodEvent`` stream into the shared ``Note`` currency the
compose() pipeline speaks. Pitch/onset/duration/voice are the tower's verbatim
-- the composed music is unchanged, byte-for-byte -- and the one derived field
is the 1-based diatonic DEGREE in the note's local (modulating) key, read from
the grid slot sounding at its onset. The tower works in absolute MIDI and never
knows the key; the degree is what the .note engraving, the checker and the
scorer consume, so it is derived here at the boundary, not inside the tower.
"""

from common.domain import HarmonicGrid, Note
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.scale import scale_pcs
from theory.grid_harmony import slot_at
from theory.harmony import parse_key


def _degree(pc: int, key_pc: int, mode: str) -> int:
    """The 1-based diatonic degree of pitch-class ``pc`` in ``(key_pc, mode)``
    (harmonic minor for minor, so the leading tone reads as degree 7). The
    figure rides chord tones -- scale tones -- so the exact match is the normal
    path; a rare off-ladder chromatic tone borrows the nearest scale degree
    (deterministic, ties resolve to the lower degree), keeping the .note's
    degree column defined for every pitch."""
    sp: tuple[int, ...] = scale_pcs(key_pc, mode)
    if pc in sp:
        return sp.index(pc) + 1
    best_d, best_dist = 1, 12
    for d in range(1, 8):
        dist: int = min((pc - sp[d - 1]) % 12, (sp[d - 1] - pc) % 12)
        if dist < best_dist:
            best_d, best_dist = d, dist
    return best_d


def events_to_notes(
    events: list[PeriodEvent], grid: HarmonicGrid,
) -> list[Note]:
    """The tower events as Notes, each carrying its local-key degree."""
    notes: list[Note] = []
    for e in events:
        key_pc, mode = parse_key(slot_at(grid=grid, onset=e.onset).local_key)
        notes.append(Note(
            pitch=e.midi, onset=e.onset, duration=e.duration, voice=e.voice,
            degree=_degree(e.midi % 12, key_pc, mode),
        ))
    return notes
