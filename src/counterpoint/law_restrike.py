"""The countersubject RE-STRIKE cap as a CP-SAT constraint (R1, ruling 2026-09-29; subject_quality_first.md P7).

R1: "No more than ONE repeated note (adjacent re-struck identical MIDI pitch) in each of the subject, CS1 and CS2 --
in the LIBRARY SWEEP only." The subject is composed and frozen, so its cap is its composer's; this law caps the two
SOLVED countersubject voices: CS1 in `solve_complex`, CS2 in `solve_layered`. A re-strike is an attack that does not
move: `gm.attack[v][c]` AND NOT `md.moved[v][c]`, and `md.moved` is a change of `gm.midi` -- the realised concert
MIDI, the minor leading-tone raise bound into it by law_leading_tone -- so this counts exactly an attacked note that
sounds the MIDI pitch of the note before it. A same-letter chromatic step (G then G-sharp at one staff position)
moves, and is no re-strike: the count `counterpoint.line_restrikes.restrikes` makes of the exported line (equal pitch
level AND equal alteration), which the sweep gates re-read. Each re-strike is reified in this law's own variables
with objective_attack's two clauses (the objective reifies none for a countersubject voice: its bass profile prices
no repeat).

WHO passes the cap: every caller names `restrike_max` (REQUIRED, L031 -- no caller gets "off" by silence). The library
sweep passes common.constants.LIBRARY_LINE_RESTRIKE_MAX; an imported subject's countersubjects pass None, which adds
nothing (the ruling's "library sweep only"). It is NEVER registered in `laws.build_legal_model`, which would cap the
frozen subject and every conformance suite. An operator-ruled BOUND on the solved countersubject voices only, and so a
stated exception to the legal set's commitment 3 (counterpoint_solver_legal_set.md sec 2; the sec 20 span-law
pattern): a line with more re-strikes than the cap is not in the library's feasible set, and the solve takes its
next-best moving note instead.
"""
from ortools.sat.python import cp_model

from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel


def add_restrike_cap(gm: GridModel, md: Melodic, v: int, cap: int | None) -> None:
    """Voice *v* re-strikes at most *cap* notes (an attacked cell whose MIDI equals the cell before it). None adds
    nothing: the caller is not the library sweep."""
    if cap is None:
        return
    assert 0 <= v < gm.n_voices, f"voice {v} is not in a {gm.n_voices}-voice model"
    assert isinstance(cap, int) and cap >= 0, f"a re-strike cap is a non-negative note count, got {cap!r}"
    m: cp_model.CpModel = gm.model
    restruck: list[cp_model.IntVar] = []
    for c in range(1, gm.n_cells):
        r: cp_model.IntVar = m.new_bool_var(f"restrike_{v}_{c}")
        m.add_bool_and([gm.attack[v][c], md.moved[v][c].negated()]).only_enforce_if(r)
        m.add_bool_or([gm.attack[v][c].negated(), md.moved[v][c]]).only_enforce_if(r.negated())
        restruck.append(r)
    m.add(sum(restruck) <= cap)
