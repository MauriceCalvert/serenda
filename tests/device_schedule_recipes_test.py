"""Recipe loader + figure/device ISA tests (device_schedule_executor.md S12).

Positive + must-reject technical fixtures for the loader (E007: every validator ships a fixture
it rejects), plus the figure/device/figure-schedule ISA contracts. The key musical falsifier lives
here: sequence.up must develop=ascend and sequence.down develop=descend and they must NOT be
equal -- the "seq.up folds onto seq.down" defect the rework fixes.
"""
from fractions import Fraction

import pytest

from common.constants_two_voice_contract import CONTRACT_SWAP_DIALOGUE
from common.domain import GestureCell
from device_schedule.device_schedule_device_isa import realise_device
from device_schedule.device_schedule_grammar_recipes import load_recipes, parse_recipes
from device_schedule.device_schedule_figure_isa import PRIMITIVES, bind_figure
from device_schedule.device_schedule_figure_schedule import bar_figures, draw_figure
from planner.device_schedule_owner import plan_owner_schedule
from planner.owner_clock import OwnerParts
import random


def _good() -> dict:
    """A minimal well-formed recipes mapping."""
    return {
        "figures": {
            "F.subject": {"realize": "state_subject"},
            "F.arpeggio": {"realize": "broken_chord"},
            "F.suspension": {"realize": "suspend"},
        },
        "devices": {
            "D.sequence.down": {"policy": "spin", "harmony": {"op": "sequence", "dir": "down"},
                                "develop": "descend", "span_bars": 6, "expands": {"F.subject": 100}},
            "D.pedal": {"policy": "pedal", "harmony": {"op": "pedal", "degree": 5},
                        "span_bars": 3, "expands": {"F.arpeggio": 100}, "bass_figure": "F.suspension"},
        },
        "rules": {
            "R.metricConsonance": {"enforce": "metric_consonance", "scope": "global"},
            "R.picardy": {"enforce": "raise_final_third", "scope": {"phase": "close"}},
        },
    }


def check_loads_shipped_base_recipes():
    r = load_recipes()
    assert {"D.sequence.down", "D.sequence.up", "D.trade", "D.pedal", "D.close"} <= set(r.devices)
    assert r.device("D.pedal").harmony.degree == 5
    assert r.rules["R.picardy"].scope.kind == "phase"


def check_parse_positive():
    r = parse_recipes(_good(), source="t")
    assert r.device("D.sequence.down").develop == "descend"
    assert r.device("D.pedal").bass_figure == "F.suspension"


def check_reject_unknown_figure_primitive():
    bad = _good()
    bad["figures"]["F.subject"]["realize"] = "teleport"
    with pytest.raises(AssertionError):
        parse_recipes(bad, source="t")


def check_reject_unknown_device_policy():
    bad = _good()
    bad["devices"]["D.pedal"]["policy"] = "levitate"
    with pytest.raises(AssertionError):
        parse_recipes(bad, source="t")


def check_reject_unknown_rule_checker():
    bad = _good()
    bad["rules"]["R.metricConsonance"]["enforce"] = "vibe_check"
    with pytest.raises(AssertionError):
        parse_recipes(bad, source="t")


def check_reject_malformed_scope():
    bad = _good()
    bad["rules"]["R.picardy"]["scope"] = {"phase": "close", "device": "D.close"}   # 2-key scope
    with pytest.raises(AssertionError):
        parse_recipes(bad, source="t")


def check_reject_a_pedal_holding_no_degree():
    """S1.0 C21: a pedal names the degree it holds at load, never defaulted to the tonic at realise."""
    bad = _good()
    bad["devices"]["D.pedal"]["harmony"] = {"op": "pedal"}
    with pytest.raises(AssertionError, match="is a pedal, which holds one scale degree"):
        parse_recipes(bad, source="t")


def check_reject_expands_unknown_figure():
    bad = _good()
    bad["devices"]["D.sequence.down"]["expands"] = {"F.ghost": 100}
    with pytest.raises(AssertionError):
        parse_recipes(bad, source="t")


def check_figure_isa_binds_every_shipped_figure():
    r = load_recipes()
    for figure in r.figures.values():
        assert bind_figure(figure) in {"spun_gesture", "arpeggio", "scalar", "pedal", "cadence"}
    assert "state_subject" in PRIMITIVES


def check_figure_isa_rejects_unbound_primitive():
    from device_schedule.device_schedule_recipe_types import FigureRecipe
    with pytest.raises(AssertionError):
        bind_figure(FigureRecipe(name="F.x", realize="nonesuch"))


def _cell() -> GestureCell:
    return GestureCell(intervals=(2, -3), durations=(Fraction(1, 16),) * 3)


# A device is HANDED its own slice of the piece-level root plan (planner.harmonic_grammar) and
# spends it; it derives no harmony for itself. The shared descending-fifths cursor that used to
# supply this was deleted at 47446dec -- one continuous circle across every span was the fabric
# defect the root-motion grammar replaced -- so these fixtures pass a slice, as the model does.
#
# A device is also HANDED its owners, one owner PART per bar (planner.device_schedule_owner): which
# part carries the figure is the owner schedule's, not the ISA's. The sequence devices are
# develop rosalias, seated on the part the texture preset's `develop` selector names (the first part in
# every shipped preset, K2), and the pedal holds its degree in the foundation under the arpeggio, so one
# other part runs it; each fixture hands an all-first-part slice. Only the trade's owners are PLANNED --
# as PARTS, which the ISA runs as they come (K3).
#
# A piece frame the trade fixture sits comfortably inside. The owner planner needs it for one
# thing: placing the piece's intensification, where the carrier-swap period halves. At 40 bars
# that falls at b26, past the 4-bar trade fixture below, so it exercises the UNESCALATED period.
_TOTAL: int = 40
# The two-part keyboard's owner parts (K3: the ISA runs parts): the first part, and the foundation that holds
# a pedal's degree.
_UPPER: int = 0
_FOUNDATION: int = 1


def _progression(bars: int) -> tuple[int, ...]:
    return tuple((1, 4, 5, 6, 2)[i % 5] for i in range(bars))


def check_sequence_up_ascends_and_down_descends_and_differ():
    r = load_recipes()
    up = realise_device(recipe=r.device("D.sequence.up"), start_bar=1, bars=4, key="C",
                        cell=_cell(), progression=_progression(4), owners=(_UPPER,) * 4,
                        foundation=_FOUNDATION)
    dn = realise_device(recipe=r.device("D.sequence.down"), start_bar=1, bars=4, key="C",
                        cell=_cell(), progression=_progression(4), owners=(_UPPER,) * 4,
                        foundation=_FOUNDATION)
    assert up[0].spun_develop == "ascend"
    assert dn[0].spun_develop == "descend"
    assert up[0].spun_develop != dn[0].spun_develop, "seq.up must NOT fold onto seq.down"


def check_trade_swaps_lead_part():
    r = load_recipes()
    # The swap is PLANNED (the owner schedule over this one trade block) and the ISA runs it: the
    # trade must cut its spans on the planned owners, so a planner or an ISA that stops swapping
    # fails here alike.
    parts = plan_owner_schedule(
        blocks=((1, 4, "D.trade"),), devices=r.devices, contract=CONTRACT_SWAP_DIALOGUE,
        total_bars=_TOTAL, migration=None, solo_part=0, seed=1,
        parts=OwnerParts(rotation=(0, 1), pedal=0, develop=0, spin=0, migration=1)).owners(start=1, bars=4)
    specs = realise_device(recipe=r.device("D.trade"), start_bar=1, bars=4, key="C",
                           cell=_cell(), progression=_progression(4), owners=parts, foundation=_FOUNDATION)
    leads = [s.lead_part for s in specs]
    # The carrier ALTERNATES, the upper part first. The turns are asymmetric -- an upper turn is the
    # mined period (2), a foundation turn `bass_led_bars` of it (1), section 5.17 -- so a 4-bar block is
    # S(2) B(1) S(1), not two equal turns; the invariant under test is the alternation.
    assert leads[0] == _UPPER and all(a != b for a, b in zip(leads, leads[1:])), (
        f"the trade must hand the carrier between the parts, the upper first, got {leads}")


def check_pedal_realises_pedal_family_on_the_degree():
    r = load_recipes()
    specs = realise_device(recipe=r.device("D.pedal"), start_bar=1, bars=3, key="C",
                           cell=_cell(), progression=_progression(3), owners=(_UPPER,) * 3,
                           foundation=_FOUNDATION)
    assert len(specs) == 1 and specs[0].figure_family == "pedal" and specs[0].pedal_degree == 5
    assert specs[0].lead_part == _UPPER


def check_a_device_is_refused_a_progression_that_does_not_match_its_span():
    """A device spends exactly one root degree per bar, so a slice of the wrong length means the
    block tiling and the piece-level plan disagree -- which must fail loud, not be padded. This
    replaces the deleted `next_progression` fixture: the shared fifths cursor it exercised is
    gone (47446dec), and the slice contract is what took its place."""
    r = load_recipes()
    with pytest.raises(AssertionError, match="root degrees"):
        realise_device(recipe=r.device("D.sequence.down"), start_bar=1, bars=4, key="C",
                       cell=_cell(), progression=_progression(3), owners=(_UPPER,) * 4,
                       foundation=_FOUNDATION)


def check_bar_figures_spin_is_all_subject_pedal_is_all_arpeggio():
    r = load_recipes()
    assert bar_figures(recipe=r.device("D.sequence.down"), bars=5) == ["F.subject"] * 5
    assert bar_figures(recipe=r.device("D.pedal"), bars=3) == ["F.arpeggio"] * 3


def check_draw_figure_is_distributional_and_seeded():
    # the general weighted-draw mechanism: a 2-figure expands must yield BOTH over many seeds, and
    # be deterministic per rng (falsifies a draw that ignores the weights / the rng).
    expands = (("F.arpeggio", 30), ("F.scale", 70))
    draws = [draw_figure(expands=expands, rng=random.Random(s)) for s in range(200)]
    assert set(draws) == {"F.arpeggio", "F.scale"}, "both figures must appear across seeds"
    assert draws.count("F.scale") > draws.count("F.arpeggio"), "the heavier weight must dominate"
    assert draw_figure(expands=expands, rng=random.Random(5)) == draw_figure(expands=expands, rng=random.Random(5))
