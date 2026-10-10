"""The Adagio BODY's plans (docs/Tier3_Design/toccata.md S6h.3, S6i.3): its chordal plan, and the approach after it.

- **The body** (`plan_body`): a CHAIN OF IDEAS (`planner.idea_plan`, the operator's rulings of 2026-10-07, S6k.5), each
  1-3 bars of one KIND at its own speed (slow, figure, run, race, heavy) under a rhythmic DEVICE, over strikes one a
  half bar (`planner.chordal_strikes`) -- or the ARIOSO's one sigh, or (`fast_arioso`, toccata.md S6s) ONE COUNTER idea
  over a fast section and then the arioso (`composition_model.sectional_fast`); the bass
  line planned first, from the strikes and the cells (`planner.chordal_bass`), starting nearest the opening's last;
  then the parts' heads, planned in one search across every key area (`planner.chordal_search`), each half bar moving
  as its cell says. The top's home is a BODY-WIDE ARCH: its home
  -/+ `_BAND`, starting at the row's `runner_start_height`, its apex at `runner_apex_at`, ending home. The seam with the
  opening: each part starts against what it sounded last (the top against the opening runner's planned last window's
  middle, where the runner ends), and the opening's last strike is priced with the body's lines. Each part suspends at
  its place's rate: the top at the row's top rate, the inner parts sharing its inner rate.
- **The approach** (`plan_approach`): T1's struck support over the last two bars, its runner at the approach's value
  (the row's `approach_onsets`), its arch starting at the body top's last pitch (`SupportPlan.lead_from`); its bass
  starts nearest the body's last, its inner parts HOLD (Bach's run bars: the support stands while the top runs), from
  their last pitches in the body, the body's last strike priced with them.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction

from common.constants import INSTRUMENTS_DIR, SECTIONAL_IDIOM_ARIOSO, SECTIONAL_IDIOM_FAST_ARIOSO
from common.constants_sweep import APPROACH_BARS
from common.domain import HarmonicGrid, HarmonicSlot, ResolvedBrief, Scoring
from common.domain_chordal import ChordalPlan, ChordalStrike
from common.domain_support import SupportDraw, SupportPlan
from common.section_parts import SectionParts, support_body
from composition_model.sectional_inner import with_inner
from composition_model.sectional_layout import Layout
from planner.cell_rows import HALF
from planner.chordal_bass import plan_bass
from planner.chordal_figure import Notes, playable_top
from planner.chordal_heads import ChordalRequest
from planner.chordal_search import plan_chordal
from planner.chordal_why import why_held
from planner.chordal_strikes import plan_strikes
from composition_model.sectional_arioso import BassRoom, arioso_entry, arioso_ideas
from composition_model.sectional_fast import fast_ideas
from planner.idea_plan import Idea, Role, plan_ideas
from planner.idea_plan import roles as idea_roles
from planner.part_home_draw import draw_part_homes
from planner.support_plan import plan_support
from playability.playability_schema_loader import load_instrument_reach
from realizer.line_steps import hand_range
from theory.grid_harmony import slot_at
from theory.harmony import parse_key
from theory.metre import bar_length, beat_length
from tracer import NULL_TRACER, Tracer

_BAND: int = 7                  # the top's arch spans its home -/+ this (S6e's arch, over the whole body)
_WHOLE_TONE: int = 2            # the runner sounds a whole tone or more above the support (S6d.5's must-not)
_HOLD: Fraction = Fraction(1)   # an inner value no strike fills twice: the approach's inner parts hold
_CELL_METRE: tuple[int, int] = (4, 4)   # the cells were read in 4/4 half bars


@dataclass(frozen=True)
class BassWindow:
    floor: int                  # the bass part's planning floor (its tessitura_low)
    ceiling: int                # its hand's top less the hand's span: the parts above it still fit


def bass_window(*, scoring: Scoring, roles: SectionParts) -> BassWindow:
    """The bass's window, from the hand it rides (its instrument's actuator whose compass is the part's)."""
    inst = scoring.assignments[roles.foundation]
    compass: tuple[int, int] = hand_range(scoring=scoring, voice=roles.foundation)
    reach = load_instrument_reach(INSTRUMENTS_DIR / f"{inst.stem}.yaml")
    hand = next((a for a in reach.actuators if (a.lo, a.hi) == compass), None)
    assert hand is not None and hand.span is not None, (
        f"{inst.stem}: no hand actuator has the bass's range {compass}; a struck support needs its hand's reach")
    return BassWindow(floor=inst.tessitura_low or compass[0], ceiling=compass[1] - hand.span)


def _homes(*, scoring: Scoring, brief: ResolvedBrief, roles: SectionParts) -> dict[int, int]:
    homes: dict[int, int] = {h.part: h.centre for h in draw_part_homes(scoring=scoring, seed=brief.seed).homes}
    assert roles.inner and all(p in homes for p in (roles.lead,) + roles.inner), (
        f"the chordal body needs inner parts and a drawn home for the top and each inner part, got inner "
        f"{roles.inner} and homes {sorted(homes)}: bind a four-part keyboard formation (keyboard_4_hands)")
    return homes


def _playable(plan_roles: tuple[Role, ...], *, strikes: tuple[ChordalStrike, ...],
              slots: tuple[HarmonicSlot, ...]) -> tuple[Role, ...]:
    """Each half bar's role; where its cell's top cannot be played over its slot from any chord tone
    (`planner.chordal_figure.playable_top`), the first of its kind's cells that can, YIELDED: a cell is a preference and
    the held chord the last resort (S6i.4), so the kind's next cell comes before it (S6n.5: Bach's fugal half bars,
    moulded onto one chord a half bar, often have a wrong note there)."""
    out: list[Role] = []
    for k, (role, s) in enumerate(zip(plan_roles, strikes)):
        after = slots[k + 1] if k + 1 < len(slots) else None
        fits = [c for c in (role.cell,) + role.alternates
                if playable_top(line=c.top, onset=s.onset, slot=slots[k], after=after)][:1]
        out.append(role if not fits or fits[0] == role.cell else Role(fits[0], "yielded"))
    return tuple(out)


def _planned_ideas(*, layout: Layout, brief: ResolvedBrief, strikes: tuple[ChordalStrike, ...],
                   slots: tuple[HarmonicSlot, ...], bass: BassRoom,
                   tracer: Tracer) -> tuple[tuple[Idea, ...], tuple[Role, ...]]:
    """The body's ideas and their half bars' playable roles: the ARIOSO's stretches of one sigh
    (`composition_model.sectional_arioso`, toccata_implement.md S4f), or the chain of ideas (S6k.5)."""
    if brief.idiom == SECTIONAL_IDIOM_ARIOSO:
        return arioso_ideas(layout=layout, brief=brief, strikes=strikes, slots=slots, bass=bass, tracer=tracer)
    if brief.idiom == SECTIONAL_IDIOM_FAST_ARIOSO:     # the fast section, then the arioso (toccata.md S6s.2)
        n: int = 2 * (layout.arioso_start - layout.body_start)
        fast, fast_roles = fast_ideas(layout=layout, brief=brief, strikes=strikes, slots=slots, bass=bass,
                                      tracer=tracer)
        slow, slow_roles = arioso_ideas(layout=layout, brief=brief, strikes=strikes[n:], slots=slots[n:], bass=bass,
                                        tracer=tracer)
        return fast + slow, fast_roles + slow_roles
    ideas = plan_ideas(cells=layout.cells, recit=layout.recit, fast=layout.fast, start=layout.body_start,
                       bars=layout.chordal_end - layout.body_start,
                       area_starts=tuple(a.start_bar for a in layout.areas), seed=brief.seed)
    assert sum(2 * i.bars for i in ideas) == len(strikes), f"{len(ideas)} ideas for {len(strikes)} half-bar strikes"
    return ideas, _playable(idea_roles(ideas), strikes=strikes, slots=slots)


def _vary_from(*, layout: Layout, brief: ResolvedBrief) -> Fraction | None:
    """Where a half bar's literal return starts to cost (toccata.md S6u): the ARIOSO's first strike, after the fast
    section where one comes first; None in every other body (the approved chordal body is not this stage's)."""
    if brief.idiom not in (SECTIONAL_IDIOM_ARIOSO, SECTIONAL_IDIOM_FAST_ARIOSO):
        return None
    return (layout.arioso_start - 1) * bar_length(metre=brief.metre)


def _returns_from(*, layout: Layout, brief: ResolvedBrief) -> Fraction | None:
    """Where a half bar's LITERAL RETURN starts to cost, the bass's and the top's (toccata.md S6u, S6cc): the body's
    first strike in the arioso idioms, the fast section included -- Bob's *"bar 13 repeats its own first half note for
    note in all four parts"* on Gm/1005's fast section, twice; None in every other body."""
    if brief.idiom not in (SECTIONAL_IDIOM_ARIOSO, SECTIONAL_IDIOM_FAST_ARIOSO):
        return None
    return (layout.body_start - 1) * bar_length(metre=brief.metre)


def _ideas(*, layout: Layout, roles: SectionParts, grid: HarmonicGrid, brief: ResolvedBrief, scoring: Scoring,
           opening: SupportPlan, window: BassWindow,
           tracer: Tracer) -> tuple[tuple[ChordalStrike, ...], tuple[Role, ...], Notes]:
    """The body's strikes (one a half bar), its ideas' roles (one a strike) and its planned bass line (S6i.3)."""
    bar: Fraction = bar_length(metre=brief.metre)
    assert tuple(brief.metre) == _CELL_METRE, f"the cells are half bars of 4/4; the body is in {brief.metre}"
    start, end = (layout.body_start - 1) * bar, (layout.chordal_end - 1) * bar
    slots = [s for s in grid.slots if s.start < end and s.end > start]
    strikes = plan_strikes(slots=slots, start=start, end=end, value=HALF, floor=window.floor, ceiling=window.ceiling,
                           near=opening.strikes[-1].bass)
    ideas, plan_roles = _planned_ideas(
        layout=layout, brief=brief, strikes=strikes, tracer=tracer, slots=tuple(slot_at(grid=grid, onset=s.onset)
                                                                               for s in strikes),
        bass=BassRoom(floor=window.floor, ceiling=window.ceiling,
                      compass=hand_range(scoring=scoring, voice=roles.foundation)))
    vary = _returns_from(layout=layout, brief=brief)
    strikes, bass, held = plan_bass(
        strikes=strikes, slots=tuple(slot_at(grid=grid, onset=s.onset) for s in strikes), roles=plan_roles,
        floor=window.floor, ceiling=window.ceiling, compass=hand_range(scoring=scoring, voice=roles.foundation),
        near=opening.strikes[-1].bass, vary_from=None if vary is None else next(
            k for k, s in enumerate(strikes) if s.onset >= vary))
    for idea in ideas:
        tracer.trace_decision(
            f"L2s idea bars {idea.start_bar}-{idea.start_bar + idea.bars - 1}: {idea.kind.upper()} at "
            f"{idea.cell.speed}, {idea.device}; top {[str(o) for o in idea.cell.top.onsets]}, bass "
            f"{[str(o) for o in idea.cell.bass.onsets]}, inner {[str(o) for o in idea.cell.inner.onsets]} "
            f"({', '.join(idea.cell.works)})")
    tracer.trace_decision(f"L2s half bars: {' '.join(r.kind[0] for r in plan_roles)}; the bass held its line at {held}")
    return strikes, plan_roles, bass


def plan_body(*, layout: Layout, roles: SectionParts, grid: HarmonicGrid, brief: ResolvedBrief, scoring: Scoring,
              opening: SupportPlan, window: BassWindow, tracer: Tracer = NULL_TRACER) -> ChordalPlan:
    """The body's chordal plan (module docstring)."""
    row, bar = layout.row, bar_length(metre=brief.metre)
    end: Fraction = (layout.chordal_end - 1) * bar
    strikes, plan_roles, bass = _ideas(layout=layout, roles=roles, grid=grid, brief=brief, scoring=scoring,
                                       opening=opening, window=window, tracer=tracer)
    homes: dict[int, int] = _homes(scoring=scoring, brief=brief, roles=roles)
    top: int = homes[roles.lead]
    hand: tuple[int, int] = hand_range(scoring=scoring, voice=roles.lead)
    last = opening.window(k=len(opening.strikes) - 1, hand=hand,
                          ceiling=scoring.assignments[roles.lead].tessitura_high or hand[1])
    seam: Fraction = opening.strikes[-1].onset
    request = ChordalRequest(
        strikes=strikes, slots=tuple(slot_at(grid=grid, onset=s.onset) for s in strikes), roles=plan_roles,
        bass_notes=bass, following=next((s for s in grid.slots if s.start <= end < s.end), None),
        parts=(roles.lead,) + roles.inner, homes=tuple(homes[p] for p in roles.inner), top_range=hand,
        inner_ranges=tuple(hand_range(scoring=scoring, voice=p) for p in roles.inner),
        arch=((0.0, top - _BAND + 2 * _BAND * row.runner_start_height), (row.runner_apex_at, float(top + _BAND)),
              (1.0, float(top))),
        bass_part=roles.foundation, before=(sum(last) // 2,) + tuple(line.notes[-1][2] for line in opening.inner),
        context={roles.foundation: ((seam, opening.strikes[-1].duration, opening.strikes[-1].bass),),
                 **{line.part: tuple(n for n in line.notes if n[0] >= seam) for line in opening.inner}},
        rates=(row.rate("top"),) + (row.rate("inner") / len(roles.inner),) * len(roles.inner), bar=bar,
        beat=beat_length(metre=brief.metre), metre=tuple(brief.metre),
        body=support_body(scoring=scoring, parts=tuple(sorted(scoring.assignments))), witness=row.work,
        seams=frozenset((a.start_bar - 1) * bar for a in layout.areas[1:] if a.start_bar < layout.chordal_end),
        vary_from=_vary_from(layout=layout, brief=brief), returns_from=_returns_from(layout=layout, brief=brief))
    plan: ChordalPlan = plan_chordal(request)
    if brief.idiom in (SECTIONAL_IDIOM_ARIOSO, SECTIONAL_IDIOM_FAST_ARIOSO):
        plan = arioso_entry(plan, layout=layout, scoring=scoring, roles=roles, bar=bar, tracer=tracer)
    tracer.trace_decision("L2s held half bars, why: " + ("; ".join(why_held(request, k=k) for k in plan.fallbacks)
                                                         or "none held"))
    tracer.trace_decision(
        f"L2s chordal body bars {layout.body_start}-{layout.chordal_end - 1} ({row.work}): {len(strikes)} strikes of "
        f"{strikes[0].duration}, {len(plan.suspensions)} suspensions "
        f"({', '.join(f'v{s.part}@{s.onset}' for s in plan.suspensions) or 'none'}), cost {plan.cost}, "
        f"half bars held at strikes {[k + 1 for k in plan.fallbacks]}, yielded at {[k + 1 for k in plan.yielded]}, "
        f"{plan.tried} choices priced; the top's arch home at each strike (S6dd) "
        f"{' '.join(str(round(request.home(k=k, i=0))) for k in range(len(strikes)))}")
    return plan


def plan_approach(*, layout: Layout, roles: SectionParts, grid: HarmonicGrid, brief: ResolvedBrief, scoring: Scoring,
                  body: ChordalPlan, window: BassWindow, tracer: Tracer = NULL_TRACER) -> SupportPlan:
    """The approach's support, inner parts and runner seam (module docstring)."""
    row, bar = layout.row, bar_length(metre=brief.metre)
    draw = SupportDraw(
        witness=f"{row.work} approach", bars=APPROACH_BARS, struck_per_bar=(0,) * APPROACH_BARS, struck_sizes=(),
        runner_onsets_per_bar=row.approach_onsets, runner_gap_min=max(row.runner_gap_min, _WHOLE_TONE),
        runner_gap_max=layout.opening.runner_gap_max, runner_gap_median=row.runner_gap_median, inner_value=_HOLD,
        runner_apex_at=row.runner_apex_at,
        runner_start_height=row.runner_start_height)
    plan: SupportPlan = plan_support(
        draw=draw, grid=grid, start_bar=layout.chordal_end, bar=bar, bass_floor=window.floor,
        bass_ceiling=window.ceiling, tonic_pc=parse_key(brief.home_key)[0], landing=False,
        near=body.last(roles.foundation))
    plan = with_inner(plan=plan, roles=roles, grid=grid, brief=brief, scoring=scoring, end=layout.body_bars * bar,
                      bar=bar, key=brief.home_key, before=tuple(body.last(p) for p in roles.inner),
                      context={p: list(body.lines[p][-1:]) for p in roles.inner + (roles.foundation,)},
                      tracer=tracer)
    tracer.trace_decision(f"L2s approach bars {layout.chordal_end}-{layout.body_bars}: the runner in "
                          f"{plan.values[0]} from {body.last(roles.lead)} over held inner parts")
    return replace(plan, lead_from=body.last(roles.lead))
