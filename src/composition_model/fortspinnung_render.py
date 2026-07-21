"""PeriodEvent -> Note adapter for the FortspinnungModel (finding 0124).

Turns the tower's ``PeriodEvent`` stream into the shared ``Note`` currency the
compose() pipeline speaks. Pitch/onset/duration/voice are the tower's verbatim
-- the composed music is unchanged, byte-for-byte -- and the one derived field
is the 1-based diatonic DEGREE in the note's local (modulating) key, read from
the grid slot sounding at its onset. The tower works in absolute MIDI and never
knows the key; the degree is what the .note engraving, the checker and the
scorer consume, so it is derived here at the boundary, not inside the tower.
"""

from common.domain import HarmonicGrid, Note, ResolvedBrief
from composition_model.fortspinnung_plan import plan_tower, render_tower_notes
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
    """The tower events as Notes, each carrying its local-key degree AND that local key
    (finding 0179): the degree is computed against the slot's local key, so that key is
    the note's spelling frame -- stamp it so the speller reads it off the note."""
    notes: list[Note] = []
    for e in events:
        local_key: str = slot_at(grid=grid, onset=e.onset).local_key
        key_pc, mode = parse_key(local_key)
        notes.append(Note(
            pitch=e.midi, onset=e.onset, duration=e.duration, voice=e.voice,
            degree=_degree(e.midi % 12, key_pc, mode), local_key=local_key,
        ))
    return notes


def render_continuous_section(
    *, brief: ResolvedBrief, grid: HarmonicGrid,
) -> list[Note]:
    """Render a CONTINUOUS figuration section (#0152): the fortspinnung tower's
    whole perpetual-motion body as Notes over ``grid``.

    The convergence render seam. The shared FigurationModel.render_body calls this
    for a ``continuous`` FigurationSpec instead of the bar-tiled figure engine: the
    tower re-plans deterministically for the brief (``plan_tower`` -- A005, same
    (home, seed) => same plan the grid was built from) and its events become Notes
    re-keyed to local-key degrees against ``grid``. Pitches/onsets/durations/voices
    are the tower's verbatim (byte-for-byte); only the degree is derived. This
    replaces the old FortspinnungModel.render_body bypass, so the tower is now a
    first-class citizen of the shared figuration render path rather than a
    special-cased side door."""
    return events_to_notes(render_tower_notes(plan_tower(brief)), grid)
