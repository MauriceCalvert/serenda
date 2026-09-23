"""unprepared_dissonance as a realised-grid hard constraint (design S4).

Every strong-beat vertical whose class is dissonant (not in {0,3,4,7,8,9}) must be
TREATED or absent, subject to the >=1/8 weight gate. Treatment mirrors
`checker.piece_checker_dissonance._justified_index` exactly:

  * a suspension (sustained in): justified iff it resolves down by step BEFORE the next
    strong beat -- Bach's bound in all 53 of the inventions' and duetti's two-voice
    suspensions (`data/mined/{inventions,duetti}/held_dissonance.yaml`, W7);
  * an attacked dissonance: justified iff it resolves down by step (appoggiatura)
    OR it is approached by step AND left by step (accented passing / neighbour).

Both collapse to `timely_res_down[v][c] OR (step_into[v][c] AND left_step[v][c])` on the
grid (step_into implies the note attacks, so the suspension branch keeps only the
resolution). `timely_res_down` is `res_down` with the suspension's bound: a note attacked AT
the strong cell is an appoggiatura and unbounded, a note HELD into it must be left -- its
successor attacked -- before the next strong cell. Without the bound the committed pair
`prize_C_11_00` held a fourth through both strong beats of its second bar, 'resolved' three
beats later onto another fourth, and blind Bob refused it (2026-09-23).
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

from common.constants import PIECE_FOURTH_SEMITONE_CLASS, PIECE_THIRD_SEMITONE_CLASSES
from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals

# The literal semitone distances at which an OTHER voice sits a third BELOW the fourth's lower
# member -- a positive third-class interval, at the octave or any octave above it. This mirrors
# the checker's `(lower - other) % 12 in PIECE_THIRD_SEMITONE_CLASSES and (lower - other) > 0`
# (piece_checker_consonance.chord_context_consonant) on the grid, so solver and checker agree
# on the 6/3 fourth (feasible = legal). Bounded by the 7-bit MIDI span.
_THIRD_BELOW_DISTANCES: list[tuple[int]] = [
    (v,) for v in range(1, 128) if v % 12 in PIECE_THIRD_SEMITONE_CLASSES  # lawcheck: L028 octave-reduced semitone distance
]


def add_unprepared_dissonance(
    gm: GridModel, vt: Verticals, md: Melodic, hi: int = 0, lo: int = 1,
    others: tuple[int, ...] = (),
) -> None:
    """No untreated, >=1/8-weight strong-beat dissonance on the *vt* pair (voices *hi*, *lo*;
    default the 2-voice S+CS1 pair). *others* are the remaining sounding voice indices: when a
    third voice sits a third below the fourth's lower member the fourth is a 6/3 triad and
    consonant (R2.6(a), #0100), so it is spared -- exactly the checker's chord-context fourth.
    Two-voice byte-identical: with no *others* the relaxation is absent."""
    m: cp_model.CpModel = gm.model
    tag: str = f"{hi}{lo}"
    for c in range(gm.n_cells):
        if not gm.geom.strong[c]:
            continue
        pass_hi = _passing(m, md, hi, c, tag=tag)
        pass_lo = _passing(m, md, lo, c, tag=tag)
        # consonant | some voice short (weight gate skips) | some voice treats it | 6/3 fourth.
        clause: list = [
            vt.consonant[c],
            md.long_note[hi][c].negated(),
            md.long_note[lo][c].negated(),
            _resolves_in_time(m=m, gm=gm, md=md, v=hi, c=c, tag=tag), pass_hi,
            _resolves_in_time(m=m, gm=gm, md=md, v=lo, c=c, tag=tag), pass_lo,
        ]
        supported = _chord_supported_fourth(
            m=m, gm=gm, vt=vt, lo=lo, others=others, c=c, tag=tag)
        if supported is not None:
            clause.append(supported)
        m.add_bool_or(clause)


def _chord_supported_fourth(
    *, m: cp_model.CpModel, gm: GridModel, vt: Verticals, lo: int,
    others: tuple[int, ...], c: int, tag: str,
) -> cp_model.IntVar | None:
    """A reified bool == (this cell's pair interval is a perfect fourth AND some *other* voice
    sits a third below the fourth's lower member -- the `lo` voice, since crossing is forbidden
    on every sounding pair). None when there is no other voice (the 2-voice path), so the
    disjunction is unchanged. Mirrors piece_checker_consonance.chord_context_consonant."""
    if not others:
        return None
    is_fourth: cp_model.IntVar = m.new_bool_var(f"is4_{tag}_{c}")
    m.add(vt.icls[c] == PIECE_FOURTH_SEMITONE_CLASS).only_enforce_if(is_fourth)
    m.add(vt.icls[c] != PIECE_FOURTH_SEMITONE_CLASS).only_enforce_if(is_fourth.negated())
    below: list[cp_model.IntVar] = []
    for o in others:
        dv: cp_model.IntVar = m.new_int_var(-127, 127, f"tbdiff_{tag}_{o}_{c}")
        m.add(dv == gm.midi[lo][c] - gm.midi[o][c])
        tb: cp_model.IntVar = m.new_bool_var(f"third_below_{tag}_{o}_{c}")
        m.add_allowed_assignments([dv], _THIRD_BELOW_DISTANCES).only_enforce_if(tb)
        m.add_forbidden_assignments([dv], _THIRD_BELOW_DISTANCES).only_enforce_if(tb.negated())
        below.append(tb)
    any_below: cp_model.IntVar = m.new_bool_var(f"any_third_below_{tag}_{c}")
    m.add_bool_or(below).only_enforce_if(any_below)
    m.add_bool_and([b.negated() for b in below]).only_enforce_if(any_below.negated())
    supported: cp_model.IntVar = m.new_bool_var(f"fourth_supported_{tag}_{c}")
    m.add_bool_and([is_fourth, any_below]).only_enforce_if(supported)
    m.add_bool_or([is_fourth.negated(), any_below.negated()]).only_enforce_if(supported.negated())
    return supported


def _resolves_in_time(
    *, m: cp_model.CpModel, gm: GridModel, md: Melodic, v: int, c: int, tag: str,
) -> cp_model.IntVar:
    """A bool == (the note sounding at strong cell *c* resolves down by step, AND -- when it was
    HELD into *c* -- its successor is attacked before the next strong cell). The window starts at
    *c* itself, so an attack there (an appoggiatura) satisfies the bound whatever follows. With
    no later strong cell in the grid the bound is vacuous: `res_down` already needs a successor
    attack inside it. Fully reified, as `_passing` is, so it cannot be set true spuriously."""
    later: int | None = next((k for k in range(c + 1, gm.n_cells) if gm.geom.strong[k]), None)
    if later is None:
        return md.res_down[v][c]
    window: list[cp_model.IntVar] = [gm.attack[v][k] for k in range(c, later)]
    timely: cp_model.IntVar = m.new_bool_var(f"timely_{tag}_{v}_{c}")
    m.add_bool_or(window).only_enforce_if(timely)
    m.add_bool_and([a.negated() for a in window]).only_enforce_if(timely.negated())
    b: cp_model.IntVar = m.new_bool_var(f"rdt_{tag}_{v}_{c}")
    m.add_bool_and([md.res_down[v][c], timely]).only_enforce_if(b)
    m.add_bool_or([md.res_down[v][c].negated(), timely.negated()]).only_enforce_if(b.negated())
    return b


def _passing(m: cp_model.CpModel, md: Melodic, v: int, c: int, tag: str = "") -> cp_model.IntVar:
    """A bool == (approached by step AND left by step) -- the accented passing /
    neighbour treatment. Fully reified so it cannot be set true spuriously."""
    b: cp_model.IntVar = m.new_bool_var(f"pass_{tag}_{v}_{c}")
    m.add_bool_and([md.step_into[v][c], md.left_step[v][c]]).only_enforce_if(b)
    m.add_bool_or([md.step_into[v][c].negated(), md.left_step[v][c].negated()]).only_enforce_if(b.negated())
    return b
