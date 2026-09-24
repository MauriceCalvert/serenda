"""The solo is PLANNED TACET (prelude_voices.md S10 S1.0 C7, C21; S1.4 B1, B3): the texture planner seats a D.solo
span's non-runner T, `(T, rest)`, off the owner schedule's `solo` turns -- the one statement of which bars are
solo -- the render renders that span's runner alone, never the voice the plan seats T, and the register plan
scripts that voice no window there.

On REAL plans of every spun-path Form over seeds 1-24 (`common.testing.spun_plans`, chosen by `requires_texture`,
never by genre name -- M010): the bars of the spans seating a voice T are EXACTLY the bars of the schedule's `solo`
turns (so no span straddles a solo turn's edge and every solo bar rests its walk), and in each such span the T voice
is the principal, the runner the rank-role figure voice, so the figure sounds whichever register leads (#0359).
The rule is evaluated at plan time (inside the stamp chain) and here on the finished plan, so a later stage that
moved a span fails here. The register plan's half (S1.4 B3): with the register plan attached as compose attaches
it (`attach_register_plan`, no final re-walk), every T bar's voice is None in the script and carries no lane --
the production presence assert (`register_presence`, in `run_register_plan`) covers the rest, and firing on any
seed fails this check first. The seeds must hold at least one T span, so neither check is passed on nothing.
Must-reject (E007): with the walk span builder blind to the solo, a real plan's T walk is scripted and the
production step refuses it by the presence rule's own name -- the wiring held by behaviour, not only by
register_wiring_test's read of the call site.

The render's half (runner alone, nothing in a T voice) is spun_runner_alone_test's and span_render_loop_test's;
the planner's START-bar key and the type's refusals are texture_plan_test's and span_texture_test's; the walk span
builder's tacet node is register_tacet_span_test's; the census re-walks the tiling as its own independent
cross-check (tools/plan_census_solo).
"""
import functools

import pytest

from common import voice_layout
from common.constants_texture import OWNER_CAUSE_SOLO
from common.domain_span_texture import SpanTexture
from common.testing.spun_plans import SpunPlan, spun_plans
from planner.register_driver_step import attach_register_plan, run_register_plan
from register.span_frame import span_roles
from tracer import NULL_TRACER

_SEEDS: tuple[int, ...] = tuple(range(1, 25))


@functools.cache
def _plans() -> tuple[SpunPlan, ...]:
    """The real plans, planned once for both checks."""
    return tuple(spun_plans(seeds=_SEEDS))


def check_the_tacet_spans_are_exactly_the_solo_turns() -> None:
    tacet_spans: int = 0
    for p in _plans():
        where = (p.brief.genre, p.brief.seed)
        owners = p.plan.owner_schedule
        assert owners is not None, where
        solo: set[int] = {b for t in owners.turns if t.cause == OWNER_CAUSE_SOLO for b in range(t.start, t.start + t.bars)}
        layout = voice_layout.from_scoring(scoring=p.scoring)
        tacet: set[int] = set()
        for spec in p.plan.figurations:
            texture = spec.texture
            assert texture is not None, where
            if not texture.tacet_voices:
                continue
            roles = span_roles(spec=spec, layout=layout)
            assert (texture.tacet_voices, texture.runner) == (frozenset({roles.walk_voice}), roles.fig_voice), (
                where, spec.start_bar, texture)
            tacet |= set(range(spec.start_bar, spec.start_bar + spec.bars))
            tacet_spans += 1
        assert tacet == solo, (where, sorted(tacet ^ solo))
    assert tacet_spans, f"seeds {_SEEDS[0]}-{_SEEDS[-1]} hold no D.solo span: the check compared nothing"


def check_a_tacet_walk_is_none_in_the_script_and_stamped_no_lane() -> None:
    tacet_bars: int = 0
    for p in _plans():
        where = (p.brief.genre, p.brief.seed)
        planned = attach_register_plan(plan=p.plan, scoring=p.scoring, brief=p.brief, tracer=NULL_TRACER,
                                       final_request=None)
        script = planned.register_script
        for spec in planned.figurations:
            texture = spec.texture
            assert texture is not None, where
            if not texture.tacet_voices:
                continue
            assert script is not None and spec.gait_variant is not None and spec.gait_variant.lanes is not None, (
                where, spec.start_bar, "a T span on a plan with no register script or no lane door")
            for voice in texture.tacet_voices:
                door = spec.gait_variant.lanes.get(voice, {})
                for bar in range(spec.start_bar, spec.start_bar + spec.bars):
                    assert script.bars[voice][bar - 1] is None, (where, voice, bar, "a T walk is scripted")
                    assert not [key for key in door if key[0] == bar], (where, voice, bar, "a T walk has a lane")
                    tacet_bars += 1
    assert tacet_bars, f"seeds {_SEEDS[0]}-{_SEEDS[-1]} hold no T bar: the check compared nothing"


def check_a_scripted_tacet_walk_is_refused_by_the_register_step(monkeypatch: pytest.MonkeyPatch) -> None:
    """Must-reject: `runner_alone` read False, the walk span builder scripts a real solo plan's T walk as a sounding
    one (HEAD before S1.4 B3), and `run_register_plan` refuses it by the presence rule, right after the solve."""
    solo = next(p for p in _plans()
                if any(f.texture is not None and f.texture.runner_alone for f in p.plan.figurations))
    monkeypatch.setattr(SpanTexture, "runner_alone", property(lambda self: False))
    with pytest.raises(AssertionError, match=r"register plan presence .*seat T is scripted -- a tacet seat is None"):
        run_register_plan(plan=solo.plan, scoring=solo.scoring, brief=solo.brief, tracer=NULL_TRACER)
