"""The preference solves: the objective-ranked front and the drawn production fill
(design S11.9/S11.11). Split from `solve` under M008; `solve` re-exports both names,
so callers keep importing from `counterpoint.solve` unchanged.
"""

import random

from ortools.sat.python import cp_model

from counterpoint.extract import SolvedPair, extract_pair
from counterpoint.frame import SolveFrame
from counterpoint.laws import build_legal_model
from counterpoint.model_grid import GridModel

# Deterministic-time budget per optimisation solve (the old solver's #0020 device: the
# same search effort on any machine, at the old CS-solve scale). The incumbent at
# timeout is still a legal, high-preference pair -- OPTIMAL is not required, so a hard
# frame degrades to best-found rather than grinding: at 8.0 a 2-bar frame took minutes
# per solve (measured via the library-fill test); 2.0 keeps a solve at seconds while
# the incumbent under this objective is already run-shaped.
_BEST_SOLVE_DTIME: float = 2.0


def _max_solver() -> cp_model.CpSolver:
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.max_deterministic_time = _BEST_SOLVE_DTIME
    return solver


def _distinctness_cut(gm: GridModel, value) -> None:
    """Forbid the solution *value* reads: at least one attack flips or one sounding
    midi differs. The no-good cut that makes successive solve_best solutions distinct."""
    m = gm.model
    literals: list = []
    for v in range(gm.frame.n_voices):
        for c in range(gm.n_cells):
            atk = gm.attack[v][c]
            literals.append(atk.negated() if value(atk) == 1 else atk)
            ne = m.new_bool_var(f"cut_{v}_{c}_{len(literals)}")
            m.add(gm.midi[v][c] != value(gm.midi[v][c])).only_enforce_if(ne)
            m.add(gm.midi[v][c] == value(gm.midi[v][c])).only_enforce_if(ne.negated())
            literals.append(ne)
    m.add_bool_or(literals)


def solve_best(frame: SolveFrame, limit: int) -> list[SolvedPair]:
    """The top-*limit* legal pairs by the preference objective (design S11.9): one
    maximised solve per pair, each next solve cut away from the previous solutions.
    Hard constraints are the unchanged legal set; the objective only ranks it. This is
    the FREE-RHYTHM ranked front -- the objective's diagnostic probe (and its tests);
    the production fill draws rhythm from the corpus mix instead (solve_drawn), because
    the movement rewards monetise "attack everywhere" and 16th-run monoculture won the
    free front (audition, S11.11)."""
    from counterpoint.objective import add_objective
    gm, vt, md = build_legal_model(frame=frame)
    add_objective(gm=gm, vt=vt, md=md)
    out: list[SolvedPair] = []
    for _ in range(limit):
        solver = _max_solver()
        status = solver.solve(gm.model)
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            break
        # solver.value stays readable after the solve; extract first, then cut the
        # model away from this solution for the next iteration.
        out.append(extract_pair(gm=gm, value=solver.value))
        _distinctness_cut(gm=gm, value=solver.value)
    return out


def solve_drawn(frame: SolveFrame, limit: int, rng: random.Random) -> list[SolvedPair]:
    """*limit* draws of the production fill (design S11.11): per draw, the subject
    TAIL rhythm (behind any pinned head) is drawn from the SOPRANO note-value mix and the
    whole CS rhythm from the slower BASS mix (CS_NOTE_VALUE_SHARE), both pinned, then ONE
    maximised solve chooses the pitches. Drawing the CS from the bass mix stops it matching
    the subject's speed (the fast-bass defect). Rhythm variety comes from the corpus
    distributions, melodic quality from the objective, legality from the unchanged laws. An
    infeasible draw (a rhythm no clean counterpoint fits in this mode) yields nothing and the
    next draw proceeds."""
    from dataclasses import replace

    from counterpoint.duration_window import CS_NOTE_VALUE_SHARE, DurationWindow
    from counterpoint.frame import VOICE_COUNTERSUBJECT
    from counterpoint.law_rhythm import add_attack_pattern
    from counterpoint.objective import add_objective
    from counterpoint.rhythm_draw import draw_durations
    # The CS draws to the longest measured bass value (minim/semibreve) -- beyond the subject
    # window's crotchet cap. Its draw window shares the grid unit but reaches that ceiling, and
    # voice 1's sustain cap is lifted to match so a held bass note is legal. The subject
    # window (frame.window) and voice 0 are untouched.
    cs_longest = max(CS_NOTE_VALUE_SHARE)
    cs_window = DurationWindow(longest=cs_longest, ratiospan=frame.window.unit / cs_longest)
    cs_frame = replace(frame, voice_max_cells={
        **(frame.voice_max_cells or {}), VOICE_COUNTERSUBJECT: cs_window.max_cells})
    out: list[SolvedPair] = []
    head_span = frame.head.span if frame.head is not None else None
    for _ in range(limit):
        gm, vt, md = build_legal_model(frame=cs_frame)
        tail_budget = frame.span_end - (head_span or 0)
        if head_span is None:
            add_attack_pattern(gm=gm, v=0, start_cell=0, durations=draw_durations(
                rng=rng, budget=frame.span_end, window=frame.window))
        elif tail_budget > 0:
            start = head_span / frame.window.unit
            assert start.denominator == 1, f"head span {head_span} off the grid"
            add_attack_pattern(gm=gm, v=0, start_cell=int(start), durations=draw_durations(
                rng=rng, budget=tail_budget, window=frame.window))
        add_attack_pattern(gm=gm, v=VOICE_COUNTERSUBJECT, start_cell=0, durations=draw_durations(
            rng=rng, budget=frame.span_end, window=cs_window,
            note_value_share=CS_NOTE_VALUE_SHARE))
        add_objective(gm=gm, vt=vt, md=md)
        solver = _max_solver()
        status = solver.solve(gm.model)
        if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            out.append(extract_pair(gm=gm, value=solver.value))
    return out
