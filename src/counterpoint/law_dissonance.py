"""unprepared_dissonance as a realised-grid hard constraint (design S4).

Every strong-beat vertical whose class is dissonant (not in {0,3,4,7,8,9}) must be
TREATED or absent, subject to the >=1/8 weight gate. Treatment mirrors
`_dissonance_justified` exactly:

  * a suspension (sustained in): justified iff it resolves down by step;
  * an attacked dissonance: justified iff it resolves down by step (appoggiatura)
    OR it is approached by step AND left by step (accented passing / neighbour).

Both collapse to `res_down[v][c] OR (step_into[v][c] AND left_step[v][c])` on the grid
(step_into implies the note attacks, so the suspension branch keeps only res_down).
Hard EVERYWHERE in the subject -- not cadence-scoped: a subject is clean throughout, so
the whole-piece cadence-only-error tiering does not apply (design S4).

NOT YET MODELLED: the pedal and arpeggiated-tritone exemptions (`_is_pedal_at`,
`_is_arpeggiated`). Omitting them makes the constraint STRICTER than the detector on
those two exotic textures (a bar-long bass pedal under a dissonance; an outlined
diminished-chord tritone leapt into and out of) -- SOUND but slightly over-constrained
there. The conformance set-equality test is scoped to windows where neither exemption
can fire (design S6); modelling them exactly is a bounded follow-up.
"""

from ortools.sat.python import cp_model

from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals


def add_unprepared_dissonance(
    gm: GridModel, vt: Verticals, md: Melodic, hi: int = 0, lo: int = 1,
) -> None:
    """No untreated, >=1/8-weight strong-beat dissonance on the *vt* pair (voices *hi*,
    *lo*; default the 2-voice S+CS1 pair)."""
    m: cp_model.CpModel = gm.model
    tag: str = f"{hi}{lo}"
    for c in range(gm.n_cells):
        if not gm.geom.strong[c]:
            continue
        pass_hi = _passing(m, md, hi, c, tag=tag)
        pass_lo = _passing(m, md, lo, c, tag=tag)
        # consonant | some voice short (weight gate skips) | some voice treats it.
        m.add_bool_or([
            vt.consonant[c],
            md.long_note[hi][c].negated(),
            md.long_note[lo][c].negated(),
            md.res_down[hi][c], pass_hi,
            md.res_down[lo][c], pass_lo,
        ])


def _passing(m: cp_model.CpModel, md: Melodic, v: int, c: int, tag: str = "") -> cp_model.IntVar:
    """A bool == (approached by step AND left by step) -- the accented passing /
    neighbour treatment. Fully reified so it cannot be set true spuriously."""
    b: cp_model.IntVar = m.new_bool_var(f"pass_{tag}_{v}_{c}")
    m.add_bool_and([md.step_into[v][c], md.left_step[v][c]]).only_enforce_if(b)
    m.add_bool_or([md.step_into[v][c].negated(), md.left_step[v][c].negated()]).only_enforce_if(b.negated())
    return b
