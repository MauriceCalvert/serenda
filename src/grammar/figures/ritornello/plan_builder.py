"""RitornelloPlan assembly: one deterministic function of (seed, home_key,
requested_total), callable from every model seam (the strategy is stateless;
plan_spine, build_spans and render_body all reproduce the identical plan --
A005: the only RNG is the two salted planner streams inside).
"""

import random
from fractions import Fraction

from grammar.plan_types import Segment
from grammar.figures.ritornello.ritornello_plan import RitornelloPlan
from grammar.program_fit import fit_program
from grammar.segments import build_segments

_SEED_SEGMENTS_SALT: int = 10541


def plan_movement(*, seed: int, home_key: str, requested: int | None,
                  idiom: str | None = None) -> RitornelloPlan:
    fit = fit_program(seed=seed, requested=requested)
    content_rng = random.Random(seed + _SEED_SEGMENTS_SALT)
    a_segments, b_segments = build_segments(
        fit=fit, home_key=home_key, content_rng=content_rng, idiom=idiom,
    )
    a_len: int = sum(s.bars for s in a_segments)
    b_len: int = sum(s.bars for s in b_segments)
    return RitornelloPlan(
        home_key=home_key, a_segments=a_segments, b_segments=b_segments,
        dacapo_start_bar=a_len + b_len + 1, total_bars=2 * a_len + b_len,
    )


def bar_degree_progression(seg: Segment) -> tuple[int, ...]:
    """One root degree per bar (the FigurationSpec mirror's coarse summary --
    the real harmony lives in the grid): the degree sounding at each barline."""
    starts: list[tuple[Fraction, int]] = []
    at: Fraction = Fraction(0)
    for chord in seg.harmony:
        starts.append((at, chord.degree))
        at += chord.span
    out: list[int] = []
    for bar in range(seg.bars):
        barline: Fraction = Fraction(bar)
        sounding: tuple[Fraction, int] = max(
            (s for s in starts if s[0] <= barline), key=lambda s: s[0],
        )
        out.append(sounding[1])
    return tuple(out)
