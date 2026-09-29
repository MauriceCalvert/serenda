"""plan_census_solo -- S0 N=2 census item (iii): D.solo incidence, its block bars and the re-entry reach.

Design: docs/Tier3_Design/prelude_voices.md sec 10 S0 item (iii); the S0 build plan's sec 3 (iii). It applies
to device_schedule plans that built (a refused seed is item (ii)'s row, and no other Form draws a D.solo).
Nothing is restated -- every column is a production function, the render's own rule, or (`named`) the census's
own independent re-walk of the tiling:

  named    `named_solo_bars`: the D.solo blocks of the tiling re-walked without the spine's seams, which splits
           a device's chunk and never moves its bars -- the rule the texture planner marked by from S1.0 C7 until
           C21 moved the mark onto the owner schedule's `solo` turns; kept HERE, the census's own independent
           re-walk, so `named` still cross-checks the plan against a second derivation.
  heard    the bars whose planned texture seats its principal T (`SpanTexture.runner_alone`, the texture's one
           test of a solo): the render renders the runner alone there
           (`realizer.realize_spun_delegate`, S1.4 B1; from S1.0 C7 to S1.4 it rendered the pair and dropped the
           T voice). Since C7 the plan carries the seat (off the owner schedule's `solo` turns since C21), so
           `named` against `heard` is an independent derivation against the plan. The blocks and every count
           read this set.
  device   the bars of the D.solo blocks the plan was BUILT with, re-derived and proved by
           `nvoice_plan_blocks.device_blocks`. `named` and `device` are each compared with `heard`, and a
           difference is RECORDED (`negative_results`), not asserted: it is a HEAD fact, which the census
           measures. A widened climax panel that IS a D.solo grows past the bars `named` names, and the
           render rests the walk over all of it.

`lead_role` is the piece's drawn solo carrier (`device_schedule_solo.solo_lead_part`, in the formation's word for the
part), one draw per piece
whether or not its walk reached a D.solo. A block is a contiguous run of heard bars. Its dropped voice (the
registration's R4 key: the voice the block RESTS) is the one voice its covering spans' textures seat T
(`SpanTexture.tacet_voices`, asserted one: at N=2 the solo span's walk voice). Since S1.4 B3 the register plan
scripts that voice no window there, so `attach_register_plan` stamps it no lane in the span's door, which is asserted
(the door present, the lane absent): a lane on a T bar is a register-plan defect, and a missing door is never read as
no lane. (Until B3 the walk was scripted through the solo and the block staged `seats_inside`, its DP
seats in the lane door, which nobody heard.) RE-ENTRY REACH is the one token
this module implements for the registration's `definitions.reentry_reach` (build plan R4, `walk_seat_leap`):
|walk seat at bar end+1 - walk seat at bar start-1|, taken only when both neighbours are spun bars whose walk
is the dropped voice. Otherwise it is null, and the reason names the side and the cause: outside the piece, a
cadence bar, a pedal span (device_schedule's one unspun realisation), or a spun bar walking in the other voice.
A spun neighbour bar with no walk seat stamped THROWS: the register plan stamps one on every SOUNDING spun bar,
and a sounding walk without one would be the spun seat's own refusal
(`register.support_seat.pair_seats`), never a reach of 0. The registration binds this item to `no_prior.solo`, which the CLI
quotes and never compares.

PRIVATE CROSS-MODULE READS, into src/ this S0 stage may not edit (promotion owed, with the exact site):
`composition_model.device_schedule_model._SOLO_DEVICE`, the device name the render and build_spans key on.
"""
from __future__ import annotations

from typing import AbstractSet, Iterable, Mapping, Sequence

import nvoice_preregistration as pre
from common.domain import FigurationSpec, FormalPlan, ResolvedBrief, Scoring
from common.voice_layout import VoiceLayout, from_scoring
from composition_model.device_schedule_geometry import piece_total_bars, recipes, tiled_blocks
from composition_model.device_schedule_model import _SOLO_DEVICE, DeviceScheduleModel
from composition_model.device_schedule_solo import solo_lead_part
from nvoice_plan_blocks import device_blocks, head_clock
from nvoice_plan_read import DONE, Item, PlanRead, tally
from register.span_frame import span_roles
from texture_grammar_stats import share

ARTEFACT = "solo.yaml"
REENTRY_REACH = "walk_seat_leap"   # definitions.reentry_reach: the one reach definition this module implements
OUTSIDE_PIECE, CADENCE, PEDAL, OTHER_WALK_VOICE = "outside_piece", "cadence", "pedal", "other_walk_voice"
CHECK_NAMED, CHECK_DEVICE = "solo_bars_named_vs_render", "device_blocks_vs_render"
BEFORE, AFTER = "before", "after"


def solo_blocks(bars: Iterable[int]) -> list[tuple[int, int]]:
    """The bars as contiguous `(first, last)` runs, ascending: one unaccompanied passage each."""
    ordered = sorted(set(bars))
    assert all(bar >= 1 for bar in ordered), f"plan_census_solo: bars are 1-based, got {ordered}"
    runs: list[list[int]] = []
    for bar in ordered:
        if runs and runs[-1][1] == bar - 1:
            runs[-1][1] = bar
            continue
        runs.append([bar, bar])
    return [(first, last) for first, last in runs]


def walk_seat(*, spec: FigurationSpec, bar: int, layout: VoiceLayout) -> dict[str, int]:
    """`{bar, voice, midi}`: the span's walk voice and its DP seat at `bar` (its first window's lane), as the
    spun seat reads it. Read for a block's NEIGHBOURS only: a solo bar's walk is tacet and has no seat (S1.4 B3)."""
    walk = span_roles(spec=spec, layout=layout).walk_voice
    lanes = spec.gait_variant.lanes if spec.gait_variant is not None else None
    lane = None if lanes is None else lanes.get(walk, {}).get((bar, 0))
    assert lane is not None, (
        f"plan_census_solo: bar {bar} (span at bar {spec.start_bar}) has no walk seat stamped (no lane for v{walk} "
        f"at ({bar}, 0)). Item (iii) reads the register plan's DP walk seat (S13.7), which attach_register_plan "
        f"stamps on every SOUNDING spun bar, and without which the render's spun seat refuses to render a sounding "
        f"walk -- fix the register plan, never read a missing seat as a reach")
    return {"bar": bar, "voice": walk, "midi": lane.target}


def neighbour(*, bar: int, plan: FormalPlan, covering: Mapping[int, FigurationSpec], layout: VoiceLayout,
              voice: int) -> tuple[dict[str, int] | None, str | None]:
    """The walk seat beside a block and why it does NOT enter the reach (None when it does)."""
    if not 1 <= bar <= plan.total_bars:
        return None, OUTSIDE_PIECE
    spec = covering.get(bar)
    if spec is None:
        assert any(c.bar - c.bars < bar <= c.bar for c in plan.cadences), (
            f"plan_census_solo: bar {bar} lies in no figuration span and no cadence -- the plan has a hole")
        return None, CADENCE
    if spec.spun_cell is None:
        return None, PEDAL
    seat = walk_seat(spec=spec, bar=bar, layout=layout)
    return seat, (None if seat["voice"] == voice else OTHER_WALK_VOICE)


def block_row(*, first: int, last: int, plan: FormalPlan, covering: Mapping[int, FigurationSpec],
              layout: VoiceLayout) -> dict[str, object]:
    """One unaccompanied passage: its bars, the voice it rests, both neighbours and the reach."""
    assert all(f.texture is not None and f.gait_variant is not None and f.gait_variant.lanes is not None
               for f in (covering[bar] for bar in range(first, last + 1))), (
        f"plan_census_solo: a span covering the solo block at bars {first}-{last} carries no planned texture or no "
        f"lane door -- planner.texture_plan stamps every span's texture and attach_register_plan every span's door "
        f"(an empty one where the walk is tacet) before the census reads the plan: fix the plan's build, never read "
        f"a missing door as no lane")
    # The two `is not None` filters below only narrow the types: both are asserted above.
    voices = sorted({voice for bar in range(first, last + 1) for texture in (covering[bar].texture,)
                     if texture is not None for voice in texture.tacet_voices})
    assert len(voices) == 1, (
        f"plan_census_solo: the solo block at bars {first}-{last} rests voices {voices}; one passage rests one "
        f"voice (#0359: every solo block commits to the piece's one drawn carrier)")
    laned = [bar for bar in range(first, last + 1) for gv in (covering[bar].gait_variant,)
             if gv is not None and gv.lanes is not None and any(b == bar for b, _w in gv.lanes.get(voices[0], {}))]
    assert not laned, (
        f"plan_census_solo: the solo block at bars {first}-{last} rests v{voices[0]}, yet bars {laned} carry a walk "
        f"lane for it -- since S1.4 B3 the register plan leaves a tacet walk None in the script and "
        f"attach_register_plan stamps a TACET bar no lane; fix the register plan (planner.register_script_costs), "
        f"never read a lane on a T bar")
    before, before_why = neighbour(bar=first - 1, plan=plan, covering=covering, layout=layout, voice=voices[0])
    after, after_why = neighbour(bar=last + 1, plan=plan, covering=covering, layout=layout, voice=voices[0])
    why = next((f"{side}_{cause}" for side, cause in ((BEFORE, before_why), (AFTER, after_why)) if cause), None)
    reach = None if why or before is None or after is None else abs(after["midi"] - before["midi"])
    return {"start": first, "end": last, "bars": last - first + 1, "dropped_voice": voices[0],
            "seat_before": before, "before_reason": before_why,
            "seat_after": after, "after_reason": after_why, "reentry_reach": reach, "reentry_null": why}


def solo_row(*, plan: FormalPlan, scoring: Scoring, named: AbstractSet[int],
             device: AbstractSet[int]) -> dict[str, object]:
    """The plan's solo columns: what the render hears alone, set beside what HEAD names and built."""
    covering = {bar: f for f in plan.figurations for bar in range(f.start_bar, f.start_bar + f.bars)}
    assert len(covering) == sum(f.bars for f in plan.figurations), "plan_census_solo: figuration spans overlap"
    assert all(f.texture is not None for f in plan.figurations), (
        "plan_census_solo: a span carries no planned texture -- every span of a spun-path Form is stamped by "
        "planner.texture_plan, and the render reads its tacet seats")
    heard = {bar for f in plan.figurations if f.texture is not None and f.texture.runner_alone
             for bar in range(f.start_bar, f.start_bar + f.bars)}
    layout = from_scoring(scoring=scoring)
    return {"total_bars": plan.total_bars, "solo_drawn": bool(device), "solo_bars": len(heard),
            "named_off_render": sorted(set(named) ^ heard), "device_off_render": sorted(set(device) ^ heard),
            "blocks": [block_row(first=first, last=last, plan=plan, covering=covering, layout=layout)
                       for first, last in solo_blocks(heard)]}


def named_solo_bars(*, brief: ResolvedBrief, plan: FormalPlan) -> set[int]:
    """The `named` column: the D.solo blocks of the tiling re-walked WITHOUT the spine's seams (module docstring)."""
    cadence_bars = {b for c in plan.cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
    blocks = tiled_blocks(brief=brief, total_bars=piece_total_bars(plan=plan), cadence_bars=cadence_bars)
    return {b for start, bars, dev in blocks if dev == _SOLO_DEVICE for b in range(start, start + bars)}


def measure(read: PlanRead) -> list[dict[str, object]]:
    """One row per device_schedule plan that built; [] for any other plan."""
    if read.stage_reached != DONE or not isinstance(read.model, DeviceScheduleModel):
        return []
    assert read.brief is not None and read.plan is not None and read.scoring is not None and (
        read.scoring.formation is not None), (
        f"plan_census_solo: {read.genre}/{read.seed} reached {DONE} without a brief, plan and scoring (from its "
        f"formation)")
    device = {bar for start, bars, dev in device_blocks(read, clock=head_clock(devices=recipes().devices)).blocks
              if dev == _SOLO_DEVICE for bar in range(start, start + bars)}
    row = solo_row(plan=read.plan, scoring=read.scoring, named=named_solo_bars(brief=read.brief, plan=read.plan),
                   device=device)
    return [{"genre": read.genre, "seed": read.seed, "key": read.brief.home_key,
             "lead_role": read.scoring.formation.label_of(
                 solo_lead_part(brief=read.brief, formation=read.scoring.formation)), **row}]


def _blocks(row: Mapping[str, object]) -> list[Mapping[str, object]]:
    blocks = row["blocks"]
    assert isinstance(blocks, list), f"plan_census_solo: a row's blocks must be a list, got {blocks!r}"
    return blocks


def _genre_summary(rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    solo = [row for row in rows if row["solo_drawn"]]
    blocks = [block for row in rows for block in _blocks(row)]
    return {"plans": len(rows), "solo_plans": len(solo), "incidence": share(len(solo), len(rows)),
            "solo_seeds": [row["seed"] for row in solo],
            "lead_role": tally(row["lead_role"] for row in solo),
            "blocks": len(blocks), "block_bars": sorted(pre.integer(b, "bars", where=ARTEFACT) for b in blocks),
            "reentry_reach": sorted(pre.integer(b, "reentry_reach", where=ARTEFACT) for b in blocks
                                    if b["reentry_reach"] is not None),
            "reentry_null": tally(b["reentry_null"] for b in blocks if b["reentry_reach"] is None)}


def summarise(rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """Per genre (in population order), `by_genre_seed` for item (viii), and the recorded disagreements."""
    by_genre_seed: dict[str, dict[int, dict[str, object]]] = {}
    for row in rows:
        seeds = by_genre_seed.setdefault(pre.text(row, "genre", where=ARTEFACT), {})
        seed = pre.integer(row, "seed", where=ARTEFACT)
        assert seed not in seeds, f"plan_census_solo: {row['genre']} seed {seed} has two rows"
        seeds[seed] = {"solo_drawn": bool(row["solo_drawn"]),
                       "solo_bars": pre.integer(row, "solo_bars", where=ARTEFACT)}
    negative = [{"genre": row["genre"], "seed": row["seed"], "check": check, "detail": f"bars {row[key]}"}
                for row in rows for check, key in ((CHECK_NAMED, "named_off_render"),
                                                   (CHECK_DEVICE, "device_off_render")) if row[key]]
    return {"definitions": {"reentry_reach": REENTRY_REACH},
            "per_genre": {genre: _genre_summary([row for row in rows if row["genre"] == genre])
                          for genre in by_genre_seed},
            "by_genre_seed": by_genre_seed, "negative_results": negative}


ITEMS: tuple[Item, ...] = (Item(artefact=ARTEFACT, measure=measure, summarise=summarise),)
