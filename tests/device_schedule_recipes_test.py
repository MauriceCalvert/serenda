"""Recipe loader + verb/device ISA tests (device_schedule_executor.md S12).

Positive + must-reject technical fixtures for the loader (E007: every validator ships a fixture
it rejects), plus the verb/device/verb-schedule ISA contracts. The key musical falsifier lives
here: sequence.up must develop=ascend and sequence.down develop=descend and they must NOT be
equal -- the "seq.up folds onto seq.down" defect the rework fixes.
"""
from fractions import Fraction

import pytest

from common.domain import GestureCell
from device_schedule.device_isa import next_progression, realise_device
from device_schedule.grammar_recipes import load_recipes, parse_recipes
from device_schedule.verb_isa import PRIMITIVES, bind_verb
from device_schedule.verb_schedule import bar_verbs, draw_verb
import random


def _good() -> dict:
    """A minimal well-formed recipes mapping."""
    return {
        "verbs": {
            "V.subject": {"realize": "state_subject"},
            "V.arpeggio": {"realize": "broken_chord"},
            "V.suspension": {"realize": "suspend"},
        },
        "devices": {
            "D.sequence.down": {"policy": "spin", "harmony": {"op": "sequence", "dir": "down"},
                                "develop": "descend", "span_bars": 6, "expands": {"V.subject": 100}},
            "D.pedal": {"policy": "pedal", "harmony": {"op": "pedal", "degree": 5},
                        "span_bars": 3, "expands": {"V.arpeggio": 100}, "bass_verb": "V.suspension"},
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
    assert r.device("D.pedal").bass_verb == "V.suspension"


def check_reject_unknown_verb_primitive():
    bad = _good()
    bad["verbs"]["V.subject"]["realize"] = "teleport"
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


def check_reject_expands_unknown_verb():
    bad = _good()
    bad["devices"]["D.sequence.down"]["expands"] = {"V.ghost": 100}
    with pytest.raises(AssertionError):
        parse_recipes(bad, source="t")


def check_verb_isa_binds_every_shipped_verb():
    r = load_recipes()
    for verb in r.verbs.values():
        assert bind_verb(verb) in {"spun_gesture", "arpeggio", "scalar", "pedal", "cadence"}
    assert "state_subject" in PRIMITIVES


def check_verb_isa_rejects_unbound_primitive():
    from device_schedule.recipe_types import VerbRecipe
    with pytest.raises(AssertionError):
        bind_verb(VerbRecipe(name="V.x", realize="nonesuch"))


def _cell() -> GestureCell:
    return GestureCell(intervals=(2, -3), durations=(Fraction(1, 16),) * 3)


def check_sequence_up_ascends_and_down_descends_and_differ():
    r = load_recipes()
    up = realise_device(recipe=r.device("D.sequence.up"), start_bar=1, bars=4, key="C",
                        cell=_cell(), cursor=[0])
    dn = realise_device(recipe=r.device("D.sequence.down"), start_bar=1, bars=4, key="C",
                        cell=_cell(), cursor=[0])
    assert up[0].spun_develop == "ascend"
    assert dn[0].spun_develop == "descend"
    assert up[0].spun_develop != dn[0].spun_develop, "seq.up must NOT fold onto seq.down"


def check_trade_swaps_lead_role():
    r = load_recipes()
    specs = realise_device(recipe=r.device("D.trade"), start_bar=1, bars=4, key="C",
                           cell=_cell(), cursor=[0])
    roles = [s.lead_role for s in specs]
    assert roles == ["soprano", "bass"], f"trade must alternate the carrier every 2 bars, got {roles}"


def check_pedal_realises_pedal_family_on_the_degree():
    r = load_recipes()
    specs = realise_device(recipe=r.device("D.pedal"), start_bar=1, bars=3, key="C",
                           cell=_cell(), cursor=[0])
    assert len(specs) == 1 and specs[0].figure_family == "pedal" and specs[0].pedal_degree == 5


def check_next_progression_advances_and_differs():
    cur = [0]
    a = next_progression(bars=3, cursor=cur)
    b = next_progression(bars=3, cursor=cur)
    assert cur[0] == 6 and a != b


def check_bar_verbs_spin_is_all_subject_pedal_is_all_arpeggio():
    r = load_recipes()
    assert bar_verbs(recipe=r.device("D.sequence.down"), bars=5) == ["V.subject"] * 5
    assert bar_verbs(recipe=r.device("D.pedal"), bars=3) == ["V.arpeggio"] * 3


def check_draw_verb_is_distributional_and_seeded():
    # the general weighted-draw mechanism: a 2-verb expands must yield BOTH over many seeds, and
    # be deterministic per rng (falsifies a draw that ignores the weights / the rng).
    expands = (("V.arpeggio", 30), ("V.scale", 70))
    draws = [draw_verb(expands=expands, rng=random.Random(s)) for s in range(200)]
    assert set(draws) == {"V.arpeggio", "V.scale"}, "both verbs must appear across seeds"
    assert draws.count("V.scale") > draws.count("V.arpeggio"), "the heavier weight must dominate"
    assert draw_verb(expands=expands, rng=random.Random(5)) == draw_verb(expands=expands, rng=random.Random(5))
