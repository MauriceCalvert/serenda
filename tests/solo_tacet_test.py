"""The solo is PLANNED TACET (prelude_voices.md S10 S1.0 C7, C21; S1.4 B1): the texture planner seats a D.solo
span's non-runner T, `(T, rest)`, off the owner schedule's `solo` turns -- the one statement of which bars are
solo -- and the render renders that span's runner alone, never the voice the plan seats T.

On REAL plans of every spun-path Form over seeds 1-24 (`common.testing.spun_plans`, chosen by `requires_texture`,
never by genre name -- M010): the bars of the spans seating a voice T are EXACTLY the bars of the schedule's `solo`
turns (so no span straddles a solo turn's edge and every solo bar rests its walk), and in each such span the T voice
is the principal, the runner the rank-role figure voice, so the figure sounds whichever register leads (#0359).
The rule is evaluated at plan time (inside the stamp chain) and here on the finished plan, so a later stage that
moved a span fails here. The seeds must hold at least one T span, so the check is not passed on nothing.

The render's half (runner alone, nothing in a T voice) is spun_runner_alone_test's and span_render_loop_test's;
the planner's START-bar key and the type's refusals are texture_plan_test's and span_texture_test's; the census
re-walks the tiling as its own independent cross-check (tools/plan_census_solo).
"""
from common import voice_layout
from common.constants_texture import OWNER_CAUSE_SOLO
from common.testing.spun_plans import spun_plans
from register.span_frame import span_roles

_SEEDS: tuple[int, ...] = tuple(range(1, 25))


def check_the_tacet_spans_are_exactly_the_solo_turns() -> None:
    tacet_spans: int = 0
    for p in spun_plans(seeds=_SEEDS):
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
