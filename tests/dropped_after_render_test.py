"""The solo drop is PLANNED (prelude_voices.md S10 S1.0 C7): the texture planner marks a D.solo span's non-runner
`dropped_after_render`, by the render's own rule, and the span loop drops what the plan marks.

On REAL plans of every spun-path Form over seeds 1-24 (`common.testing.spun_plans`, chosen by `requires_texture`,
never by genre name -- M010), the spans the plan marks are exactly the spans whose START bar lies in the bars the
render's rule names on the FINISHED plan (`device_schedule_geometry.solo_bars`) -- a Form with no solo device
marks none -- and in each marked span the dropped voice is the principal, the runner the rank-role figure voice,
so the figure survives whichever register leads (#0359). The rule is evaluated at plan time (inside the stamp
chain) and here on the finished plan, so a later stage that moved a span, or a total that drifted, fails here.
The seeds must hold at least one marked span, so the check is not passed on nothing.

The loop's half (the notes it keeps) is span_render_loop_test's; the planner's START-bar key and the type's
refusals are texture_plan_test's and span_texture_test's.
"""
from common import voice_layout
from common.testing.spun_plans import spun_plans
from composition_model import MODELS
from composition_model.device_schedule_geometry import solo_bars
from composition_model.device_schedule_model import DeviceScheduleModel
from register.span_frame import span_roles

_SEEDS: tuple[int, ...] = tuple(range(1, 25))


def check_the_plan_marks_exactly_the_spans_the_render_rule_names() -> None:
    marked_spans: int = 0
    for p in spun_plans(seeds=_SEEDS):
        where = (p.brief.genre, p.brief.seed)
        rule: set[int] = (solo_bars(brief=p.brief, plan=p.plan)
                          if isinstance(MODELS[p.brief.composition_model], DeviceScheduleModel) else set())
        layout = voice_layout.from_scoring(scoring=p.scoring)
        for spec in p.plan.figurations:
            texture = spec.texture
            assert texture is not None, where
            expected = spec.start_bar in rule
            assert bool(texture.dropped_voices) == expected, (where, spec.start_bar, texture.dropped_voices)
            if not expected:
                continue
            roles = span_roles(spec=spec, layout=layout)
            assert (texture.dropped_voices, texture.runner) == (frozenset({roles.walk_voice}), roles.fig_voice), (
                where, spec.start_bar, texture)
            marked_spans += 1
    assert marked_spans, f"seeds {_SEEDS[0]}-{_SEEDS[-1]} hold no D.solo span: the check compared nothing"
