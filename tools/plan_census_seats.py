"""plan_census_seats -- S0 N=2 census item (i): seat clearance incidence, one row per sounding spun chord window.

prelude_voices.md sec 10 S0, N=2 census (i); build plan sec 3 (i). For every SOUNDING walk window -- every chord
window of every bar of every spun span (`spun_cell` set) of a finished plan whose walk sounds, EVERY window
`register.chord_window.bar_windows` yields, never an assumed two; a T walk (a D.solo's) has no window since S1.4 --
the line-plan door gives the figure root (`register.support_seat.planned_runner_root`: the window's PLANNED root,
its bar's octave shift included, figure_memory.md S3.4) and the seat rule fill 2 seats by gives HEAD's support seat
(`register.support_seat.planned_support_seat`, called exactly as `realizer.spun_window.window_support_seat` calls it),
and the window is classed against HEAD's pick rule with the clearance SWITCHED OFF (R3, `later_window_comparator:
unfiltered_rule`):

  kept      the unfiltered pick (nearest the support target; at or below it when bass-led) already clears the
            figure root by FIGURATION_SUPPORT_CLEARANCE on its own side, so HEAD seats it unchanged;
  reoctave  it does not, but another compass seat does, so HEAD re-octaves the support;
  relaxed   no compass seat clears: HEAD took the widest gap here until S1.3 deleted the relaxation, and the plan
            now refuses such a window at the walk solve (A1);
  mismatch  window 0's figure root is not the PLANNED root (`register_targets`, moved by the bar's planned octave
            shift): S1.3's premise fails in that window, so it is REPORTED, never classed.

The unfiltered pick is `support_octave` itself, handed a SENTINEL figure root that every seat clears: its filter
then passes everything and only HEAD's own pick rule is left, which is never restated. The support TARGET is
HEAD's too, `register.support_seat.support_target` (public since S1.0 C12: the DP walk seat, the stamped lane;
the legacy walk target plus the bass-led lift, read where no lanes were stamped, was deleted at S1.1a), read at
every window as the bar's FIRST-window aim --
the S0 comparator this census was registered on (R3), so a later window is classed against the bar's walk seat,
never against its own derived lane (S1.0 C14), on which the render's pick is idempotent; only the SOURCE label is
this tool's. The
`kept_is_head_seat` self-check still holds the pick to HEAD's: the clearing pick equals the unfiltered one exactly
when nothing had to move.

R2 (`reoctave_population: dp_seated_pooled`): the band is read on the pooled windows the DP walk seats
(`seat_source` walk_dp: prelude and praeludium when the census was staged, and every spun window since S1.1a,
prelude_arch's included); the legacy-seated windows are the reference row (prelude_arch before S1.1a). No genre is
named in code: the seat regime pools. Since S1.1a the reference row is EMPTY on HEAD -- a lane-less spun span is
refused by the seat itself (`support_target`) before a row is written, and this census lets HEAD's asserts surface
-- so `legacy` labels only the windows of a census staged before S1.1a; the label and the pool are kept so a
re-staged census keeps the staged artefact's shape and its diff shows S1.1a's move.
D.solo windows were FLAGGED and COUNTED until S1.4 (a per-row `solo` flag and a `solo` block in each pool). From
S1.4 a D.solo's walk is tacet -- the span's planned texture seats its principal T (`tacet`, the texture's one test
`SpanTexture.runner_alone`), the render renders its runner alone (S1.4 B1) and the register plan scripts no window
for its walk (B3) -- so there is no window to seat, flag or count: the span is skipped, and the solo blocks are
counted in (iii) (R2's design edit, S1.4 B3; the token `dp_seated_pooled` unchanged).

SELF-CHECKS ARE MEASURED, NOT ASSERTED: the census measures S1.3's premise, so each check in `CHECKS` is applied
from the row's own fields and every failure is a `negative_results` entry. HEAD's own asserts (a spun bar with no
walk seat, or since S1.1a a spun span with no lane door, in `planned_support_seat`; a span with no line-plan door,
in `planned_runner_root`) surface uncaught.

The seat rules are read, never restated: `register.support_seat.planned_runner_root`, `.planned_support_seat`,
`.support_octave`, `.support_seats` (the complete seat set) and `.clearance_gap` (S1.3 commit P stated the last two
once). Each IS the plan's own seat rule; restating one here would be the worse defect.
"""
from __future__ import annotations

from typing import Callable, Mapping, Sequence, cast

from common.constants import FIGURATION_SUPPORT_CLEARANCE
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import FigurationSpec
from nvoice_plan_read import DONE, Item, PlanRead
from register.chord_window import bar_windows
from register.skeleton import key_pos_midi
from register.support_seat import (clearance_gap, planned_runner_root, planned_support_seat, support_octave,
                                   support_seats, support_target)
from register.span_frame import texture_of
from texture_grammar_stats import share

ARTEFACT = "seat_clearance.yaml"
KEPT, REOCTAVE, RELAXED, MISMATCH = "kept", "reoctave", "relaxed", "mismatch"
CLASSES = (KEPT, REOCTAVE, RELAXED, MISMATCH)
WALK_DP, LEGACY = "walk_dp", "legacy"    # seat_source: the register DP's walk seat, or the legacy walk target
# The registration's `definitions` tokens THIS module implements (R2, R3); the CLI one_of-checks against them.
DEFINITIONS = {"reoctave_population": "dp_seated_pooled", "later_window_comparator": "unfiltered_rule"}
Seats = tuple[tuple[int, int], ...]      # octave_seats' (octave, root MIDI) choice set
Row = Mapping[str, object]
# The self-checks, each (applies to this row, passes on this row), read from the row's own fields.
CHECKS: dict[str, tuple[Callable[[Row], bool], Callable[[Row], bool]]] = {
    "fig_root_matches_plan": (lambda r: r["fig_root_matches_plan"] is not None,
                              lambda r: r["fig_root_matches_plan"] is True),
    "dp_seat_in_render_set": (lambda r: r["window"] == 0 and r["seat_source"] == WALK_DP,
                              lambda r: r["unfiltered_seat"] == r["target"]),
    "kept_is_head_seat": (lambda r: r["class"] == KEPT, lambda r: r["head_seat"] == r["unfiltered_seat"]),
    "relaxed_is_widest_gap": (lambda r: r["class"] == RELAXED, lambda r: r["gap_head"] == r["gap_widest"]),
}
_DETAIL = ("span_start", "lead_role", "seat_source", "planned_fig_root", "fig_root", "target", "unfiltered_seat",
           "head_seat", "gap_head", "gap_widest", "class")


def gap(seat: int, *, fig_root: int, fig_is_upper: bool) -> int:
    """Semitones from the support seat to the figure root, on the support's own side -- `support_octave`'s own
    `clearance_gap`, read rather than restated."""
    return clearance_gap(seat_midi=seat, fig_root_midi=fig_root, fig_is_upper=fig_is_upper)


def classify(*, seats: Seats, target: int, fig_root: int, fig_is_upper: bool, bar: int) -> tuple[int, bool, str]:
    """(the unfiltered seat's MIDI, whether ANY seat clears, kept|reoctave|relaxed): HEAD's `support_octave`
    handed a sentinel figure root that every seat clears, so only its pick rule decides."""
    assert seats, f"classify: bar {bar} has an empty support seat set, so there is nothing to class"
    midis = [m for _o, m in seats]
    sentinel = (max(midis) + FIGURATION_SUPPORT_CLEARANCE if fig_is_upper
                else min(midis) - FIGURATION_SUPPORT_CLEARANCE)
    unfiltered = dict(seats)[support_octave(seats=seats, target_midi=target, fig_root_midi=sentinel,
                                             fig_is_upper=fig_is_upper, bar=bar)]
    any_clear = any(gap(m, fig_root=fig_root, fig_is_upper=fig_is_upper) >= FIGURATION_SUPPORT_CLEARANCE
                    for m in midis)
    if gap(unfiltered, fig_root=fig_root, fig_is_upper=fig_is_upper) >= FIGURATION_SUPPORT_CLEARANCE:
        return unfiltered, any_clear, KEPT
    return unfiltered, any_clear, REOCTAVE if any_clear else RELAXED


def seat_source(*, spec: FigurationSpec) -> str:
    """Which regime aimed the support: the DP walk seat, or the legacy target -- `support_target`'s two branches
    until S1.1a, which deleted the second. `span_rows` seats first, so a row reaches here only laned on HEAD."""
    return WALK_DP if spec.gait_variant is not None and spec.gait_variant.lanes is not None else LEGACY


def window_row(*, window: int, bar: int, fig_root: int, planned_fig_root: int | None, head_seat: int,
               seats: Seats, target: int, fig_is_upper: bool) -> dict[str, object]:
    """One window's seat fields. Window 0 whose figure root is not the planned one is a MISMATCH, not a class."""
    unfiltered, any_clear, cls = classify(seats=seats, target=target, fig_root=fig_root,
                                          fig_is_upper=fig_is_upper, bar=bar)
    matches = None if window > 0 or planned_fig_root is None else fig_root == planned_fig_root
    return {"planned_fig_root": planned_fig_root, "fig_root": fig_root, "fig_root_matches_plan": matches,
            "target": target, "unfiltered_seat": unfiltered, "head_seat": head_seat,
            "gap_head": gap(head_seat, fig_root=fig_root, fig_is_upper=fig_is_upper),
            "gap_widest": max(gap(m, fig_root=fig_root, fig_is_upper=fig_is_upper) for _o, m in seats),
            "any_clear": any_clear, "class": MISMATCH if matches is False else cls}


def span_rows(*, read: PlanRead, spec: FigurationSpec) -> list[dict[str, object]]:
    """Every chord window of every bar of one spun span whose walk sounds: the figure's PLANNED root off the
    line-plan door, the support seated by `planned_support_seat` exactly as fill 2 seats it -- the figure on the
    span's planned runner, the support on its principal, their side the texture's (`register.span_frame.texture_of`)."""
    assert read.scoring is not None and read.scoring.formation is not None and read.plan is not None and (
        spec.spun_cell is not None), (
        f"span_rows: {read.genre} seed {read.seed} span at bar {spec.start_bar} has no scoring (from its "
        f"formation), plan or cell")
    texture = texture_of(spec=spec)
    pos, sup_inst = key_pos_midi(spec.from_key), read.scoring.assignments[texture.principal]
    planned = spec.gait_variant.register_targets if spec.gait_variant is not None else ()
    rows: list[dict[str, object]] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        windows = bar_windows(bar=bar, bar_length=read.plan.bar_length, grid=read.plan.harmonic_grid)
        for w, win in enumerate(windows):
            fig_root = planned_runner_root(spec=spec, bar=bar, w=w)
            sup_base = planned_support_seat(slot=win.slot, spec=spec, bar=bar, w=w, frame_key=spec.from_key,
                                            sup_inst=sup_inst)
            target, source = support_target(spec=spec, bar=bar, w=0), seat_source(spec=spec)
            seats = support_seats(slot=win.slot, frame_key=spec.from_key, sup_inst=sup_inst, bar=bar)
            rows.append({"genre": read.genre, "seed": read.seed, "bar": bar, "window": w, "n_windows": len(windows),
                         "span_start": spec.start_bar, "figure_family": spec.figure_family,
                         "lead_role": read.scoring.formation.label_of(texture.runner), "seat_source": source,
                         **window_row(window=w, bar=bar, fig_root=fig_root, head_seat=pos(sup_base), seats=seats,
                                      planned_fig_root=_planned_root(spec=spec, planned=planned, bar=bar, w=w),
                                      target=target, fig_is_upper=texture.runner_above)})
    return rows


def _planned_root(*, spec: FigurationSpec, planned: tuple[int, ...], bar: int, w: int) -> int | None:
    """The trajectory's root of *bar* (`register_targets`) moved by the bar's planned octave shift (the door's
    `RunnerPlan.shift`): the root the door's seat must equal -- None where no trajectory is stamped."""
    if not planned:
        return None
    gv = spec.gait_variant
    assert gv is not None and gv.line_plan is not None, f"bar {bar}: a stamped trajectory and no line-plan door"
    window = gv.line_plan[texture_of(spec=spec).runner][(bar, w)]
    assert window.runner is not None, f"bar {bar} window {w}: the door's runner window carries no runner plan"
    return planned[bar - 1] + PIECE_OCTAVE_SEMITONES * window.runner.shift


def measure(read: PlanRead) -> list[dict[str, object]]:
    """Item (i)'s rows for one plan: every sounding spun chord window, a T span's walk skipped (it is tacet, S1.4);
    [] for a refused plan or one with no spun span."""
    if read.stage_reached != DONE:
        return []
    assert read.brief is not None and read.plan is not None, (
        f"measure: {read.genre} seed {read.seed} reached {DONE} without a brief and a plan")
    return [row for spec in sorted(read.plan.figurations, key=lambda f: f.start_bar)
            if spec.spun_cell is not None and not tacet(spec=spec) for row in span_rows(read=read, spec=spec)]


def tacet(spec: FigurationSpec) -> bool:
    """Whether the span's planned texture seats its principal T (a D.solo span, S1.0 C7): the texture's one test
    (`SpanTexture.runner_alone`), by which the render renders the runner alone and not the T voice (S1.4 B1), and
    the register plan scripts that voice no window (S1.4 B3)."""
    assert spec.texture is not None, (
        f"plan_census_seats: the span at bar {spec.start_bar} carries no planned texture -- every span of a "
        f"spun-path Form is stamped by planner.texture_plan, and the render reads its tacet seats")
    return spec.texture.runner_alone


def counts(rows: Sequence[Row]) -> dict[str, object]:
    """Windows per class, and the re-octave share of ALL of them (`texture_grammar_stats.share`: three places,
    like every S0 share, and None over no window)."""
    tally = {c: sum(1 for r in rows if r["class"] == c) for c in CLASSES}
    return {"windows": len(rows), **tally, "reoctave_share": share(tally[REOCTAVE], len(rows))}


def pooled(rows: Sequence[Row], *, source: str) -> dict[str, object]:
    """The windows one seat regime seats, pooled over every genre it serves."""
    mine = [r for r in rows if r["seat_source"] == source]
    return {"seat_source": source, "genres": sorted({str(r["genre"]) for r in mine}), **counts(mine)}


def negative_results(rows: Sequence[Row]) -> list[dict[str, object]]:
    """Every failed self-check, one entry each, with the window's seat fields as its detail."""
    return [{"genre": r["genre"], "seed": r["seed"], "bar": r["bar"], "window": r["window"], "check": name,
             "detail": ", ".join(f"{k} {r[k]}" for k in _DETAIL)}
            for r in rows for name, (applies, passes) in CHECKS.items() if applies(r) and not passes(r)]


def summarise(rows: Sequence[Row]) -> dict[str, object]:
    """Per (genre, seed), per genre, the DP pool (the band's population), the legacy reference, the checks."""
    genres = list(dict.fromkeys(str(r["genre"]) for r in rows))
    return {"classes": list(CLASSES), "clearance": FIGURATION_SUPPORT_CLEARANCE, "definitions": dict(DEFINITIONS),
            "by_genre_seed": {g: {cast(int, s): counts([r for r in rows if r["genre"] == g and r["seed"] == s])
                                  for s in dict.fromkeys(r["seed"] for r in rows if r["genre"] == g)} for g in genres},
            "by_genre": {g: counts([r for r in rows if r["genre"] == g]) for g in genres},
            "pooled_dp": pooled(rows, source=WALK_DP), "reference_legacy": pooled(rows, source=LEGACY),
            "self_checks": {name: {"applied": sum(1 for r in rows if applies(r)),
                                   "failed": sum(1 for r in rows if applies(r) and not passes(r))}
                            for name, (applies, passes) in CHECKS.items()},
            "negative_results": negative_results(rows)}


def referent_relaxations(summary: Mapping[str, object], *, genre: str, seeds: Sequence[int]) -> dict[str, object]:
    """The (i) referent count: relaxed windows over the referent seeds, the seeds that relaxed, and the seeds with
    NO spun window here (a refused plan), which the count cannot speak for."""
    by_genre_seed = summary["by_genre_seed"]
    assert isinstance(by_genre_seed, dict), "referent_relaxations: the summary carries no by_genre_seed table"
    by_seed = cast(dict[int, dict[str, int]], by_genre_seed.get(genre, {}))
    relaxed = {seed: by_seed[seed][RELAXED] for seed in seeds if seed in by_seed}
    return {"genre": genre, "seeds": list(seeds), "relaxed": sum(relaxed.values()),
            "relaxed_seeds": [s for s, n in relaxed.items() if n], "missing": [s for s in seeds if s not in by_seed]}


ITEMS: tuple[Item, ...] = (Item(artefact=ARTEFACT, measure=measure, summarise=summarise),)
