"""Step-9 STAGE A: the ThroughComposed deploy reproduces the shipped arch (doc SS10).

The regression anchor as a mechanical gate: the engine, resolving
prelude.through_composed.major and drawing a seed, deploys FigurationSpec spans
byte-EQUAL to PreludeArchModel._phase_spans (the shipped prelude), except the
drawn spun_cell payload. Ships the fixtures it must reject (a wrong pedal degree,
a swapped lead_role, an off-by-one sizing would all fail the equality gate; a
too-short piece raises the spin floor).
"""
import random
from dataclasses import replace

import pytest

from baroque_grammar.cell_vocab_mined import mined_cells
from baroque_grammar.plan import Plan
from baroque_grammar.planner_draw import draw_plan
from baroque_grammar.prelude_ids import TC_MAJOR
from baroque_grammar.prelude_tree import registry
from baroque_grammar.resolve import resolve
from composition_model.grammar_deploy.verb_deploy import deploy_specs
from composition_model.prelude_arch import _phase_spans

_KEY = "C"


def _plan(*, leaf: str = TC_MAJOR, seed: int = 1000) -> tuple:
    ground = resolve(registry=registry(), leaf_id=leaf)
    plan: Plan = draw_plan(
        ground=ground, cells=mined_cells(), rng=random.Random(seed), seed=seed,
        home_keys=(_KEY,), away_poles=("dominant", "relative"))
    return ground, plan


def check_deploy_reproduces_phase_spans_layout():
    """For a range of body lengths, the deployed spans (spun_cell blanked) equal
    the shipped _phase_spans exactly -- the byte-level regression anchor."""
    ground, plan = _plan()
    for body_end in (13, 16, 20, 30, 41):
        got = [replace(s, spun_cell=None) for s in deploy_specs(
            ground=ground, plan=plan, body_end=body_end)]
        want = _phase_spans(home_key=_KEY, body_end=body_end)
        assert got == want, body_end


def check_deploy_stamps_the_drawn_cell_on_material_spans():
    """The three spun spans carry the drawn cell; the two pedals carry none."""
    ground, plan = _plan()
    specs = deploy_specs(ground=ground, plan=plan, body_end=30)
    spun = [s for s in specs if s.figure_family == "spun_gesture"]
    pedals = [s for s in specs if s.figure_family == "pedal"]
    assert len(spun) == 3 and all(s.spun_cell is not None for s in spun)
    assert all(s.spun_cell.intervals == plan.cell.intervals for s in spun)
    assert len(pedals) == 2 and all(s.spun_cell is None for s in pedals)


def check_deploy_pedal_degrees_dominant_then_tonic():
    """GATHER deploys the dominant pedal (5) then the tonic pedal (1) -- 3 then 2 bars."""
    ground, plan = _plan()
    pedals = [s for s in deploy_specs(ground=ground, plan=plan, body_end=30)
              if s.figure_family == "pedal"]
    assert [s.pedal_degree for s in pedals] == [5, 1]
    assert [s.bars for s in pedals] == [3, 2]


def check_close_reserves_no_span():
    """CLOSE emits no figuration: five spans (STATE,SPIN,SWAP,GATHER,GATHER), not six."""
    ground, plan = _plan()
    assert len(deploy_specs(ground=ground, plan=plan, body_end=30)) == 5


def check_carrier_swap_second_spin_leads_bass():
    """The SWAP span trades the figure to the bass (carrier-swap); the first spin leads soprano."""
    ground, plan = _plan()
    spun = [s for s in deploy_specs(ground=ground, plan=plan, body_end=30)
            if s.figure_family == "spun_gesture"]
    assert [s.lead_role for s in spun] == ["soprano", "soprano", "bass"]


def check_deploy_too_few_bars_rejected():
    """A body too short for the spin floor is a located sizing error (matches _phase_spans)."""
    ground, plan = _plan()
    with pytest.raises(AssertionError, match=r"need >= 4"):
        deploy_specs(ground=ground, plan=plan, body_end=12)
