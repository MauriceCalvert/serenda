# lawcheck: M008 analysis tool -- S1.3's dark reporter CLI: per plan of the S0 census population it runs the plan layer's four solves, totals S1.3's seat moves, refusals, ladder entries and close floors and the rejected widening's diagnostics, cross-checks them against census (i), and stages the table, the summaries and the provenance
"""nvoice_s1_3_reporter -- S1.3's DARK reporter: the walk's seat under plan-hard clearance (HEAD's own candidates, A1 on
every window), solved beside HEAD's over the S0 census population, before any src reads it (prelude_voices.md sec 10
S1.3 "Build", its first step; the S1.3 build plan sec 4, commit R).

    .venv\\Scripts\\python.exe tools\\nvoice_s1_3_reporter.py --approved <genre>:<seeds> ...
    .venv\\Scripts\\python.exe tools\\nvoice_s1_3_reporter.py --topic output\\s1_3_trial --plans <genre>:<seeds>

THE POPULATION is the S0 plan census's (`data/mined/nvoice/plan_census_2v/plan_population.yaml`), each plan built by
`nvoice_plan_read.plan_read`; `--plans` narrows it for a trial (every named plan must be one of it). The P4-APPROVED
seeds are the census registration's referent (`preregistration.yaml` `referent.p4_approved`, its genre's) plus each
`--approved genre:seeds` (the heard seeds of the other genres, prelude_voices.md sec 10 P4) -- no genre is named in
code (M010). The topic (default `data/mined/nvoice/s1_3_seat/`; a trial goes under the gitignored `output/`) receives
`seat_solve.yaml` ({summary: {per_plan, totals, cross_check}, rows}) and `provenance.json`.

PER PLAN the plan layer (`nvoice_s1_3_plan`) solves HEAD's own chain four ways -- HEAD; S13, HEAD's own walk
candidates with A1 (what B1 builds); and the DIAGNOSTICS of the rejected render-set widening, SET (apex alone) and
SET13 (apex + A1) -- and joins them per spun chord window; a refusal is COUNTED, never raised. The TOTALS name what
S1.3's prediction and hard stops read -- S13's a1_source, continuity, derived and lane_only windows, its sounding
moves, refusals (those on a P4-approved seed apart), ladder entries, close floors and touched P4-approved plans, and
the two parity tests' failures (fig_parity, render_pick_is_lane) -- then `head_set_a1_empty` (the windows where
HEAD's set has no A1-clearing seat and the render set has one: the parity the widening was wanted for), then the
same counts for each diagnostic, so the rejected widening stays measured.

THE CROSS-CHECK against census (i) (`plan_census_2v/seat_clearance.yaml`, the plans measured here): S13's a1_source
windows must be census (i)'s w=0 `reoctave` rows, S13's seat there census (i)'s `head_seat`, and S13's refusals
census (i)'s `relaxed` bars. A mismatch is PRINTED LOUDLY and staged; the tool exits 0 either way, because it is a
measurement, not a gate -- the build stops on it, not the tool.

The draw path is ASSERTED clean (`nvoice_code_state.plan_draw_state`) before the first plan and again, over the
whole import closure, before anything is written; the table is written first and the provenance LAST. A PRE-S1.3
INSTRUMENT: once B1 lands the plan layer refuses every plan at its own precondition ("S1.3 has landed").
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import sys
import time
from pathlib import Path
from typing import Mapping, Sequence

import yaml

import census_nvoice_plans as census
import nvoice_s1_3_plan as plan_layer
import plan_census_seats as seats
from nvoice_code_state import (PLAN_MEASUREMENT_ROOTS, REPO, dirty_paths, import_closure, plan_draw_state,
                               write_plan_provenance)
from nvoice_plan_population_load import POPULATION_FILE, PlanKey, load_plan_population
from nvoice_plan_read import DONE, plan_read
from nvoice_settings import PROVENANCE_FILE

TOOL = "tools/nvoice_s1_3_reporter.py"
DEFAULT_TOPIC = REPO / "data" / "mined" / "nvoice" / "s1_3_seat"
CENSUS_TOPIC = census.DEFAULT_TOPIC   # the S0 plan census: the population, the P4 referent, census (i)
ARTEFACT = "seat_solve.yaml"
MATCH, MISMATCH = "match", "mismatch"
CENSUS_KEYS = ("genre", "seed", "bar", "window", "class", "head_seat")   # the census (i) columns read here
Window = tuple[str, int, int]            # (genre, seed, bar): a first window
CensusRows = Mapping[tuple[str, int, int, int], Mapping[str, object]]


def plan_seeds(text: str) -> tuple[str, tuple[int, ...]]:
    """`genre:seed,seed,...` read as (genre, seeds)."""
    genre, sep, seeds = text.partition(":")
    assert sep and genre and seeds and all(part.isdigit() for part in seeds.split(",")), (
        f"S1.3 reporter: {text!r} is not `genre:seed,seed,...`")
    return genre, tuple(int(part) for part in seeds.split(","))


def population(filters: Sequence[tuple[str, tuple[int, ...]]]) -> tuple[PlanKey, ...]:
    """The census population's plans, narrowed to `filters` (none = all), each of which must be one of them."""
    keys = load_plan_population(CENSUS_TOPIC)
    wanted = {(genre, seed) for genre, seeds in filters for seed in seeds}
    unknown = sorted(wanted - {(genre, seed) for genre, seed, _key in keys})
    assert not unknown, f"S1.3 reporter: {unknown} are not plans of the census population {CENSUS_TOPIC}"
    return tuple(key for key in keys if not wanted or key[:2] in wanted)


def approved_plans(referent_genre: str, referent: Sequence[int] | None,
                   extra: Sequence[tuple[str, tuple[int, ...]]]) -> set[tuple[str, int]]:
    """The P4-approved plans: the registration's referent seeds of its genre, and each `--approved` genre's seeds --
    every one a plan of the census population."""
    approved = {(referent_genre, seed) for seed in referent or ()} | {
        (genre, seed) for genre, seeds in extra for seed in seeds}
    unknown = sorted(approved - {(genre, seed) for genre, seed, _key in load_plan_population(CENSUS_TOPIC)})
    assert not unknown, f"S1.3 reporter: the approved plans {unknown} are not plans of the census population"
    return approved


def census_windows(rows: Sequence[Mapping[str, object]]) -> dict[tuple[str, int, int, int], Mapping[str, object]]:
    """Census (i)'s rows keyed (genre, seed, bar, window); a row lacking a column read here, of an unknown class, or
    stated twice is refused -- the census is re-staged or this reader fixed, never a row skipped."""
    out: dict[tuple[str, int, int, int], Mapping[str, object]] = {}
    for row in rows:
        assert all(key in row for key in CENSUS_KEYS) and row["class"] in seats.CLASSES, (
            f"S1.3 reporter: census (i) row {dict(row)!r} lacks one of {CENSUS_KEYS} or is not one of {seats.CLASSES} "
            f"-- not a {seats.ARTEFACT} row: re-stage the census, or fix this reader")
        key = (str(row["genre"]), int(row["seed"]), int(row["bar"]), int(row["window"]))
        assert key not in out, f"S1.3 reporter: census (i) states window {key} twice"
        out[key] = row
    return out


def refused_bars(per_plan: Sequence[Mapping[str, object]], solve: str) -> list[Window]:
    """Every bar a solve's refusal leaves empty, over the plans."""
    return sorted((str(p["genre"]), int(p["seed"]), bar) for p in per_plan if p["stage_reached"] == DONE
                  and p["refusals"][solve] is not None for span in p["refusals"][solve]["spans"] for bar in span["bars"])


def cross_check(rows: Sequence[Mapping[str, object]], census_rows: CensusRows,
                refused: Sequence[Window]) -> dict[str, object]:
    """S1.3's prediction against census (i): S13's a1_source first windows, its seat there, its refusals."""
    ours = {(str(r["genre"]), int(r["seed"]), int(r["bar"])): r for r in rows if r["window"] == 0}
    mine = {key for key, row in ours.items() if row["class"] == plan_layer.A1_SOURCE}
    theirs = {key[:3] for key, row in census_rows.items() if key[3] == 0 and row["class"] == seats.REOCTAVE}
    seat_off = [{"window": list(k), "s13_seat": ours[k]["s13_seat"], "census_head_seat": census_rows[(*k, 0)]["head_seat"]}
                for k in sorted(mine & theirs) if ours[k]["s13_seat"] != census_rows[(*k, 0)]["head_seat"]]
    relaxed = sorted({key[:3] for key, row in census_rows.items() if row["class"] == seats.RELAXED})
    agree = mine == theirs and not seat_off and sorted(set(refused)) == relaxed
    return {"verdict": MATCH if agree else MISMATCH, "a1_source": [list(k) for k in sorted(mine)],
            "census_reoctave_w0": [list(k) for k in sorted(theirs)],
            "missing": [list(k) for k in sorted(theirs - mine)], "extra": [list(k) for k in sorted(mine - theirs)],
            "s13_seat_mismatch": seat_off, "s13_refused": [list(k) for k in sorted(set(refused))],
            "census_relaxed": [list(k) for k in relaxed]}


def _windows(rows: Sequence[Mapping[str, object]], column: str) -> list[list[object]]:
    return [[r["genre"], r["seed"], r["bar"], r["window"]] for r in rows if r[column] is True]


def solve_totals(per_plan: Sequence[Mapping[str, object]], rows: Sequence[Mapping[str, object]],
                 name: str) -> dict[str, object]:
    """One solve against HEAD over the population: its moved and sounding windows, its refusals, its ladder
    entries, the close floors it moves, and the P4-approved plans it touches."""
    done = [p for p in per_plan if p["stage_reached"] == DONE]
    refusals = [{"genre": p["genre"], "seed": p["seed"], "p4_approved": p["p4_approved"],
                 "spans": p["refusals"][name]["spans"]} for p in done if p["refusals"][name]]
    touched = sorted({(str(r["genre"]), int(r["seed"])) for r in rows if r[f"{name}_moved"]})
    return {"moved": len(_windows(rows, f"{name}_moved")), "sounding_moved": _windows(rows, f"{name}_sounding_moved"),
            "refusals": refusals, "refusals_on_p4_approved": [r for r in refusals if r["p4_approved"]],
            "ladder_entries": [[p["genre"], p["seed"]] for p in done if p["ladder_entry"][name]],
            "body_floor_changed": [{"genre": p["genre"], "seed": p["seed"], "head": p["body_floor"][plan_layer.HEAD],
                                    name: p["body_floor"][name], "stamped": p["body_floor"]["stamped"]}
                                   for p in done if p["floor_changed"][name]],
            "plans_touched": [list(k) for k in touched],
            "p4_approved_touched": [list(k) for k in touched if any(
                p["p4_approved"] for p in done if (p["genre"], p["seed"]) == k)]}


def totals(per_plan: Sequence[Mapping[str, object]], rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """What S1.3's prediction and hard stops read, over the population; then the rejected widening's diagnostics."""
    s13 = solve_totals(per_plan, rows, plan_layer.S13)
    return {"plans": len(per_plan), "head_refused": [[p["genre"], p["seed"]] for p in per_plan
                                                     if p["stage_reached"] != DONE],
            "spun_windows": len(rows), plan_layer.S13: {
                **s13, "classes": {c: sum(1 for r in rows if r["class"] == c) for c in plan_layer.CLASSES},
                "a1_source_windows": [[r["genre"], r["seed"], r["bar"], r["window"]] for r in rows
                                      if r["class"] == plan_layer.A1_SOURCE],
                "lane_only": len(_windows(rows, "lane_only"))},
            "head_set_a1_empty": _windows(rows, "head_set_a1_empty"),
            "fig_parity_failed": [[r["genre"], r["seed"], r["bar"], r["window"]] for r in rows if r["fig_parity"] is False],
            "render_pick_not_lane": [[r["genre"], r["seed"], r["bar"], r["window"]] for r in rows
                                     if r["render_pick_is_lane"] is False],
            "diagnostic": {name: {**solve_totals(per_plan, rows, name), "edge": len(_windows(rows, f"{name}_edge"))}
                           for name in plan_layer.DIAGNOSTICS}}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def provenance(topic: Path, *, keys: Sequence[PlanKey], approved: set[tuple[str, int]],
               registration_sha256: str) -> dict[str, object]:
    """The run's record, its draw path ASSERTED clean over the whole import closure; nothing written."""
    state = plan_draw_state(topic)
    return {"tool": TOOL, "run_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "plans": [list(key) for key in keys], "p4_approved": sorted([list(a) for a in approved]),
            "census": {"topic": CENSUS_TOPIC.relative_to(REPO).as_posix(), "registration_sha256": registration_sha256,
                       "population_sha256": _sha256(CENSUS_TOPIC / POPULATION_FILE),
                       "seat_clearance_sha256": _sha256(CENSUS_TOPIC / seats.ARTEFACT)},
            "code": state, "dirty_measurement_files": sorted(set(dirty_paths(PLAN_MEASUREMENT_ROOTS)) & set(import_closure())),
            "artefacts": [ARTEFACT, PROVENANCE_FILE]}


def stage(topic: Path, artefact: Mapping[str, object], record: Mapping[str, object]) -> None:
    """The old provenance first (a part-written topic never pins a HEAD to a table it did not write), the table,
    the provenance LAST."""
    topic.mkdir(parents=True, exist_ok=True)
    (topic / PROVENANCE_FILE).unlink(missing_ok=True)
    (topic / ARTEFACT).write_text(yaml.safe_dump(dict(artefact), sort_keys=False, width=120, allow_unicode=False),
                                  encoding="utf-8")
    write_plan_provenance(topic, record)


def _brief(block: Mapping[str, object]) -> dict[str, object]:
    """A solve's totals for the console: counts where the table holds lists."""
    return {key: len(value) if isinstance(value, list) else value for key, value in block.items()}


def report(per_plan: Sequence[Mapping[str, object]], total: Mapping[str, object], check: Mapping[str, object]) -> None:
    for p in (p for p in per_plan if p["stage_reached"] == DONE):
        refused = {name: [span["bars"] for span in p["refusals"][name]["spans"]] for name in plan_layer.SOLVES
                   if p["refusals"][name]}
        print(f"{p['genre']:>16} {p['seed']:>4} {p['key'] or '':>3}{' P4' if p['p4_approved'] else '   '}  "
              f"windows {p['spun_windows']:>3}  s13 moved {p['s13_moved']:>2} {p['classes']} lane_only "
              f"{p['lane_only']} sounding {p['s13_sounding_moved']}  a1_empty {p['head_set_a1_empty']}  "
              f"refused {refused}  ladder {[n for n, e in p['ladder_entry'].items() if e]}  floor "
              f"{p['body_floor'][plan_layer.HEAD]}->{p['body_floor'][plan_layer.S13]}  diag {p['diagnostic']}")
    print(f"S13: {_brief(total[plan_layer.S13])}")
    print(f"head_set_a1_empty: {total['head_set_a1_empty']}  fig_parity_failed {len(total['fig_parity_failed'])}  "
          f"render_pick_not_lane {len(total['render_pick_not_lane'])}  head_refused {total['head_refused']}")
    for name, block in total["diagnostic"].items():
        print(f"DIAGNOSTIC {name}: {_brief(block)}")
    if check["verdict"] == MATCH:
        print(f"CROSS-CHECK against census (i): {MATCH} -- a1_source {check['a1_source']}")
        return
    print("!" * 100 + "\n!!! CROSS-CHECK AGAINST CENSUS (i): MISMATCH -- S1.3's prediction is FALSIFIED on these windows:")
    for key in ("missing", "extra", "s13_seat_mismatch", "s13_refused", "census_relaxed"):
        print(f"!!!   {key}: {check[key]}")
    print("!" * 100)


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="S1.3's dark reporter (prelude_voices.md sec 10 S1.3).")
    ap.add_argument("--approved", type=plan_seeds, action="append", default=[],
                    help="genre:seeds heard and approved at P4, beyond the census registration's referent")
    ap.add_argument("--plans", type=plan_seeds, action="append", default=[],
                    help="genre:seeds -- measure only these census plans (a trial); default the whole population")
    ap.add_argument("--topic", type=Path, default=DEFAULT_TOPIC, help="the folder the artefacts are written to")
    args = ap.parse_args(argv)
    topic = args.topic.resolve()
    plan_draw_state(topic)   # a dirty draw path refuses before a single plan is built
    reg, keys = census.registration(CENSUS_TOPIC), population(args.plans)
    approved = approved_plans(reg.referent_genre, reg.p4_approved, args.approved)
    census_rows = census_windows(yaml.safe_load((CENSUS_TOPIC / seats.ARTEFACT).read_text(encoding="utf-8"))["rows"])
    started, per_plan, rows = time.perf_counter(), [], []
    for genre, seed, home_key in keys:
        summary, got = plan_layer.measure_plan(plan_read(genre, seed, home_key), approved=(genre, seed) in approved)
        per_plan.append(summary)
        rows.extend(got)
        print(f"[{len(per_plan)}/{len(keys)}] {genre} {seed}: {summary['stage_reached']}", flush=True)
    measured = {(genre, seed) for genre, seed, _key in keys}
    check = cross_check(rows, {key: row for key, row in census_rows.items() if key[:2] in measured},
                        refused_bars(per_plan, plan_layer.S13))
    total = totals(per_plan, rows)
    record = provenance(topic, keys=keys, approved=approved, registration_sha256=reg.sha256)
    stage(topic, {"summary": {"per_plan": per_plan, "totals": total, "cross_check": check}, "rows": rows}, record)
    report(per_plan, total, check)
    print(f"elapsed {time.perf_counter() - started:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
