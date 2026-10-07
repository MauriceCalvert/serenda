"""The SECTIONAL Form's plan (docs/Tier3_Design/toccata.md S6d.2): the free opening's two sections -- the sweep and
the running line over a struck support -- their harmony, and the plans their realizers read.

1. **Draws** (`planner.opening_draw`): one opening witness (a work's landing and its Adagio opening together) and one
   free line, each a seeded draw of whole mined rows in the piece's metre.
2. **Sections:** the sweep over the free line's own bars, then the support over the Adagio row's own bars. The body is
   their sum (`body_bars`), so the base spine appends the engine's close right after them.
3. **Roots:** the existing phrased walk (`planner.phrase_plan.plan_phrased_body`) over one VIRTUAL bar per held sweep
   harmony and one per support bar. Fixed: the line opens on the tonic and its last held harmony is V (the landing
   note -- the leading tone, or V's root -- is its member); the support's first bar is the hand-over row's root; the
   body's tail is the final prep's, as the device schedule states it (`tail_roots`). Everything else is walked under
   the genre's `body_max_root_run`, so adjacent held harmonies differ.
4. **Grid:** `plan_harmonic_grid` with the sweep bars `walked` (the half-bar clock holds them), the support's first
   bar an applied dominant where the hand-over row says so (`secondaries`: 910's V/V), and each held group's later
   bars re-stated as its first bar's chord (the critique's M4: the quality draw refuses a repeated quality, so a
   held tonic would otherwise sound i then i7).
5. **Support plan** (`planner.support_plan`) over the grid, and the LANDING TARGET from its first strike: its bass
   after a landing into the bass, its top (the bass's third) after a landing into a chord's top.
6. **The close's seat** (`composition_model.sectional_close.seat_close`): the final retrieved gesture is seated toward the register the plan leaves
   it in -- the runner's last window's middle above, the support's bass below -- and inside the support's floor,
   as a `register_slice` genre's frame seats it (`register_driver_step._stamp_close_handover`). Without it the
   gesture took the compass-floor seat and its hands collided in the tenor (Bob, toccata Cm/1000 and Gm/1005).

Nothing here renders; `composition_model.sectional` hands each span to its realizer.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.constants import FIGURE_FAMILY_STRUCK_SUPPORT, FIGURE_FAMILY_SWEEP, INSTRUMENTS_DIR
from common.domain import CadenceSpec, FigurationSpec, HarmonicGrid, HarmonicSlot, ResolvedBrief, Scoring
from common.domain_support import SupportDraw, SupportPlan
from common.domain_sweep import LANDING_BASS, SweepDraw, SweepPlan
from composition_model.device_schedule_sounding_roots import tail_roots
from composition_model.sectional_inner import with_inner
from planner.fixed_roots import FixedRoot
from planner.half_bar_clock import half_bar_clock
from planner.harmonic_grammar import OPEN_CLOSE
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import dominant
from planner.opening_draw import draw_opening
from planner.phrase_plan import plan_phrased_body
from common.section_parts import section_parts
from planner.plan_invariants import validate_figuration_invariants
from planner.quality_source import quality_context
from planner.support_plan import plan_support
from playability.playability_schema_loader import load_instrument_reach
from realizer.line_steps import hand_range
from rng import RngSource
from theory.harmony import parse_key
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

_TONIC, _DOMINANT = 1, 5
_V_OF_V: str = "V/V"
# The free opening's witness rows inside the genre's `plan_models:` slice under data/mined/ (mined at T1b by
# tools/mine_toccata_openings.py).
_WITNESS_FILE: str = "t1.yaml"


def opening_draws(*, brief: ResolvedBrief) -> tuple[SweepDraw, SupportDraw]:
    """The piece's two draws -- one function of the brief, so `body_bars` and `build_spans` read the same."""
    assert brief.plan_models, (
        f"genre {brief.genre!r} names no `plan_models:`; the sectional Form draws its free opening from a mined "
        f"witness slice (e.g. toccata, data/mined/toccata/t1.yaml)")
    return draw_opening(named=f"{brief.plan_models}/{_WITNESS_FILE}", genre=brief.genre, metre=tuple(brief.metre),
                        seed=brief.seed)


def held_groups(*, bars: int, spans: int) -> tuple[int, ...]:
    """The sweep's bars split into its held harmonies: `spans` clamped to [2, bars] near-equal groups, the longer
    first."""
    h: int = min(max(spans, 2), bars)
    base, extra = divmod(bars, h)
    return tuple(base + (1 if i < extra else 0) for i in range(h))


def _roots(*, brief: ResolvedBrief, sweep: SweepDraw, support: SupportDraw, groups: tuple[int, ...],
           key_journey: list[tuple[int, str]], cadences: list[CadenceSpec], content_rng: RngSource,
           tracer: Tracer) -> tuple[int, ...]:
    """One root degree per REAL body bar, walked over the virtual bars (module docstring item 3)."""
    home: str = brief.home_key
    h: int = len(groups)
    virtual: int = h + support.bars
    final: CadenceSpec = max(cadences, key=lambda c: c.bar)
    fixed: dict[int, FixedRoot] = tail_roots(last=virtual, final=final, home=home, key_journey=key_journey, gather=None)
    opening: dict[int, FixedRoot] = {1: FixedRoot(key=home, degree=_TONIC), h: FixedRoot(key=home, degree=_DOMINANT),
                                     h + 1: FixedRoot(key=home, degree=sweep.next_root_degree)}
    assert not set(opening) & set(fixed), (
        f"the support's {support.bars} bars leave no room between its first bar and the final prep: virtual bars "
        f"{sorted(opening)} and {sorted(fixed)} collide")
    fixed.update(opening)
    roots, phrases = plan_phrased_body(
        start_bar=1, bars=virtual, key_journey=key_journey, rng=content_rng, terminal_close=OPEN_CLOSE,
        max_root_run=brief.body_max_root_run, fixed=fixed)
    for p in phrases:
        tracer.trace_decision(f"L2h Phrase (virtual bars {p.start_bar}-{p.start_bar + p.bars - 1}): {p.key} "
                              f"close {p.close_name} {p.close}")
    held: list[int] = [roots[g] for g, n in enumerate(groups) for _ in range(n)]
    return tuple(held) + tuple(roots[h:])


def _hold_groups(*, grid: HarmonicGrid, groups: tuple[int, ...], bar: Fraction) -> HarmonicGrid:
    """Each held group's later bars re-stated as its first bar's chord (one harmony held, not re-drawn)."""
    out: list[HarmonicSlot] = list(grid.slots)
    first_bar: int = 1
    for n in groups:
        head: HarmonicSlot = next(s for s in out if s.start == (first_bar - 1) * bar)
        for i, s in enumerate(out):
            if (first_bar - 1) * bar < s.start < (first_bar - 1 + n) * bar:
                out[i] = replace(s, local_key=head.local_key, function=head.function, numeral=head.numeral,
                                 root_pc=head.root_pc, chord_pcs=head.chord_pcs,
                                 raised_natural_pcs=head.raised_natural_pcs)
        first_bar += n
    return HarmonicGrid(slots=tuple(out))


def _hand_reach(*, scoring: Scoring, voice: int) -> int:
    """The span the part's hand reaches (its instrument's actuator whose compass is the part's)."""
    inst = scoring.assignments[voice]
    compass: tuple[int, int] = hand_range(scoring=scoring, voice=voice)
    reach = load_instrument_reach(INSTRUMENTS_DIR / f"{inst.stem}.yaml")
    hand = next((a for a in reach.actuators if (a.lo, a.hi) == compass), None)
    assert hand is not None and hand.span is not None, (
        f"{inst.stem}: no hand actuator has the part's range {compass}; a struck support needs its hand's reach")
    return hand.span


def build_sections(
    *, brief: ResolvedBrief, scoring: Scoring, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
    total_bars: int, content_rng: RngSource, tracer: Tracer = NULL_TRACER,
) -> tuple[list[FigurationSpec], HarmonicGrid]:
    """The two section spans, stamped with their plans, and the grid over the whole piece."""
    roles = section_parts(scoring=scoring)
    sweep, support = opening_draws(brief=brief)
    body: int = min(c.bar - c.bars for c in cadences)
    assert body == sweep.bars + support.bars, (
        f"the body ends at bar {body} but the sections take {sweep.bars} + {support.bars} bars: the spine was "
        f"planned over another length")
    home: str = brief.home_key
    bar: Fraction = bar_length(metre=brief.metre)
    groups: tuple[int, ...] = held_groups(bars=sweep.bars, spans=sweep.harmony_spans)
    roots = _roots(brief=brief, sweep=sweep, support=support, groups=groups, key_journey=key_journey,
                   cadences=cadences, content_rng=content_rng, tracer=tracer)
    upper, lower = roles.lead, roles.foundation
    first = FigurationSpec(start_bar=1, bars=sweep.bars, from_key=home, progression=roots[:sweep.bars],
                           figure_family=FIGURE_FAMILY_SWEEP)
    second = FigurationSpec(start_bar=sweep.bars + 1, bars=support.bars, from_key=home,
                            progression=roots[sweep.bars:], figure_family=FIGURE_FAMILY_STRUCK_SUPPORT,
                            lead_part=upper)
    validate_figuration_invariants(figurations=[first, second], cadences=cadences, total_bars=total_bars)
    grid: HarmonicGrid = plan_harmonic_grid(
        key_journey=key_journey, cadences=cadences, entries=[], episodes=[], total_bars=total_bars,
        metre=brief.metre, figurations=[first, second], tracer=tracer, applied_dominants=False, pivot_seams=False,
        quality=quality_context(seed=brief.seed),
        clock=half_bar_clock(harmonic_rhythm=brief.harmonic_rhythm, seed=brief.seed),
        secondaries={sweep.bars + 1: (dominant(home), _V_OF_V)} if sweep.next_applied else None,
        walked=frozenset(range(1, sweep.bars + 1)))
    grid = _hold_groups(grid=grid, groups=groups, bar=bar)
    hand: tuple[int, int] = hand_range(scoring=scoring, voice=lower)
    floor: int = scoring.assignments[lower].tessitura_low or hand[0]
    reach: int = _hand_reach(scoring=scoring, voice=lower)
    assert sweep.landing == LANDING_BASS, (
        f"sweep {sweep.witness}: T1 lands in the bass only (planner.opening_draw); a {sweep.landing} landing needs a "
        f"two-hand chord")
    plan: SupportPlan = plan_support(
        draw=support, grid=grid, start_bar=sweep.bars + 1, bar=bar, bass_floor=floor, bass_ceiling=hand[1] - reach,
        reach=reach, max_simultaneous=scoring.voice_capability(lower).max_simultaneous, tonic_pc=parse_key(home)[0],
        with_members=not roles.inner)
    plan = with_inner(plan=plan, roles=roles, grid=grid, brief=brief, scoring=scoring, end=body * bar, bar=bar,
                      tracer=tracer)
    target: int = plan.strikes[0].bass
    tracer.trace_decision(
        f"L2s sections: sweep bars 1-{sweep.bars} ({sweep.witness}, {sweep.family}, held {groups}) -> support bars "
        f"{sweep.bars + 1}-{body} ({support.witness}); lands {sweep.landing} on {target} ({sweep.landing_witness})")
    return [replace(first, sweep=SweepPlan(draw=sweep, groups=groups, target=target)),
            replace(second, support=plan)], grid
