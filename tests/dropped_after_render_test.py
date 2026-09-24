"""The solo drop is PLANNED (prelude_voices.md S10 S1.0 C7, C21): the texture planner marks a D.solo span's
non-runner `dropped_after_render` off the owner schedule's `solo` turns -- the one statement of which bars are
solo -- and the span loop drops what the plan marks.

On REAL plans of every spun-path Form over seeds 1-24 (`common.testing.spun_plans`, chosen by `requires_texture`,
never by genre name -- M010): the bars of the marked spans are EXACTLY the bars of the schedule's `solo` turns (so
no span straddles a solo turn's edge and every solo bar is dropped), and in each marked span the dropped voice is
the principal, the runner the rank-role figure voice, so the figure survives whichever register leads (#0359).
The rule is evaluated at plan time (inside the stamp chain) and here on the finished plan, so a later stage that
moved a span fails here. The seeds must hold at least one marked span, so the check is not passed on nothing.

The loop's half (the notes it keeps) is span_render_loop_test's; the planner's START-bar key and the type's
refusals are texture_plan_test's and span_texture_test's; the census re-walks the tiling as its own
independent cross-check (tools/plan_census_solo).
"""
from common import voice_layout
from common.constants_texture import OWNER_CAUSE_SOLO
from common.testing.spun_plans import spun_plans
from register.span_frame import span_roles

_SEEDS: tuple[int, ...] = tuple(range(1, 25))


def check_the_marked_spans_are_exactly_the_solo_turns() -> None:
    marked_spans: int = 0
    for p in spun_plans(seeds=_SEEDS):
        where = (p.brief.genre, p.brief.seed)
        owners = p.plan.owner_schedule
        assert owners is not None, where
        solo: set[int] = {b for t in owners.turns if t.cause == OWNER_CAUSE_SOLO for b in range(t.start, t.start + t.bars)}
        layout = voice_layout.from_scoring(scoring=p.scoring)
        marked: set[int] = set()
        for spec in p.plan.figurations:
            texture = spec.texture
            assert texture is not None, where
            if not texture.dropped_voices:
                continue
            roles = span_roles(spec=spec, layout=layout)
            assert (texture.dropped_voices, texture.runner) == (frozenset({roles.walk_voice}), roles.fig_voice), (
                where, spec.start_bar, texture)
            marked |= set(range(spec.start_bar, spec.start_bar + spec.bars))
            marked_spans += 1
        assert marked == solo, (where, sorted(marked ^ solo))
    assert marked_spans, f"seeds {_SEEDS[0]}-{_SEEDS[-1]} hold no D.solo span: the check compared nothing"
