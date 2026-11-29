"""plan_census_arch -- census item (vi): prelude_arch's bass-led SPIN seats, and its diminished SPIN bars.

prelude_voices.md sec 10 S0, N=2 census (vi): "prelude_arch: per bass-led SPIN bar, the legacy seat (at or below
76) vs the root seat nearest 76 (the S1.1a list); the count of vii-diminished SPIN bars (the S1.1b quality list)".
Build plan sec 3 (vi). It applies to every plan whose model IS a `PreludeArchModel` (no genre literal); every
other plan gives no row, and an arch plan the engine refused gives a row that says so and nothing else.

THE PHASES are re-derived by HEAD's own `_phase_spans`, called as `PreludeArchModel.build_spans` calls it (the
home key; the body end = the piece total less the final cadence's bars), and PROVED against the plan: the phase
layout's (start_bar, bars, lead_part) must be the plan's figuration spans one for one (`phase_segments`, an
ASSERT -- otherwise the labels would be read off spans the plan does not have). The measurements read the PLAN's
own specs for the SPIN phases (the stamped register targets, the drawn cell), never the unstamped phase specs.

PER BASS-LED SPIN BAR (the genre's bar clock: one chord window per bar, asserted; bass-led: the span's planned
texture seats its runner below its principal, `register.span_frame.texture_of`). The walk voice -- the texture's
principal -- has its home at its seat target, `register.span_frame.seat_target` over the seat targets the brief's
texture preset names on the scored formation: the Form's target lifted above the bass runner (76, the home the
register DP anchors a bass-led walk at; nvoice_parts.md S3.3, the parts core's K4):
  legacy_seat       the LEGACY render seat: the one seat arithmetic, `planned_support_seat_at`, aimed at that home --
                    the target `support_target` gave a bass-led walk where no lane was stamped, until S1.1a deleted
                    that branch. It is aimed there EXPLICITLY, so a stamped lane (S1.1a's register plan) never
                    moves this column: the item reads the same regime before and after S1.1a, and S1.1a's
                    reporter read it beside the lane;
  nearest76_dp      the seat nearest the home among `voice_candidates` at the DP's figuration reach
                    (`WALK_REACH`): the set S1.1a's DP chooses from (R8: the move flag reads this set);
  nearest76_render  the same over the render's own seat set (`octave_seats` at offset 0 in the walk's compass);
  moves             legacy_seat != nearest76_dp.
A tie goes to the LOWER seat, the rule `_find_octave` and `support_octave` break theirs by.

PER SPIN BAR (either lead): the slot's quality by `identify_quality`, counted when its template contains the
diminished triad (diminished, halfdim7, dim7 -- read off QUALITY_TEMPLATES, never typed). The degree is REPORTED,
never filtered on: degree 7 alone is wrong (a natural 7 in minor is not diminished unless the grid raises it), and
a diminished chord on another degree is listed with its degree, so S1.1b's reporter settles its own list (the
design disagrees on that list's source, :1902 vs :1408).

PRIVATE CROSS-MODULE READS, into src/ this S0 stage may not edit (promotion owed, with the exact site):
`composition_model.prelude_arch._phase_spans` (and its "SPIN" label, a literal there with no constant to import),
`planner.register_spun_support_seats.WALK_REACH` (`register.support_seat.planned_support_seat_at` and
`register.skeleton.root_degree_in_frame` were promoted at S1.0 C10). Each IS the engine's own rule; restating one would be the worse
defect.
"""
from __future__ import annotations

from collections import Counter
from typing import Mapping, Sequence

from common.domain import FigurationSpec, FormalPlan, HarmonicSlot, ResolvedBrief, Scoring
from common.domain_seat_targets import SeatTargets
from composition_model.phase_bank_journey import arch_key_journey
from composition_model.prelude_arch import PreludeArchModel, _phase_spans, _phase_turns
from nvoice_plan_read import DONE, Item, PlanRead
from planner.owner_clock import owner_parts
from nvoice_preregistration import integer
from planner.register_script_costs import voice_candidates
from planner.register_spun_support_seats import WALK_REACH
from planner.texture_preset_load import texture_seat_targets
from register.chord_window import bar_windows
from register.skeleton import key_pos_midi, octave_seats, root_degree_in_frame
from register.support_seat import planned_support_seat_at
from register.span_frame import seat_target, texture_of
from theory.chord_spelling import QUALITY_OFFSETS, QUALITY_TEMPLATES, identify_quality

ARTEFACT = "arch_bass_seats.yaml"
SPIN = "SPIN"   # `_phase_spans`' label for a SPIN span
# The seat sets the rows report, as preregistration `definitions.arch_nearest_set` names them (R8).
ARCH_NEAREST_SETS: tuple[str, ...] = ("dp_candidates", "render_set")
DIMINISHED_QUALITIES: tuple[str, ...] = tuple(
    name for name, offsets in QUALITY_TEMPLATES if QUALITY_OFFSETS["diminished"] <= offsets)


def phase_segments(*, phases: Sequence[tuple[str, FigurationSpec]],
                   figurations: Sequence[FigurationSpec]) -> list[tuple[str, FigurationSpec]]:
    """The PLAN's spec for every phase, labelled, once the phase layout is proved to be the plan's spans."""
    planned = {(fg.start_bar, fg.bars, fg.lead_part): fg for fg in figurations}
    layout = sorted((fg.start_bar, fg.bars, fg.lead_part) for _label, fg in phases)
    assert len(planned) == len(figurations) and layout == sorted(planned), (
        f"plan_census_arch: the phase layout {layout} is not the plan's figuration spans "
        f"{sorted((fg.start_bar, fg.bars, fg.lead_part) for fg in figurations)} -- _phase_spans no longer "
        f"builds this plan's spans, so its phase labels cannot be read off them")
    return [(label, planned[(fg.start_bar, fg.bars, fg.lead_part)]) for label, fg in phases]


def plan_phases(*, brief: ResolvedBrief, scoring: Scoring, plan: FormalPlan) -> list[tuple[str, FigurationSpec]]:
    """The plan's specs labelled by HEAD's own phase layout, `_phase_spans` called as `build_spans` calls it:
    the home key, the arch's key journey over the body, the body ending where the final cadence starts, and the owner
    parts of the brief's texture on
    the scored formation."""
    body_end = plan.total_bars - plan.cadences[-1].bars
    turns = _phase_turns(body_end=body_end, parts=owner_parts(texture=brief.texture, scoring=scoring))
    journey = arch_key_journey(brief=brief, body_end=body_end)
    phases = _phase_spans(home_key=brief.home_key, body_end=body_end, turns=turns, key_journey=journey)
    return phase_segments(phases=phases,
                          figurations=plan.figurations)


def _bars(spec: FigurationSpec) -> range:
    return range(spec.start_bar, spec.start_bar + spec.bars)


def _slot(*, plan: FormalPlan, bar: int) -> HarmonicSlot:
    windows = bar_windows(bar=bar, bar_length=plan.bar_length, grid=plan.harmonic_grid)
    assert len(windows) == 1, (
        f"plan_census_arch: SPIN bar {bar} has {len(windows)} chord windows; item (vi) reads the genre's bar "
        f"clock, one window per bar. A split SPIN bar means the arch's harmonic rhythm changed: re-read the design")
    return windows[0].slot


def _nearest(seats: Sequence[int], home: int) -> int:
    return min(seats, key=lambda midi: (abs(midi - home), midi))


def bass_seat_row(*, spec: FigurationSpec, bar: int, slot: HarmonicSlot, scoring: Scoring,
                  seats: SeatTargets) -> dict[str, object]:
    """One bass-led SPIN bar: the legacy render seat against the seat nearest the walk's home (its seat target in
    *seats*) in each set. The walk is the span's planned principal, the figure its runner (`texture_of`)."""
    texture = texture_of(spec=spec)
    assert not texture.runner_above and spec.spun_cell is not None, (
        f"plan_census_arch: bar {bar} is not a bass-led spun bar (runner_above {texture.runner_above}, "
        f"cell drawn {spec.spun_cell is not None})")
    home = seat_target(seats=seats, part=texture.principal, above_runner=not texture.runner_above)
    sup_inst = scoring.assignments[texture.principal]
    sup_base = planned_support_seat_at(slot=slot, spec=spec, bar=bar, w=0, frame_key=spec.from_key, sup_inst=sup_inst,
                                       sup_target=home)
    degree = root_degree_in_frame(slot=slot, frame_key=spec.from_key)
    dp = voice_candidates(voice=texture.principal, home_centre=float(home), reach=WALK_REACH,
                          frame_key=spec.from_key, scoring=scoring, root_degree=degree)[0]
    render = [midi for _octave, midi in octave_seats(
        degree, spec.from_key, 0, sup_inst.sounding_low, sup_inst.sounding_high)]
    legacy, nearest_dp = key_pos_midi(spec.from_key)(sup_base), _nearest(dp, home)
    return {"bar": bar, "degree": degree, "home": home, "legacy_seat": legacy, "nearest76_dp": nearest_dp,
            "nearest76_render": _nearest(render, home), "moves": legacy != nearest_dp}


def dim_bar(*, spec: FigurationSpec, bar: int, slot: HarmonicSlot) -> dict[str, object] | None:
    """The bar's diminished-family quality and degree, or None when the slot is not diminished."""
    quality = identify_quality(root_pc=slot.root_pc, pcs=slot.chord_pcs)
    if quality not in DIMINISHED_QUALITIES:
        return None
    return {"bar": bar, "degree": root_degree_in_frame(slot=slot, frame_key=spec.from_key), "quality": quality}


def measure(read: PlanRead) -> list[dict[str, object]]:
    """One row per prelude_arch plan: its SPIN segments, bass-led seats and diminished SPIN bars."""
    if not isinstance(read.model, PreludeArchModel):
        return []
    if read.stage_reached != DONE:
        return [{"genre": read.genre, "seed": read.seed, "stage_reached": read.stage_reached}]
    brief, plan, scoring = read.brief, read.plan, read.scoring
    assert brief is not None and plan is not None and scoring is not None and plan.cadences, (
        f"plan_census_arch: {read.genre} seed {read.seed} reached {DONE} without a brief, a plan with its final "
        f"cadence (the phases end where it starts) and a scoring")
    assert scoring.formation is not None, (
        f"plan_census_arch: {read.genre} seed {read.seed}: the scoring carries no formation to name the SPIN "
        f"segments' lead parts by")
    spin = [spec for label, spec in plan_phases(brief=brief, scoring=scoring, plan=plan) if label == SPIN]
    bass = [spec for spec in spin if not texture_of(spec=spec).runner_above]
    targets = texture_seat_targets(texture=brief.texture, scoring=scoring, frame=None)
    seats = [bass_seat_row(spec=spec, bar=bar, slot=_slot(plan=plan, bar=bar), scoring=scoring, seats=targets)
             for spec in bass for bar in _bars(spec)]
    dims = [row for spec in spin for bar in _bars(spec)
            if (row := dim_bar(spec=spec, bar=bar, slot=_slot(plan=plan, bar=bar))) is not None]
    return [{"genre": read.genre, "seed": read.seed, "stage_reached": DONE, "key": brief.home_key,
             "metre": f"{brief.metre[0]}/{brief.metre[1]}",
             "spin_segments": [{"start": s.start_bar, "bars": s.bars,
                                "lead_role": scoring.formation.label_of(s.lead_part)} for s in spin],
             "has_bass_led_spin": bool(bass), "bars": seats,
             "octave_moves": sum(1 for row in seats if row["moves"]), "vii_dim_bars": dims, "vii_dim_count": len(dims)}]


def _bass_led(row: Mapping[str, object]) -> bool:
    got = row["has_bass_led_spin"]
    assert isinstance(got, bool), f"{ARTEFACT}: seed {row['seed']} has_bass_led_spin is {got!r}, not a bool"
    return got


def _dim_bars(row: Mapping[str, object]) -> list[Mapping[str, object]]:
    got = row["vii_dim_bars"]
    assert isinstance(got, list), f"{ARTEFACT}: seed {row['seed']} vii_dim_bars is {got!r}, not a list"
    return got


def summarise(rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """Per seed, and the value `bands.arch_octave_moves_per_seed` binds: the FEWEST moves on a seed with a
    bass-led SPIN segment (`min_octave_moves`; None when no seed has one)."""
    done = [row for row in rows if row["stage_reached"] == DONE]
    by_seed = {integer(row, "seed", where=ARTEFACT): {
        "has_bass_led_spin": _bass_led(row), "octave_moves": integer(row, "octave_moves", where=ARTEFACT),
        "vii_dim_count": integer(row, "vii_dim_count", where=ARTEFACT)} for row in done}
    assert len(by_seed) == len(done), (
        f"{ARTEFACT}: two measured prelude_arch rows share a seed, and by_seed is keyed by the seed alone")
    moves ={seed: cell["octave_moves"] for seed, cell in by_seed.items() if cell["has_bass_led_spin"]}
    degrees = Counter(integer(bar, "degree", where=ARTEFACT) for row in done for bar in _dim_bars(row))
    return {"plans": len(rows), "refused_seeds": [row["seed"] for row in rows if row["stage_reached"] != DONE],
            "seeds_with_bass_led_spin": len(moves), "min_octave_moves": min(moves.values(), default=None),
            "seeds_without_move": [seed for seed, count in moves.items() if count == 0],
            "octave_moves": sum(moves.values()), "vii_dim_count": sum(len(_dim_bars(row)) for row in done),
            "vii_dim_by_degree": dict(sorted(degrees.items())), "by_seed": by_seed}


ITEMS: tuple[Item, ...] = (Item(artefact=ARTEFACT, measure=measure, summarise=summarise),)
