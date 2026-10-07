"""The STRUCK-SUPPORT span realizer (docs/Tier3_Design/toccata.md S6d.3): a running upper line over a lower part that
strikes once per harmony slot -- a single note or a chord -- and holds to the next strike. The chord technique's
certification (S4, S6c.3) lives here, because only here do both lines exist.

Every decision is the plan's (`FigurationSpec.support`, built at plan time by `planner.support_plan`); this module is
a pure function of it and the grid (A005).

- **The runner** (the span's `lead_part`) is planned slot by slot by `realizer.support_runner`.
- **The certification.** A candidate member survives only (a) a whole tone or more below every runner note sounding
  with it, (b) inside the support part's compass, and (c) with no parallel perfect into it from the previous strike's
  member at the same place, against the bass, the runner or another member. A member that fails is dropped, and every
  drop is traced (D003). The struck members share the bass's onset and length, in the bass's voice: a chord, which
  the checker reads by its head (S4) and the engraver groups (`output.chord_group`).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_support import Strike, SupportPlan
from emission.emit import RawVoices
from common.section_parts import section_parts
from realizer.line_steps import hand_range
from realizer.realize_support_inner import realize_inner_support
from realizer.realize_degree import degree_in_key
from realizer.realize_ladder import degree_of_pos
from realizer.support_runner import parallel_perfect, plan_runner
from theory.grid_harmony import slot_at
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

_MEMBER_GAP: int = 2                              # a member sits at least a whole tone below the runner (S6c.3)


def _sounding_at(runner: list[tuple[Fraction, Fraction, int, int]], onset: Fraction) -> int:
    """The runner pitch sounding at *onset* (the last note starting at or before it)."""
    return max((n for n in runner if n[0] <= onset), key=lambda n: n[0])[2]


def _before(runner: list[tuple[Fraction, Fraction, int, int]], onset: Fraction) -> int:
    """The runner pitch sounding just before *onset* (the last note starting before it)."""
    return max((n for n in runner if n[0] < onset), key=lambda n: n[0])[2]


def certify(*, plan: SupportPlan, runner: list[tuple[Fraction, Fraction, int, int]], compass: tuple[int, int],
            tracer: Tracer = NULL_TRACER) -> tuple[Strike, ...]:
    """The strikes with every member that fails the certification dropped and traced (module docstring)."""
    out: list[Strike] = []
    for k, strike in enumerate(plan.strikes):
        end: Fraction = strike.onset + strike.duration
        over: list[int] = [n[2] for n in runner if n[0] < end and n[0] + n[1] > strike.onset]
        kept: list[int] = []
        for j, member in enumerate(strike.members):
            why: str = ""
            if over and member > min(over) - _MEMBER_GAP:
                why = f"within a whole tone of the runner ({min(over)})"
            elif not compass[0] <= member <= compass[1]:
                why = f"outside the support's compass {compass}"
            elif out and k > 0:
                prev: Strike = out[-1]
                if j < len(prev.members):
                    m0: int = prev.members[j]
                    others = [(prev.bass, strike.bass), (_before(runner, strike.onset), _sounding_at(runner, strike.onset))]
                    others += [(prev.members[i], strike.members[i]) for i in range(min(len(prev.members),
                                                                                       len(strike.members))) if i != j]
                    if any(parallel_perfect(m0, member, a, b) for a, b in others):
                        why = "a parallel perfect from the previous strike"
            if why:
                tracer.trace_decision(f"L2v support member {member} at {strike.onset} dropped: {why}")
                continue
            kept.append(member)
        out.append(Strike(onset=strike.onset, duration=strike.duration, bass=strike.bass, members=tuple(kept)))
    return tuple(out)


def realize_support(*, spec: FigurationSpec, grid: HarmonicGrid, scoring: Scoring, metre: tuple[int, int],
                    tracer: Tracer = NULL_TRACER) -> RawVoices:
    """Realize one struck-support span: the runner in its part, the certified strikes in the other."""
    plan: SupportPlan | None = spec.support
    assert plan is not None and spec.lead_part is not None, (
        f"the struck-support span at bar {spec.start_bar} carries no SupportPlan or runner part: the sectional plan "
        f"stamps both")
    if plan.inner:
        return realize_inner_support(spec=spec, grid=grid, scoring=scoring, metre=metre, tracer=tracer)
    runner_part: int = spec.lead_part
    support_part: int = section_parts(scoring=scoring).foundation
    bar: Fraction = bar_length(metre=metre)
    start: Fraction = (spec.start_bar - 1) * bar
    hand: tuple[int, int] = hand_range(scoring=scoring, voice=runner_part)
    ceiling: int = scoring.assignments[runner_part].tessitura_high or hand[1]
    runner = plan_runner(plan=plan, grid=grid, key=spec.from_key, start=start, metre=metre, hand=hand, ceiling=ceiling)
    strikes = certify(plan=plan, runner=runner, compass=hand_range(scoring=scoring, voice=support_part), tracer=tracer)
    raw: RawVoices = {runner_part: [(o, v, m, degree_of_pos(pos=q)) for o, v, m, q in runner], support_part: []}
    for strike in strikes:
        key: str = slot_at(grid=grid, onset=strike.onset).local_key
        for pitch in (strike.bass,) + strike.members:
            raw[support_part].append((strike.onset, strike.duration, pitch, degree_in_key(pitch=pitch, local_key=key)))
    chords: int = sum(1 for s in strikes if s.members)
    tracer.trace_decision(
        f"L2v support bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} ({plan.draw.witness}): runner v{runner_part} "
        f"in {', '.join(str(v) for v in plan.values)}; v{support_part} strikes {len(strikes)}, {chords} chords")
    return raw
