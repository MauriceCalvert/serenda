"""plan_census_candidates -- S0 N=2 census item (vii): the candidate lists S1.5a and S1.5b predict against.

prelude_voices.md sec 10 S0 (vii): "Candidate lists for S1.5a (suspension-span and develop-cut starts inside a
tenure) and S1.5b (first pedal bars after a spun span, with their holder class)". Read off the PLAN, no render;
the build plan's sec 3 (vii) fixes the definitions:

S1.5a  A spun span (one carrying a `spun_cell`) starting at bar s is INSIDE A TENURE when bar s-1 lies in a
       spun span whose figure rides the same voice (`carrier`: the span's lead part, or the formation's FIRST part
       where it names none -- the carrier `mix.mix_resolve_carrier` reads, and the part `planner.texture_plan`
       seats as the runner) -- the voice keeps the figure across the span start, which is where S1.5a threads
       the CompanionState. `cause` names every field that changed from the previous span: `key_seam`
       (from_key), `develop` (spun_develop), `cell` (spun_cell: a companion, head, climax or liquidation
       split), `family` (figure_family, e.g. the V/V upgrade `auto_texture_sequences` makes); when none did, the
       seam is the tiling's own, `block_seam`. Every tenure-internal start is listed -- the key-seam cuts sec 5.2
       names beside the develop cuts, and on the toccata every tenure-internal first strike. `suspension_span`
       marks a start in the V/V upgrade's family (`SEQUENCE_APPLIED_FAMILY`), where S1.5a "may now LEAN".
S1.5b  A span with no `spun_cell` whose bar start-1 is spun: the first pedal bar after a spun span. Its
       `holder_class` is the companion the render sounds on that bar, read off the PLAN: the span's planned
       `texture.holder_by_bar[0]` (S1.0 C6), which the texture planner draws with the render's own pick
       (`draw_companion` at the span's Locus, ordinal 0) and the render reads, asserting its phrase index.
       The pin `FigurationSpec.companion` retired with no producer (RQ7), and with it the `pinned` column.
       prelude_arch's GATHER entry bar is such a bar, so the rule lists it; no phase is named here.
       Beside it, `seam_class` classes ANY two consecutive spans by family -- spun or pedal on each side, so
       spun_spun, spun_pedal, pedal_pedal, pedal_spun -- for S1.5b's seam reporter (deleted at figure memory's
       M1.2, C9: its census lives on as the figure-memory reporter's pedal-seam column, which reads `seam_class`).

One Item writes both lists: every row carries `kind` (s1_5a | s1_5b), the artefact's rows ARE the two lists, and
`summarise` counts them. A plan the engine refused composes nothing, so it has no candidates ([]).

No private cross-module read remains: S1.0 C1 retired the arch's `_resolved_plan`, and C6 the render's
`_build_span_ctx` (the Locus) together with the per-Form VM route this item built to reach it -- the holder is
planned now, so the plan states it.
"""
from __future__ import annotations

from collections import Counter
from typing import Mapping, Sequence

from common.constants import FIGURE_FAMILY_PEDAL, SPUN_FIGURE_FAMILIES
from common.domain import FigurationSpec, Scoring
from composition_model.device_schedule_texture import SEQUENCE_APPLIED_FAMILY
from nvoice_plan_read import DONE, Item, PlanRead, tally

ARTEFACT = "s1_5_candidates.yaml"
KIND_A, KIND_B = "s1_5a", "s1_5b"
KINDS = (KIND_A, KIND_B)
# (cause token, the FigurationSpec field whose change it names), in the order a row lists them.
CAUSES = (("key_seam", "from_key"), ("develop", "spun_develop"), ("cell", "spun_cell"), ("family", "figure_family"))
BLOCK_SEAM = "block_seam"      # no listed field changed: the seam is the tiling's (a spine sub-block or device seam)
# S1.5b's four seam classes (`seam_class`), and the two a pedal span enters by.
SPUN_SPUN, SPUN_PEDAL, PEDAL_PEDAL, PEDAL_SPUN = "spun_spun", "spun_pedal", "pedal_pedal", "pedal_spun"
PEDAL_ENTRY = (SPUN_PEDAL, PEDAL_PEDAL)


def spun_by_bar(figurations: Sequence[FigurationSpec]) -> dict[int, FigurationSpec]:
    """bar -> the spun span covering it; the spans must not overlap."""
    covered = Counter(b for f in figurations for b in range(f.start_bar, f.start_bar + f.bars))
    twice = sorted(b for b, n in covered.items() if n > 1)
    assert not twice, f"plan_census_candidates: the figuration spans overlap at bars {twice}"
    return {b: f for f in figurations if f.spun_cell is not None for b in range(f.start_bar, f.start_bar + f.bars)}


def carrier(*, spec: FigurationSpec, first: int) -> int:
    """The voice the span's figure rides: its lead part (its owner part, the runner the texture plan seats), or the
    formation's FIRST part where it names none (a Form that plans no owner schedule) -- `carrier_timeline`'s rule."""
    return first if spec.lead_part is None else spec.lead_part


def tenure_starts(*, figurations: Sequence[FigurationSpec], scoring: Scoring) -> list[dict[str, object]]:
    """S1.5a: each spun span start whose previous bar is spun on the same figure voice, and what changed there."""
    assert scoring.formation is not None, (
        "plan_census_candidates: a span naming no lead part rides the formation's first part, but this scoring "
        "carries none; read the plan's own scoring, or form the fixture")
    first: int = scoring.formation.first_in_order()
    spun, out = spun_by_bar(figurations), []
    for spec in sorted(figurations, key=lambda f: f.start_bar):
        prev = spun.get(spec.start_bar - 1)
        if spec.spun_cell is None or prev is None:
            continue
        voice = carrier(spec=spec, first=first)
        if carrier(spec=prev, first=first) != voice:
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


def seam_class(*, prev: FigurationSpec, spec: FigurationSpec) -> str:
    """S1.5b's seam classes: two consecutive spans, each a pedal span or a spun one by its family (one of
    `SPUN_FIGURE_FAMILIES`). Any other family is refused: a spun-path Form plans nothing else."""
    assert all(f.figure_family == FIGURE_FAMILY_PEDAL or f.figure_family in SPUN_FIGURE_FAMILIES
               for f in (prev, spec)), (
        f"plan_census_candidates: the seam into bar {spec.start_bar} joins families {prev.figure_family!r} -> "
        f"{spec.figure_family!r}; a spun-path Form's spans are {FIGURE_FAMILY_PEDAL!r} or one of "
        f"{sorted(SPUN_FIGURE_FAMILIES)} -- fix the plan, or teach this rule the new family")
    by_pedal = {(False, False): SPUN_SPUN, (False, True): SPUN_PEDAL, (True, True): PEDAL_PEDAL,
                (True, False): PEDAL_SPUN}   # (prev is pedal, this is pedal) -> class
    return by_pedal[(prev.figure_family == FIGURE_FAMILY_PEDAL, spec.figure_family == FIGURE_FAMILY_PEDAL)]


def holder_rows(*, pairs: Sequence[tuple[FigurationSpec, FigurationSpec]]) -> list[dict[str, object]]:
    """S1.5b: the holder class each first pedal bar carries -- its planned `texture.holder_by_bar[0]`, which the
    render reads (S1.0 C6). A pedal span with no planned holder is refused: its render would refuse it too."""
    out: list[dict[str, object]] = []
    for spec, prev in pairs:
        texture = spec.texture
        assert texture is not None and texture.holder_by_bar, (
            f"plan_census_candidates: the pedal span at bar {spec.start_bar} (figure_family {spec.figure_family!r}) "
            f"carries no planned holder per bar, so its render refuses it (realize_span) -- a spun-path Form "
            f"plans every span's texture (planner.texture_plan); fix the plan")
        out.append({"kind": KIND_B, "pedal_start": spec.start_bar, "prev_spun_start": prev.start_bar,
                    "holder_class": texture.holder_by_bar[0]})
    return out


def measure(read: PlanRead) -> list[dict[str, object]]:
    """Both lists' rows for one plan, each stamped with its kind, genre and seed; [] for a refused plan."""
    if read.stage_reached != DONE:
        return []
    assert read.brief is not None and read.plan is not None and read.scoring is not None, (
        f"plan_census_candidates: {read.genre} seed {read.seed} reached {DONE} without a brief, plan and scoring")
    plan = read.plan
    rows = tenure_starts(figurations=plan.figurations, scoring=read.scoring)
    rows += holder_rows(pairs=pedal_after_spun(plan.figurations))
    return [{"kind": row["kind"], "genre": read.genre, "seed": read.seed, **row} for row in rows]


def summarise(rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """The counts per genre, cause and class. The two lists are the artefact's ROWS (each row carries its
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
        "s1_5b_holder_classes": tally([r["holder_class"] for r in b])}}


ITEMS: tuple[Item, ...] = (Item(artefact=ARTEFACT, measure=measure, summarise=summarise),)
