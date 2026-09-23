"""plan_census_candidates -- S0 N=2 census item (vii): the candidate lists S1.5a and S1.5b predict against.

prelude_voices.md sec 10 S0 (vii): "Candidate lists for S1.5a (suspension-span and develop-cut starts inside a
tenure) and S1.5b (first pedal bars after a spun span, with their holder class)". Read off the PLAN, no render;
the build plan's sec 3 (vii) fixes the definitions:

S1.5a  A spun span (one carrying a `spun_cell`) starting at bar s is INSIDE A TENURE when bar s-1 lies in a
       spun span whose figure rides the same voice (`register.span_frame.span_roles(...).fig_voice`, over the
       scorer's own layout) -- the voice keeps the figure across the span start, which is where S1.5a threads
       the CompanionState. `cause` names every field that changed from the previous span: `key_seam`
       (from_key), `develop` (spun_develop), `cell` (spun_cell: a companion, head, climax or liquidation
       split), `family` (figure_family, e.g. the V/V upgrade `auto_texture_sequences` makes); when none did, the
       seam is the tiling's own, `block_seam`. Every tenure-internal start is listed -- the key-seam cuts sec 5.2
       names beside the develop cuts, and on the toccata every tenure-internal first strike. `suspension_span`
       marks a start in the V/V upgrade's family (`SEQUENCE_APPLIED_FAMILY`), where S1.5a "may now LEAN".
S1.5b  A span with no `spun_cell` whose bar start-1 is spun: the first pedal bar after a spun span. Its
       `holder_class` is the companion the render draws for that bar, exactly as `realize_span._realize_bar`
       draws it -- the span's pinned `companion`, else `draw_companion` at the span's Locus, ordinal 0 -- over
       the VM `ResolvedPlan` the model's own render builds (device_schedule's `resolved_plan`, prelude_arch's
       `_resolved_plan`). prelude_arch's GATHER entry bar is such a bar, so the rule lists it; no phase is
       named here.

One Item writes both lists: every row carries `kind` (s1_5a | s1_5b), the artefact's rows ARE the two lists, and
`summarise` counts them. A plan the engine refused composes nothing, so it has no candidates ([]).

PRIVATE CROSS-MODULE READS, into src/ this S0 stage may not edit (promotion owed, with the exact site):
`realizer.realize_span._build_span_ctx` (the span's Locus, built as the render builds it, never restated) and
`composition_model.prelude_arch.PreludeArchModel._resolved_plan` (the arch's own VM plan).
"""
from __future__ import annotations

from collections import Counter
from typing import Callable, Mapping, Sequence

from common import voice_layout
from common.domain import FigurationSpec, FormalPlan, HarmonicGrid, ResolvedBrief, Scoring
from composition_model.base import CompositionModel
from composition_model.device_schedule_model import DeviceScheduleModel
from composition_model.device_schedule_texture import SEQUENCE_APPLIED_FAMILY
from composition_model.device_schedule_vm_route import resolved_plan
from composition_model.prelude_arch import PreludeArchModel
from nvoice_plan_read import DONE, Item, PlanRead, tally
from realizer.realize_companion_draw import draw_companion
from realizer.realize_plan import STATE_SUBJECT, ResolvedPlan
from realizer.realize_span import _build_span_ctx
from register.span_frame import span_roles
from theory.metre import bar_length

ARTEFACT = "s1_5_candidates.yaml"
KIND_A, KIND_B = "s1_5a", "s1_5b"
KINDS = (KIND_A, KIND_B)
# (cause token, the FigurationSpec field whose change it names), in the order a row lists them.
CAUSES = (("key_seam", "from_key"), ("develop", "spun_develop"), ("cell", "spun_cell"), ("family", "figure_family"))
BLOCK_SEAM = "block_seam"      # no listed field changed: the seam is the tiling's (a spine sub-block or device seam)
Route = Callable[[CompositionModel, ResolvedBrief, FormalPlan], "ResolvedPlan | None"]
# The VM plan each span-tiled Form's render builds, keyed by the model's exact type (no genre literal).
ROUTES: dict[type, Route] = {
    DeviceScheduleModel: lambda model, brief, plan: resolved_plan(brief=brief, plan=plan),
    PreludeArchModel: lambda model, brief, plan: model._resolved_plan(brief=brief, plan=plan),
}


def spun_by_bar(figurations: Sequence[FigurationSpec]) -> dict[int, FigurationSpec]:
    """bar -> the spun span covering it; the spans must not overlap."""
    covered = Counter(b for f in figurations for b in range(f.start_bar, f.start_bar + f.bars))
    twice = sorted(b for b, n in covered.items() if n > 1)
    assert not twice, f"plan_census_candidates: the figuration spans overlap at bars {twice}"
    return {b: f for f in figurations if f.spun_cell is not None for b in range(f.start_bar, f.start_bar + f.bars)}


def tenure_starts(*, figurations: Sequence[FigurationSpec], scoring: Scoring) -> list[dict[str, object]]:
    """S1.5a: each spun span start whose previous bar is spun on the same figure voice, and what changed there."""
    layout, spun, out = voice_layout.from_scoring(scoring=scoring), spun_by_bar(figurations), []
    for spec in sorted(figurations, key=lambda f: f.start_bar):
        prev = spun.get(spec.start_bar - 1)
        if spec.spun_cell is None or prev is None:
            continue
        voice = span_roles(spec=spec, layout=layout).fig_voice
        if span_roles(spec=prev, layout=layout).fig_voice != voice:
            continue
        cause = [token for token, field in CAUSES if getattr(prev, field) != getattr(spec, field)]
        out.append({"kind": KIND_A, "bar": spec.start_bar, "prev_span_start": prev.start_bar, "fig_voice": voice,
                    "cause": cause or [BLOCK_SEAM], "suspension_span": spec.figure_family == SEQUENCE_APPLIED_FAMILY,
                    "from_key_prev": prev.from_key, "from_key": spec.from_key})
    return out


def pedal_after_spun(figurations: Sequence[FigurationSpec]) -> list[tuple[FigurationSpec, FigurationSpec]]:
    """S1.5b's spans: (a span with no spun cell, the spun span covering its bar start-1)."""
    spun = spun_by_bar(figurations)
    return [(spec, spun[spec.start_bar - 1]) for spec in sorted(figurations, key=lambda f: f.start_bar)
            if spec.spun_cell is None and spec.start_bar - 1 in spun]


def holder_rows(*, pairs: Sequence[tuple[FigurationSpec, FigurationSpec]], resolved: ResolvedPlan,
                scoring: Scoring, metre: tuple[int, int], harmonic_grid: HarmonicGrid) -> list[dict[str, object]]:
    """S1.5b: the companion each first pedal bar draws, as `realize_span._realize_bar` draws its bar 0."""
    out: list[dict[str, object]] = []
    for spec, prev in pairs:
        recipe = resolved.span_recipes.get(spec.start_bar)
        assert recipe is not None, (
            f"plan_census_candidates: the pedal span at bar {spec.start_bar} (figure_family {spec.figure_family!r}) "
            f"has no SpanRecipe in the resolved VM plan, so its render refuses it (render_one_span) -- fix the plan")
        assert recipe.figure_bars[0] != STATE_SUBJECT, (
            f"plan_census_candidates: the span at bar {spec.start_bar} carries no spun cell, yet its recipe delegates "
            f"it to the spun engine ({STATE_SUBJECT}), which asserts the cell -- a planner fault, not a pedal span")
        ctx = _build_span_ctx(spec=spec, resolved=resolved, scoring=scoring, bar_length=bar_length(metre=metre),
                              metre=metre, harmonic_grid=harmonic_grid)
        out.append({"kind": KIND_B, "pedal_start": spec.start_bar, "prev_spun_start": prev.start_bar,
                    "holder_class": spec.companion or draw_companion(locus=ctx.locus, ordinal=0),
                    "pinned": spec.companion is not None})
    return out


def route_of(*, model: CompositionModel | None, brief: ResolvedBrief, plan: FormalPlan, where: str) -> ResolvedPlan:
    """The VM ResolvedPlan this plan's render builds; a Form with no route here is refused, never skipped."""
    route = ROUTES.get(type(model))
    assert route is not None and model is not None, (
        f"plan_census_candidates: {where} is a {type(model).__name__} plan with a pedal span after a spun one, and "
        f"no VM route resolves it here (known: {sorted(t.__name__ for t in ROUTES)})")
    resolved = route(model, brief, plan)
    assert resolved is not None, (
        f"plan_census_candidates: {where} resolves no VM plan (brief.realizer {brief.realizer!r}), so its render "
        f"refuses every span")
    return resolved


def measure(read: PlanRead) -> list[dict[str, object]]:
    """Both lists' rows for one plan, each stamped with its kind, genre and seed; [] for a refused plan."""
    if read.stage_reached != DONE:
        return []
    assert read.brief is not None and read.plan is not None and read.scoring is not None, (
        f"plan_census_candidates: {read.genre} seed {read.seed} reached {DONE} without a brief, plan and scoring")
    plan, where = read.plan, f"{read.genre} seed {read.seed}"
    rows, pairs = tenure_starts(figurations=plan.figurations, scoring=read.scoring), pedal_after_spun(plan.figurations)
    if pairs:
        resolved = route_of(model=read.model, brief=read.brief, plan=plan, where=where)
        rows += holder_rows(pairs=pairs, resolved=resolved, scoring=read.scoring, metre=read.brief.metre,
                            harmonic_grid=plan.harmonic_grid)
    return [{"kind": row["kind"], "genre": read.genre, "seed": read.seed, **row} for row in rows]


def summarise(rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """The counts per genre, cause, class and pin. The two lists are the artefact's ROWS (each row carries its
    `kind`), which the census CLI writes beside this summary, so they are not repeated here."""
    unknown = sorted({str(r["kind"]) for r in rows} - set(KINDS))
    assert not unknown, f"plan_census_candidates: rows of unknown kind {unknown}; the kinds are {KINDS}"
    lists = {kind: [r for r in rows if r["kind"] == kind] for kind in KINDS}
    a, b = lists[KIND_A], lists[KIND_B]
    return {"counts": {
        "rows_per_genre": {kind: tally([r["genre"] for r in lists[kind]]) for kind in KINDS},
        "plans_per_genre": {kind: tally([g for g, _s in {(r["genre"], r["seed"]) for r in lists[kind]}])
                            for kind in KINDS},
        "s1_5a_causes": tally([c for r in a for c in r["cause"]]),
        "s1_5a_suspension_spans": tally([r["genre"] for r in a if r["suspension_span"]]),
        "s1_5b_holder_classes": tally([r["holder_class"] for r in b]),
        "s1_5b_pinned": sum(bool(r["pinned"]) for r in b)}}


ITEMS: tuple[Item, ...] = (Item(artefact=ARTEFACT, measure=measure, summarise=summarise),)
