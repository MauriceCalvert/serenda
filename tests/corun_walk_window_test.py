"""A co-run walks at the relief pace only in a bar ONE chord holds (`planner.spun_corun_fill._literal`).

Under a mid-bar chord change the relief pace's slower attacks can leave a chord window with no onset, where the
co-runner must attack at every change -- prelude Am/1001's bars 16 and 19 change chord on beat 2, and the plan
died on `max()` of the empty window (found 2026-10-09). MUST-ACCEPT: that plan now fills; the falsifier is the
plan itself, which raises without the rule.
"""
from __future__ import annotations

from common.constants_figuration import FIGURE_FAMILY_CORUN
from common.testing.spun_plans import plan_prefix
from planner.register_driver_step import attach_register_plan
from planner.spun_lines import plan_spun_lines
from tracer import NULL_TRACER


def check_a_corun_under_a_mid_bar_change_fills() -> None:
    p = plan_prefix(genre="prelude", seed=1001, home_key="Am")
    assert any(f.figure_family == FIGURE_FAMILY_CORUN for f in p.plan.figurations), "the plan holds no co-run turn"
    planned = attach_register_plan(plan=p.plan, scoring=p.scoring, brief=p.brief, tracer=NULL_TRACER,
                                   final_request=None)
    filled = plan_spun_lines(plan=planned, scoring=p.scoring, brief=p.brief)
    assert any(f.figure_family == FIGURE_FAMILY_CORUN for f in filled.figurations)
