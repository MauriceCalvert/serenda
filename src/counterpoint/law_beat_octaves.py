"""beat_octaves as a realised-grid hard constraint (W4, docs/Tier4_Specs/fingerprints_w4_octaves.md).

`checker.piece_checker_beat_octaves.find_pair_beat_octaves`: the verticals on two CONSECUTIVE beats
are both of the octave class (unison included) while at least one voice changed pitch between them
-- similar, contrary and oblique alike, whatever notes lie between; a held or re-struck octave is
exempt. The checker samples each voice's SOUNDING note on each beat of `theory.metre_beats`; on the
grid that is `midi[v][c]` at the beat cell (a sustain cell carries its note's midi), and the grid
has no rests, so every beat cell holds a vertical and consecutive beat cells are one beat apart. The
beat cells are `CellGeometry.beat`, read from the same beat model the checker reads.

"Changed pitch" is the realised midi at beat p against beat c, never `Melodic.moved`: that compares
ADJACENT cells, so an OR of it across the beat would count a neighbour figure returning to its pitch
as motion, which the checker calls held. The piece checker files the kind as a WARNING (it informs
and steers, never gates); the subject standard forbids it outright, as it does the other contrapuntal
warnings (counterpoint.laws). Forbidden everywhere in the subject, on the home arrangement only, as
add_parallel_perfect is: the octave class inverts at the octave to itself, so the octave mode is
covered; the tenth and twelfth modes' derived beat octaves are not modelled.
"""

from ortools.sat.python import cp_model

from common.constants_piece import PIECE_OCTAVE_CLASS
from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals


def add_beat_octaves(
    gm: GridModel, vt: Verticals, md: Melodic, hi: int = 0, lo: int = 1,
) -> None:
    """No two consecutive beats both sound an octave-class vertical with a voice changing pitch
    between them, on the *vt* pair (voices *hi*, *lo*; default the 2-voice S+CS1 pair). *md* is
    not read: it keeps the vertical laws' common adder signature."""
    m: cp_model.CpModel = gm.model
    beats: list[int] = [c for c in range(gm.n_cells) if gm.geom.beat[c]]
    octave: dict[int, cp_model.IntVar] = {c: _octave_at(m=m, vt=vt, c=c, tag=f"{hi}{lo}") for c in beats}
    for p, c in zip(beats, beats[1:]):
        # Both beats an octave -> neither voice may have changed pitch between them.
        both: list[cp_model.IntVar] = [octave[p], octave[c]]
        m.add(gm.midi[hi][c] == gm.midi[hi][p]).only_enforce_if(both)
        m.add(gm.midi[lo][c] == gm.midi[lo][p]).only_enforce_if(both)


def _octave_at(*, m: cp_model.CpModel, vt: Verticals, c: int, tag: str) -> cp_model.IntVar:
    """A fully reified bool: cell *c*'s vertical is of the octave class."""
    b: cp_model.IntVar = m.new_bool_var(f"boct_{tag}_{c}")
    m.add(vt.icls[c] == PIECE_OCTAVE_CLASS).only_enforce_if(b)
    m.add(vt.icls[c] != PIECE_OCTAVE_CLASS).only_enforce_if(b.negated())
    return b
