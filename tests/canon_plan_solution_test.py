"""The canon is SOLVED ONCE, at plan time (spec S3.5).

An `inferred` grid is read off the notes the pair sounds, so the solve has to precede the grid, and
the grid has to precede the free bass that harmonises it. The solution therefore rides the plan and
the render mints from it -- which also closes the seam it replaces: a render-time re-solve could
disagree with the grid the plan was built on and nothing would say so.
"""

import random
from fractions import Fraction
from types import SimpleNamespace

import pytest

from canon.canon_candidate import SolveCtx
from canon.canon_schedule import key_spans
from canon.canon_solver import solve
from canon.canon_span_plan import span_schedule
from canon.canon_spec import spec_from_block
from canon.canon_vocab import cell_vocabulary
from common.constants import CANON_CELL_FAMILIES
from common.domain import DramaturgicArc, FormalPlan, HarmonicGrid, HarmonicSlot
from common.domain_canon import SolverWeights
from composition_model.base import PlanSpans
from composition_model.canon_engine_model import CanonEngineModel, _reported_progression
from weave.weave_line import WeaveLine
from weave.weave_place import seat_octave_for

_KEY = "C"
_METRE = (4, 4)
_BAR = Fraction(1)
_COMPASS = {0: (48, 84), 1: (36, 72)}
_SUBJECT = WeaveLine((1, 2, 3, 4, 5, 4, 3, 2),
                     (Fraction(1, 8), Fraction(1, 8), Fraction(1, 16), Fraction(1, 16),
                      Fraction(1, 8), Fraction(1, 8), Fraction(1, 8), Fraction(1, 4)),
                     (0, 1, 2, 3, 4, 3, 2, 1), "S")


def _spec():
    return spec_from_block(block={"distance_bars": 4, "interval_semitones": -12},
                           presets_dir=None, voice_count=2, bar_length=_BAR,
                           voice_bodies={0: "kb", 1: "kb"}, ground=(1, 4, 5, 1))


def _ctx(spec, *, body_end=Fraction(12)) -> SolveCtx:
    seats = {v.voice: seat_octave_for(line=_SUBJECT, key=_KEY, level=v.map.level,
                                      band=_COMPASS[v.voice],
                                      centre=sum(_COMPASS[v.voice]) // 2)
             for v in spec.voices}
    keys = key_spans(key_journey=[(1, _KEY)], body_end=body_end, bar_length=_BAR)
    return SolveCtx(
        spec=spec, key=_KEY, metre=_METRE, compass=_COMPASS, seats=seats,
        vocab=cell_vocabulary(subject=_SUBJECT), steps=(-2, -1, 1, 2),
        weights=SolverWeights(node_budget=2000, w_clash=1.0, w_arch=0.25, w_fidelity=0.1,
                                    max_fast_run=0),
        lookback=Fraction(2), body_end=body_end, node_budget=2000, target_pl=0, arch_span=7,
        spans=keys, link_max=Fraction(1, 4), link_steps=(-1, 1),
        schedule=span_schedule(keys=keys, opening_end=_SUBJECT.total, body_end=body_end,
                               bar_length=_BAR, families=CANON_CELL_FAMILIES,
                               rng=random.Random(0)))


def _slot(start: Fraction, root_pc: int, chord: set[int]) -> HarmonicSlot:
    return HarmonicSlot(start=start, end=start + _BAR, local_key=_KEY, function="T", numeral="I",
                        root_pc=root_pc, chord_pcs=frozenset(chord),
                        raised_natural_pcs=frozenset(), is_dominant_prep=False)


# ---- the solution is carried, not re-derived ----------------------------------------------------

def check_the_plan_spans_carry_the_solved_canon() -> None:
    grid = HarmonicGrid(slots=(_slot(Fraction(0), 0, {0, 4, 7}),))
    assert PlanSpans(entries=[], episodes=[], figurations=[], harmonic_grid=grid).canon is None
    sol = solve(ctx=_ctx(_spec()), subject=_SUBJECT)
    assert sol is not None
    spans = PlanSpans(entries=[], episodes=[], figurations=[], harmonic_grid=grid, canon=sol)
    assert spans.canon is sol


def check_a_second_solve_of_the_same_context_gives_the_same_canon() -> None:
    """Determinism (A005) is what makes storing the solution safe: the draw's solve, the plan's and
    any re-solve are one line, so nothing downstream can drift from what was planned."""
    first = solve(ctx=_ctx(_spec()), subject=_SUBJECT)
    second = solve(ctx=_ctx(_spec()), subject=_SUBJECT)
    assert first is not None and second is not None
    assert first.generators["dux"] == second.generators["dux"]
    assert [(p.onset, p.pitch, p.duration, p.voice) for p in first.placed] == \
           [(p.onset, p.pitch, p.duration, p.voice) for p in second.placed]


# ---- the render refuses a plan that carries none -------------------------------------------------

def check_the_render_refuses_a_plan_without_its_solved_canon() -> None:
    grid = HarmonicGrid(slots=(_slot(Fraction(0), 0, {0, 4, 7}),))
    brief = SimpleNamespace(canon_spec=_spec(), subject_key_path=[_KEY], seed=1000,
                            home_key=_KEY, metre=_METRE)
    plan = FormalPlan(
        genre="test", voice_count=2, total_bars=8, body_bars=8, bar_length=_BAR, entries=[],
        episodes=[], cadences=[], arc=DramaturgicArc(climax_bar=1, tension_curve=[0.5] * 8,
                                                     register_apex={}),
        harmonic_grid=grid, coverage_validated=True)
    with pytest.raises(AssertionError, match="carries no solved canon"):
        CanonEngineModel().render_model_body(
            brief=brief, plan=plan, pair=object(), scoring=None, bar_length=_BAR, tracer=None)


# ---- the reported progression is the piece's own harmony -----------------------------------------

def check_the_reported_progression_is_read_off_the_grid() -> None:
    """A figuration span REPORTS what it is playing. Under an inferred grid the declared `ground:`
    describes nothing, so the report comes from the grid the piece was planned against."""
    grid = HarmonicGrid(slots=(_slot(Fraction(0), 0, {0, 4, 7}),
                               _slot(_BAR, 7, {7, 11, 2}),
                               _slot(2 * _BAR, 5, {5, 9, 0})))
    assert _reported_progression(grid=grid, key=_KEY, bars=3, bl=_BAR) == (1, 5, 4)


def check_a_borrowed_root_cannot_be_reported_as_a_degree() -> None:
    grid = HarmonicGrid(slots=(_slot(Fraction(0), 1, {1, 5, 8}),))
    with pytest.raises(AssertionError, match="not a natural\\s+degree of"):
        _reported_progression(grid=grid, key=_KEY, bars=1, bl=_BAR)
