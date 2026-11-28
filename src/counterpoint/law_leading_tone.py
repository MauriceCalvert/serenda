# Degree convention: 1-based (tonic=1, leading tone=7)

"""The minor leading-tone spelling as CP-SAT hard constraints (design S5, stage E).

A SPELLING law, not a melodic-taste law: it decides which PITCH a degree sounds, never
which degree is chosen, so it belongs in the legal set. In a minor key the cell table
offers degree 6 and degree 7 in both natural and raised form (counterpoint_spelling); this
law pins the choice from melodic context, on gm.pos deltas, reproducing theory.leading_tone
(the compose-side spell_line convention) so the certified pair SOUNDS what it is certified as:

  A. an attacked degree 7 is raised iff it is NOT left by a descending step (a falling
     leading tone is no leading tone -- raised on an ascent, a leap, a repeat, or as the
     last note; natural only on a descending second);
  B. an attacked degree 6 is raised iff it steps UP into a raised leading tone (the
     melodic-minor ascent -- otherwise the augmented second is only priced, as a leap);
  C. within one cell no two voices sound degree 7 in different spellings (the false
     relation the third listening flagged).

Applied to the FREELY-SOLVED voices; a frozen (library-committed) voice keeps its certified
spelling, so clause C spans only pairs with a solved member. The V-slot unconditional raise
is gone -- the warrant no longer decides the spelling, this law does, so the report's mixed
bar-1-natural / bar-2-raised prizes disappear by construction. Added only in a minor frame
(majors carry no alteration and the law is a no-op there).
"""

from dataclasses import dataclass, field

from ortools.sat.python import cp_model

from counterpoint.counterpoint_spelling import degree_positions, raised_rows
from counterpoint.law_leading_tone_reify import (
    carry_from_next, member, pos_step_into, reify_and,
)
from counterpoint.model_grid import GridModel
from theory.leading_tone import LEADING_TONE_DEGREE, SUBMEDIANT_DEGREE

_STEP_DOWN: int = -1
_STEP_UP: int = 1


@dataclass  # L022-exempt: per-voice reified-flag accumulator, populated in _spelling_flags
class _Flags:
    """Per voice, per cell reified booleans (indexed [v][c]) the clauses read."""
    deg7: list[list[cp_model.IntVar]] = field(default_factory=list)    # sounds degree 7
    deg6: list[list[cp_model.IntVar]] = field(default_factory=list)    # sounds degree 6
    raised: list[list[cp_model.IntVar]] = field(default_factory=list)  # sounds the raised spelling
    raised7: list[list[cp_model.IntVar]] = field(default_factory=list)  # sounds a raised leading tone


def add_leading_tone(gm: GridModel, solved_voices: tuple[int, ...]) -> None:
    """Add the minor leading-tone / melodic-minor spelling law over *solved_voices* (the
    freely-spelled voices). Reifies the spelling flags for EVERY voice (clause C reads a
    frozen neighbour too), then pins clauses A and B on the solved voices and clause C on
    every pair with a solved member."""
    key: str = gm.frame.key
    assert all(s.local_key == key for s in gm.frame.slots), (
        "law_leading_tone assumes one spelling key across the frame (a subject does not modulate)"
    )
    fl: _Flags = _spelling_flags(gm=gm, key=key)
    for v in solved_voices:
        _leading_tone_voice(gm=gm, fl=fl, v=v)
        _melodic_minor_voice(gm=gm, fl=fl, v=v)
    _cross_relation(gm=gm, fl=fl, solved_voices=solved_voices)


def add_natural_minor(gm: GridModel) -> None:
    """Forbid every raised spelling in every voice and cell: the minor frame sounds the natural scale, so the
    solver offers the sixth and seventh only as the white keys of A minor. The leading-tone law is not added
    (it decides between spellings, and only one is left)."""
    key: str = gm.frame.key
    for v in range(gm.n_voices):
        lo, hi = gm.frame.voice_ranges[v]
        rows: list[tuple[int, int]] = raised_rows(key, lo, hi)
        for c in range(gm.n_cells):
            gm.model.add_forbidden_assignments([gm.pos[v][c], gm.midi[v][c]], rows)


def _spelling_flags(gm: GridModel, key: str) -> _Flags:
    fl: _Flags = _Flags()
    for v in range(gm.n_voices):
        d7, d6, rz, r7 = _voice_flags(gm=gm, v=v, key=key)
        fl.deg7.append(d7)
        fl.deg6.append(d6)
        fl.raised.append(rz)
        fl.raised7.append(r7)
    return fl


def _voice_flags(
    gm: GridModel, v: int, key: str,
) -> tuple[list, list, list, list]:
    m: cp_model.CpModel = gm.model
    lo, hi = gm.frame.voice_ranges[v]
    rows: list[tuple[int, int]] = raised_rows(key, lo, hi)
    deg7_pos: list[tuple[int, ...]] = [(p,) for p in degree_positions(LEADING_TONE_DEGREE)]
    deg6_pos: list[tuple[int, ...]] = [(p,) for p in degree_positions(SUBMEDIANT_DEGREE)]
    d7: list = []
    d6: list = []
    rz: list = []
    r7: list = []
    for c in range(gm.n_cells):
        d7c = member(m, [gm.pos[v][c]], deg7_pos, f"d7_{v}_{c}")
        d6c = member(m, [gm.pos[v][c]], deg6_pos, f"d6_{v}_{c}")
        rzc = member(m, [gm.pos[v][c], gm.midi[v][c]], rows, f"raz_{v}_{c}")
        d7.append(d7c)
        d6.append(d6c)
        rz.append(rzc)
        r7.append(reify_and(m, d7c, rzc, f"r7_{v}_{c}"))
    return d7, d6, rz, r7


def _leading_tone_voice(gm: GridModel, fl: _Flags, v: int) -> None:
    """Clause A: an attacked degree 7 is raised iff not left by a descending step
    (raised + descends == 1, i.e. raised == NOT descends, at a degree-7 attack)."""
    m: cp_model.CpModel = gm.model
    desc = carry_from_next(gm=gm, v=v, tag="desc",
                           value=pos_step_into(gm=gm, v=v, direction=_STEP_DOWN, tag="dn"))
    for c in range(gm.n_cells):
        m.add(fl.raised[v][c] + desc[c] == 1).only_enforce_if([gm.attack[v][c], fl.deg7[v][c]])


def _melodic_minor_voice(gm: GridModel, fl: _Flags, v: int) -> None:
    """Clause B: an attacked degree 6 is raised iff it steps up into a raised leading tone."""
    m: cp_model.CpModel = gm.model
    asc = carry_from_next(gm=gm, v=v, tag="asc",
                          value=pos_step_into(gm=gm, v=v, direction=_STEP_UP, tag="up"))
    succ7 = carry_from_next(gm=gm, v=v, value=fl.raised7[v], tag="succ7")
    for c in range(gm.n_cells):
        into_raised7 = reify_and(m, asc[c], succ7[c], f"mm_{v}_{c}")
        m.add(fl.raised[v][c] == into_raised7).only_enforce_if([gm.attack[v][c], fl.deg6[v][c]])


def _cross_relation(gm: GridModel, fl: _Flags, solved_voices: tuple[int, ...]) -> None:
    """Clause C: within one cell no two voices sound degree 7 in different spellings, for
    every voice pair with at least one solved member (a fully-frozen pair is already
    certified and is not re-constrained)."""
    m: cp_model.CpModel = gm.model
    solved: set[int] = set(solved_voices)
    for a in range(gm.n_voices):
        for b in range(a + 1, gm.n_voices):
            if a not in solved and b not in solved:
                continue
            for c in range(gm.n_cells):
                m.add(fl.raised[a][c] == fl.raised[b][c]).only_enforce_if(
                    [fl.deg7[a][c], fl.deg7[b][c]])
