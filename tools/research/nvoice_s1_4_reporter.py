# lawcheck: M008 analysis tool -- S1.4's dark reporter CLI: per plan of the S0 census population it runs the plan layer's three solves, totals the moves per class, the presence faults, violations, re-entries, ladder entries and close floors, cross-checks the blocks against census (iii) and the T windows against census (i), and stages the table, the summaries and the provenance
"""nvoice_s1_4_reporter -- S1.4's DARK reporter: a D.solo span's T walk voided in the walk DP (production's tacet node,
`planner.register_script_costs_spans.tacet_nodes`), solved beside HEAD's over the S0 census population, before any src
reads it (prelude_voices.md sec 10 S1.4; the S1.4 build plan's commit R).

    .venv\\Scripts\\python.exe tools\\research\\nvoice_s1_4_reporter.py --approved <genre>:<seeds> ...
    .venv\\Scripts\\python.exe tools\\research\\nvoice_s1_4_reporter.py --topic output\\s1_4_trial --plans <genre>:<seeds>

THE POPULATION is the S0 plan census's (`data/mined/nvoice/plan_census_2v/plan_population.yaml`), each plan built by
`nvoice_plan_read.plan_read`; `--plans` narrows it for a trial (every named plan must be one of it). The P4-APPROVED
seeds are the census registration's referent (`preregistration.yaml` `referent.p4_approved`, its genre's) plus each
`--approved genre:seeds` (the heard seeds of the other genres, prelude_voices.md sec 10 P4) -- no genre is named in
code (M010). The CLI shell (the arguments, the population, the approved plans, the staging order) is the nvoice
reporters' shared one (`nvoice_reporter_shell`). The topic (default `data/mined/nvoice/s1_4_solo/`; a trial goes under
the gitignored `output/`) receives `solo_solve.yaml` ({summary: {per_plan, totals, cross_check}, rows}) and
`provenance.json`.

PER PLAN the plan layer (`nvoice_s1_4_plan`) solves HEAD's own chain three ways -- HEAD; S14, each T walk bar a
tacet node (what B3 builds); and the GAPLESS diagnostic, those bars deleted -- and joins HEAD and S14 per scripted
window of every plan with a T seat. A WALK RUN is the run of HEAD's spans before a block (a maximal run of T bars
resting one voice), taken back along the chain from the block's first T walk while each shares a voice with the span
after it, and never into an earlier block: the only spans before a block the DP's seam edge lets S14 move. It follows
the chain, so the walk either side of a mid-piece cadence (which has no span) is one run. A bar AFTER a block moves
only where the chain's next span shares the block's T voice (the T voice walking on after the solo); such a move is
outside every walk run, a hard stop, unless it lies in a later block's walk run (the plan layer's docstring). The
TOTALS name what S1.4's prediction and hard stops read: the moves per class (in_block, walk_run, outside_walk_run --
the last a hard stop), the re-seated lanes (moved, and still scripted in S14), each solve's presence faults, ladder
entries and `reentry` rows, `gapless_equal`, the tacet-to-sounding boundaries, the gather events inside a block, the
touched P4-approved plans, and per plan with a T seat the close's floor per solve (`floor_changed`, `floor_delta`)
beside its final's `floor_walk` flag -- the two that bound where the close can move.

THE CROSS-CHECKS. Against census (iii) (`plan_census_2v/solo.yaml`): the same blocks resting the same voice, HEAD's
w=0 seats inside each equal to its `seats_inside`, its `seat_before` one of HEAD's seats at the bar before, and a
tacet-to-sounding boundary after a block exactly where its `after_reason` names a span there (anything but a cadence
bar or the piece's end: the census's own after-side cause, never its `reentry_null`, which names the BEFORE side
first). Against census (i) (`plan_census_2v/seat_clearance.yaml`, as staged BEFORE S1.4 B3): per plan, HEAD's T
spun windows equal to the D.solo windows of its DP pool -- the plan's rows flagged `solo`, pooled by
`plan_census_seats.pooled` over seat source `walk_dp`, the count it staged as its `solo` block until B3 dropped the
flag and the block (a tacet walk has no window) -- which must total the census's `pooled_dp.solo.windows`. A
mismatch is PRINTED LOUDLY and staged; the tool exits 0 either way, because it is a measurement, not a gate -- the
build stops on it, not the tool.

A PRE-S1.4 INSTRUMENT: `main` asks the plan layer's `assert_not_landed` FIRST -- since B3 landed the reporter refuses
by that name ("S1.4 has landed") before it reads any census artefact, which D re-stages in the landed shape; it is
reproduced at the commit its provenance names. The draw path is ASSERTED clean (`nvoice_code_state.plan_draw_state`)
before the first plan and again, over the whole import closure, before anything is written; the table is written first
and the provenance LAST, stamping the sha256 of the registration, the population, census (iii) and census (i).
"""
from __future__ import annotations

import argparse
import datetime
import sys
import time
from pathlib import Path
from typing import Mapping, Sequence

import yaml

import census_nvoice_plans as census
import nvoice_s1_4_plan as plan_layer
import plan_census_seats as seats
import plan_census_solo as solo
from nvoice_code_state import PLAN_MEASUREMENT_ROOTS, REPO, dirty_paths, import_closure, plan_draw_state
from nvoice_plan_population_load import POPULATION_FILE, PlanKey
from nvoice_plan_read import DONE, plan_read
from nvoice_reporter_shell import MATCH, MISMATCH, approved_plans, file_sha256, plan_seeds, population, stage
from nvoice_settings import PROVENANCE_FILE

TOOL = "tools/research/nvoice_s1_4_reporter.py"
DEFAULT_TOPIC = REPO / "data" / "mined" / "nvoice" / "s1_4_solo"
CENSUS_TOPIC = census.DEFAULT_TOPIC   # the S0 plan census: the population, the P4 referent, census (i) and (iii)
ARTEFACT = "solo_solve.yaml"
SOLO_ROW_KEYS = ("genre", "seed", "blocks")                                  # the census (iii) columns read here
SOLO_BLOCK_KEYS = ("start", "end", "dropped_voice", "seats_inside", "seat_before", "after_reason")
SEAT_KEYS = ("bar", "voice", "midi")
NO_SPAN_AFTER = frozenset({solo.CADENCE, solo.OUTSIDE_PIECE})   # census (iii)'s after-side causes with no span there
WINDOW_KEYS = ("genre", "seed", "bar", "window", "class", "solo", "seat_source")   # the census (i) columns read here
BlockKey = tuple[str, int, int]                  # (genre, seed, block start)


# -- census (iii): the blocks ----------------------------------------------------------------------------------------

def census_blocks(*, rows: Sequence[Mapping[str, object]]) -> dict[BlockKey, Mapping[str, object]]:
    """Census (iii)'s blocks keyed (genre, seed, start). A plan row or a block lacking a column read here, a plan
    stated twice and a block stated twice are each refused -- the census is re-staged or this reader fixed, never a
    row skipped."""
    out: dict[BlockKey, Mapping[str, object]] = {}
    plans: set[tuple[str, int]] = set()
    for row in rows:
        assert all(key in row for key in SOLO_ROW_KEYS) and isinstance(row["blocks"], list), (
            f"S1.4 reporter: census (iii) row {dict(row)!r} lacks one of {SOLO_ROW_KEYS} or its blocks are not a list "
            f"-- not a {solo.ARTEFACT} row: re-stage the census, or fix this reader")
        plan = (str(row["genre"]), int(row["seed"]))
        assert plan not in plans, f"S1.4 reporter: census (iii) states plan {plan} twice"
        plans.add(plan)
        for block in row["blocks"]:
            before = block.get("seat_before") if isinstance(block, dict) else None
            assert isinstance(block, dict) and all(key in block for key in SOLO_BLOCK_KEYS) and (
                before is None or all(key in before for key in SEAT_KEYS)), (
                f"S1.4 reporter: census (iii) block {block!r} of {plan} lacks one of {SOLO_BLOCK_KEYS} (its seat_before "
                f"one of {SEAT_KEYS}) -- not a {solo.ARTEFACT} block")
            key = (*plan, int(block["start"]))
            assert key not in out, f"S1.4 reporter: census (iii) states the block {key} twice"
            out[key] = block
    return out


def _before_agrees(*, ours: Mapping[str, object], theirs: Mapping[str, object]) -> bool:
    """Census (iii)'s seat at the bar before (none: nothing to compare) is one HEAD scripts there."""
    before = theirs["seat_before"]
    return before is None or {key: before[key] for key in SEAT_KEYS} in ours["head_before"]


def cross_check_blocks(*, per_plan: Sequence[Mapping[str, object]],
                       census_rows: Mapping[BlockKey, Mapping[str, object]]) -> dict[str, object]:
    """The blocks against census (iii): the same blocks resting the same voice, HEAD's seats inside and before each,
    and a re-entry after a block exactly where census (iii)'s after-side cause names a span there."""
    ours = {(str(p["genre"]), int(p["seed"]), int(b["start"])): b for p in per_plan if p["stage_reached"] == DONE
            for b in p["blocks"]}
    shared = sorted(set(ours) & set(census_rows))
    shape = [list(k) for k in shared
             if (ours[k]["end"], ours[k]["voice"]) != (census_rows[k]["end"], census_rows[k]["dropped_voice"])]
    inside = [{"block": list(k), "head": ours[k]["head_seats_inside"], "census": census_rows[k]["seats_inside"]}
              for k in shared if ours[k]["head_seats_inside"] != census_rows[k]["seats_inside"]]
    before = [{"block": list(k), "head": ours[k]["head_before"], "census": census_rows[k]["seat_before"]}
              for k in shared if not _before_agrees(ours=ours[k], theirs=census_rows[k])]
    reentry = [{"block": list(k), "reenters": ours[k]["reenters"], "census_after": census_rows[k]["after_reason"]}
               for k in shared if ours[k]["reenters"] != (census_rows[k]["after_reason"] not in NO_SPAN_AFTER)]
    missing, extra = sorted(set(census_rows) - set(ours)), sorted(set(ours) - set(census_rows))
    agree = not (missing or extra or shape or inside or before or reentry)
    return {"verdict": MATCH if agree else MISMATCH, "blocks": [list(k) for k in sorted(ours)],
            "missing": [list(k) for k in missing], "extra": [list(k) for k in extra], "shape_mismatch": shape,
            "seats_inside_mismatch": inside, "seat_before_mismatch": before, "reentry_mismatch": reentry}


# -- census (i): the T windows ---------------------------------------------------------------------------------------

def census_solo_windows(*, artefact: Mapping[str, object]) -> dict[tuple[str, int], int]:
    """Census (i)'s D.solo windows per plan, as its DP pool counted them -- the rows flagged `solo`, pooled by
    `plan_census_seats.pooled` over seat source `walk_dp`: the census's `solo` block until S1.4 B3 dropped the flag
    and the block (this reader reads the census as staged before B3, the reporter's provenance) -- which must total
    the census's `pooled_dp.solo.windows`. A row lacking a column read here or a window stated twice is refused, and
    so is a census whose rows disagree with its own pool."""
    by_plan: dict[tuple[str, int], list[Mapping[str, object]]] = {}
    seen: set[tuple[str, int, int, int]] = set()
    for row in artefact["rows"]:
        assert all(key in row for key in WINDOW_KEYS), (
            f"S1.4 reporter: census (i) row {dict(row)!r} lacks one of {WINDOW_KEYS} -- not a {seats.ARTEFACT} row: "
            f"re-stage the census, or fix this reader")
        window = (str(row["genre"]), int(row["seed"]), int(row["bar"]), int(row["window"]))
        assert window not in seen, f"S1.4 reporter: census (i) states window {window} twice"
        seen.add(window)
        by_plan.setdefault(window[:2], []).append(row)
    out = {plan: int(seats.pooled([row for row in rows if row["solo"]], source=seats.WALK_DP)["windows"])
           for plan, rows in by_plan.items()}
    pool = artefact["summary"]["pooled_dp"]["solo"]["windows"]
    assert sum(out.values()) == pool, (
        f"S1.4 reporter: census (i)'s rows pool {sum(out.values())} D.solo windows plan by plan, its own "
        f"pooled_dp.solo.windows says {pool} -- the census disagrees with itself: re-stage it")
    return {plan: count for plan, count in out.items() if count}


def cross_check_windows(*, per_plan: Sequence[Mapping[str, object]],
                        census_counts: Mapping[tuple[str, int], int]) -> dict[str, object]:
    """HEAD's T spun windows per plan against census (i)'s D.solo windows per plan."""
    ours = {(str(p["genre"]), int(p["seed"])): int(p["t_spun_windows"]) for p in per_plan
            if p["stage_reached"] == DONE and p["t_spun_windows"]}
    off = [[genre, seed, ours.get((genre, seed), 0), census_counts.get((genre, seed), 0)]
           for genre, seed in sorted(set(ours) | set(census_counts))
           if ours.get((genre, seed), 0) != census_counts.get((genre, seed), 0)]
    return {"verdict": MISMATCH if off else MATCH, "t_spun_windows": sum(ours.values()),
            "census_solo_windows": sum(census_counts.values()), "mismatch": off}


# -- the totals ------------------------------------------------------------------------------------------------------

def _plan_key(*, p: Mapping[str, object]) -> list[object]:
    return [p["genre"], p["seed"]]


def _window_key(*, r: Mapping[str, object]) -> list[object]:
    return [r["genre"], r["seed"], r["voice"], r["bar"], r["window"]]


def totals(*, per_plan: Sequence[Mapping[str, object]], rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """What S1.4's prediction and hard stops read, over the population."""
    done = [p for p in per_plan if p["stage_reached"] == DONE]
    t_plans = [p for p in done if p["blocks"]]
    touched = sorted({(str(r["genre"]), int(r["seed"])) for r in rows if r["moved"]})
    approved = {(str(p["genre"]), int(p["seed"])) for p in done if p["p4_approved"]}
    return {"plans": len(per_plan), "solved": len(done),
            "head_refused": [_plan_key(p=p) for p in per_plan if p["stage_reached"] != DONE],
            "t_plans": [_plan_key(p=p) for p in t_plans],
            **{column: sum(int(p[column]) for p in done) for column in ("t_windows", "t_windows_w0", "t_spun_windows")},
            "moved": {cls: [_window_key(r=r) for r in rows if r["class"] == cls] for cls in plan_layer.MOVE_CLASSES},
            "reseated": [_window_key(r=r) for r in rows if r["reseated"]],
            "presence_faults": {name: sum(len(p["presence_faults"][name]) for p in done) for name in plan_layer.SOLVES},
            "gapless_equal": sum(1 for p in done if p["gapless_equal"]),
            "ladder_entries": {name: [_plan_key(p=p) for p in done if p["ladder_entry"][name]]
                               for name in plan_layer.SOLVES},
            "reentry": {name: [[*_plan_key(p=p), row] for p in done for row in p["reentry"][name]]
                        for name in plan_layer.SOLVES},
            "tacet_to_sounding": [[*_plan_key(p=p), b["bar"], b["voices"]] for p in done
                                  for b in p["tacet_to_sounding"]],
            "gather_in_block": [[*_plan_key(p=p), p["gather_bar"]] for p in done if p["gather_in_block"]],
            "plans_touched": [list(k) for k in touched],
            "p4_approved_touched": [list(k) for k in touched if k in approved],
            "floor_changed": [_plan_key(p=p) for p in done if p["floor_changed"]],
            "floors": [{"genre": p["genre"], "seed": p["seed"], **p["body_floor"], "floor_delta": p["floor_delta"],
                        "final_floor_walk": p["final_floor_walk"]} for p in t_plans]}


# -- staging ---------------------------------------------------------------------------------------------------------

def provenance(*, topic: Path, keys: Sequence[PlanKey], approved: set[tuple[str, int]],
               registration_sha256: str) -> dict[str, object]:
    """The run's record, its draw path ASSERTED clean over the whole import closure; nothing written."""
    state = plan_draw_state(out_dir=topic)
    return {"tool": TOOL, "run_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "plans": [list(key) for key in keys], "p4_approved": sorted([list(a) for a in approved]),
            "census": {"topic": CENSUS_TOPIC.relative_to(REPO).as_posix(), "registration_sha256": registration_sha256,
                       "population_sha256": file_sha256(path=CENSUS_TOPIC / POPULATION_FILE),
                       "solo_sha256": file_sha256(path=CENSUS_TOPIC / solo.ARTEFACT),
                       "seat_clearance_sha256": file_sha256(path=CENSUS_TOPIC / seats.ARTEFACT)},
            "code": state,
            "dirty_measurement_files": sorted(set(dirty_paths(roots=PLAN_MEASUREMENT_ROOTS)) & set(import_closure())),
            "artefacts": [ARTEFACT, PROVENANCE_FILE]}


def _loud(*, name: str, check: Mapping[str, object], fields: Sequence[str]) -> None:
    if check["verdict"] == MATCH:
        print(f"CROSS-CHECK against {name}: {MATCH}")
        return
    print("!" * 100 + f"\n!!! CROSS-CHECK AGAINST {name.upper()}: MISMATCH -- S1.4's prediction is FALSIFIED here:")
    for key in fields:
        print(f"!!!   {key}: {check[key]}")
    print("!" * 100)


def report(*, per_plan: Sequence[Mapping[str, object]], total: Mapping[str, object],
           check: Mapping[str, Mapping[str, object]]) -> None:
    for p in (p for p in per_plan if p["stage_reached"] == DONE and p["blocks"]):
        blocks = [f"b{b['start']}-{b['end']} v{b['voice']} run {b['walk_run_bars']}" for b in p["blocks"]]
        print(f"{p['genre']:>16} {p['seed']:>4} {p['key'] or '':>3}{' P4' if p['p4_approved'] else '   '}  {blocks}  "
              f"moved {p['moved']} reseated {p['reseated']}  presence "
              f"{ {n: len(f) for n, f in p['presence_faults'].items()} }  gapless_equal {p['gapless_equal']}  "
              f"reentry {p['reentry'][plan_layer.S14]}  floor {p['body_floor'][plan_layer.HEAD]}->"
              f"{p['body_floor'][plan_layer.S14]} floor_walk {p['final_floor_walk']}")
    print(f"plans {total['plans']} solved {total['solved']} head_refused {total['head_refused']}  T plans "
          f"{total['t_plans']}  T windows {total['t_windows']} (w0 {total['t_windows_w0']}, spun "
          f"{total['t_spun_windows']})")
    print(f"moved { {cls: len(w) for cls, w in total['moved'].items()} }  reseated {len(total['reseated'])}  "
          f"presence {total['presence_faults']}  gapless_equal {total['gapless_equal']}/{total['solved']}")
    print(f"ladder_entries {total['ladder_entries']}  reentry {total['reentry']}  tacet_to_sounding "
          f"{total['tacet_to_sounding']}  p4_approved_touched {total['p4_approved_touched']}  floor_changed "
          f"{total['floor_changed']}")
    _loud(name="census (iii)", check=check["census_iii"], fields=(
        "missing", "extra", "shape_mismatch", "seats_inside_mismatch", "seat_before_mismatch", "reentry_mismatch"))
    _loud(name="census (i)", check=check["census_i"], fields=("t_spun_windows", "census_solo_windows", "mismatch"))


def main(*, argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="S1.4's dark reporter (prelude_voices.md sec 10 S1.4).")
    ap.add_argument("--approved", type=plan_seeds, action="append", default=[],
                    help="genre:seeds heard and approved at P4, beyond the census registration's referent")
    ap.add_argument("--plans", type=plan_seeds, action="append", default=[],
                    help="genre:seeds -- measure only these census plans (a trial); default the whole population")
    ap.add_argument("--topic", type=Path, default=DEFAULT_TOPIC, help="the folder the artefacts are written to")
    args = ap.parse_args(argv)
    plan_layer.assert_not_landed()   # by its own name, before a census artefact D re-stages in the landed shape
    topic = args.topic.resolve()
    plan_draw_state(out_dir=topic)   # a dirty draw path refuses before a single plan is built
    reg, keys = census.registration(topic=CENSUS_TOPIC), population(census_topic=CENSUS_TOPIC, filters=args.plans)
    approved = approved_plans(census_topic=CENSUS_TOPIC, referent_genre=reg.referent_genre, referent=reg.p4_approved,
                              extra=args.approved)
    blocks = census_blocks(rows=yaml.safe_load((CENSUS_TOPIC / solo.ARTEFACT).read_text(encoding="utf-8"))["rows"])
    windows = census_solo_windows(artefact=yaml.safe_load((CENSUS_TOPIC / seats.ARTEFACT).read_text(encoding="utf-8")))
    started, per_plan, rows = time.perf_counter(), [], []
    for genre, seed, home_key in keys:
        summary, got = plan_layer.measure_plan(read=plan_read(genre=genre, seed=seed, home_key=home_key),
                                               approved=(genre, seed) in approved)
        per_plan.append(summary)
        rows.extend(got)
        print(f"[{len(per_plan)}/{len(keys)}] {genre} {seed}: {summary['stage_reached']}", flush=True)
    measured = {(genre, seed) for genre, seed, _key in keys}
    check = {"census_iii": cross_check_blocks(per_plan=per_plan, census_rows={
                 k: b for k, b in blocks.items() if k[:2] in measured}),
             "census_i": cross_check_windows(per_plan=per_plan, census_counts={
                 k: n for k, n in windows.items() if k in measured})}
    total = totals(per_plan=per_plan, rows=rows)
    record = provenance(topic=topic, keys=keys, approved=approved, registration_sha256=reg.sha256)
    stage(topic=topic, name=ARTEFACT, artefact={"summary": {"per_plan": per_plan, "totals": total, "cross_check": check},
                                                "rows": rows}, record=record)
    report(per_plan=per_plan, total=total, check=check)
    print(f"elapsed {time.perf_counter() - started:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(argv=sys.argv[1:]))
