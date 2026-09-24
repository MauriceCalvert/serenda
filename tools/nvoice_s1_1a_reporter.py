# lawcheck: M008 analysis tool -- S1.1a's dark reporter CLI: per seed it builds the legacy and the overlay plan, composes both pieces in process, joins the plan layer's per-bar seats to the render layer's per-bar notes, and stages the table, the per-seed and total summaries and the provenance
"""nvoice_s1_1a_reporter -- S1.1a's DARK reporter: prelude_arch's legacy seats beside its seats on the register
plan, per bar, planned AND rendered, before any src change (prelude_voices.md sec 10 S1.1a; S1.1a build plan,
"Commit R" step 4).

    .venv\\Scripts\\python.exe tools\\nvoice_s1_1a_reporter.py --genre <arch genre> --slice <slice>
    .venv\\Scripts\\python.exe tools\\nvoice_s1_1a_reporter.py --genre <arch genre> --slice <slice> --seeds 1000,1007 --topic output\\s1_1a_trial

`--genre` and `--slice` are required (M010: no genre literal in code): S1.1a is `--genre prelude_arch --slice
preludes`. The seeds default to the S0 plan census's population of that genre at its seed-drawn keys
(`data/mined/nvoice/plan_census_2v/plan_population.yaml`); `--audition` names the audition subset each total is
also reported over. The topic (default `data/mined/nvoice/s1_1a_arch/`; a trial goes under the gitignored
`output/`) receives `arch_register_plan.yaml` ({summary, rows}) and `provenance.json`.

PER SEED (`measure_seed`): the LEGACY plan and the OVERLAY plan (`nvoice_plan_read.plan_read`, the slice overlaid as
if the genre YAML carried it), refused where the legacy brief already declares a slice ("S1.1a has landed") or the
overlay brief lacks it (`nvoice_s1_1a_plan.preconditions`). The plan layer (`nvoice_s1_1a_plan`) measures the gate,
the ladder and the entry violations dark, and every body bar's seats; the render layer (`nvoice_s1_1a_render`)
composes A (the legacy brief) and B (the overlay brief) and adds each bar's changed notes. A seed whose overlay plan
refuses is not rendered (B would refuse at the same line) and has no bar rows. The per-seed summary adds the plan's
and the render's counts (`seed_counts`); the totals list the refused, ladder, render-refused and changed seeds, each
again over the audition subset (`totals`). The H-stops of the build plan are READ off these, never decided here.

The draw path is ASSERTED clean (`nvoice_code_state.plan_draw_state`) before the first plan and again, over the
whole import closure, before anything is written; the table is written first and the provenance LAST.

A PRE-S1.1a INSTRUMENT. Since S1.1a landed (the arch genre declares the slice, and src deleted the plan-less seat,
the peer's window-None rank and the frameless staff homes that the legacy columns read) it refuses at its own
preconditions on every seed ("S1.1a has landed"), by design. Its staged artefact is reproduced at the commit its
provenance names.
"""
from __future__ import annotations

import argparse
import datetime
import sys
import time
from pathlib import Path
from typing import Callable, Mapping, Sequence

import yaml

import nvoice_s1_1a_plan as plan_layer
import nvoice_s1_1a_render as render_layer
from nvoice_code_state import (PLAN_MEASUREMENT_ROOTS, REPO, dirty_paths, import_closure, plan_draw_state,
                               write_plan_provenance)
from nvoice_plan_population_load import load_plan_population
from nvoice_plan_read import DONE, brief_dict, plan_read, tally
from nvoice_settings import PROVENANCE_FILE

TOOL = "tools/nvoice_s1_1a_reporter.py"
DEFAULT_TOPIC = REPO / "data" / "mined" / "nvoice" / "s1_1a_arch"
CENSUS_TOPIC = REPO / "data" / "mined" / "nvoice" / "plan_census_2v"   # the S0 plan census: the seed population
ARTEFACT = "arch_register_plan.yaml"
SLICE_KEY = "register_slice"   # the brief key the overlay sets
AUDITION: tuple[int, ...] = (1000, 1004, 1007, 1021)   # the S1.1a build plan's audition seeds (commit R, step 4)


def population_seeds(genre: str) -> tuple[int, ...]:
    """The census population's seeds of `genre` at their seed-drawn keys."""
    seeds = tuple(seed for name, seed, home_key in load_plan_population(CENSUS_TOPIC)
                  if name == genre and home_key is None)
    assert seeds, (f"S1.1a reporter: the plan census population {CENSUS_TOPIC} builds no seed-drawn {genre!r} plan; "
                   f"name the seeds with --seeds")
    return seeds


def measure_seed(*, genre: str, seed: int, slice_name: str) -> tuple[dict[str, object], list[dict[str, object]]]:
    """One seed's summary and its bar rows (none where the overlay plan refused)."""
    overlay_keys = {SLICE_KEY: slice_name}
    legacy, overlay = plan_read(genre, seed, None), plan_read(genre, seed, None, overlay=overlay_keys)
    plan_layer.preconditions(legacy=legacy, overlay=overlay, slice_name=slice_name)
    assert legacy.brief is not None and legacy.plan is not None
    head = {"seed": seed, "key": legacy.brief.home_key, "metre": f"{legacy.brief.metre[0]}/{legacy.brief.metre[1]}"}
    body_end = legacy.plan.total_bars - legacy.plan.cadences[-1].bars
    summary = {**head, "plan": plan_layer.seed_plan(overlay, plan_layer.phase_map(home_key=legacy.brief.home_key,
                                                                                    plan=legacy.plan))}
    if overlay.stage_reached != DONE:
        return {**summary, "counts": None, "render": None}, []
    plans = plan_layer.bar_rows(legacy=legacy, overlay=overlay)
    a = render_layer.render(brief_dict(genre=genre, seed=seed, home_key=None, overlay=None))
    b = render_layer.render(brief_dict(genre=genre, seed=seed, home_key=None, overlay=overlay_keys))
    render_layer.assert_plays(a, legacy.plan, which="A")
    assert overlay.plan is not None
    render_layer.assert_plays(b, overlay.plan, which="B")
    rows = [{**head, **row, **render_layer.bar_notes(row, a, b)} for row in plans]
    return {**summary, "counts": seed_counts(rows), "render": render_layer.seed_render(a, b, body_end=body_end)}, rows


def _sum(rows: Sequence[Mapping[str, object]], column: str, keep: Callable[[Mapping[str, object]], bool]) -> int | None:
    """A note column summed over the kept rows; None when no row carries notes (a refused render)."""
    kept = [row[column] for row in rows if keep(row)]
    return None if any(value is None for value in kept) else sum(int(value) for value in kept)


def seed_counts(rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """The seed's per-bar columns counted: seats moved and why, and the notes changed per role."""
    spun = [row for row in rows if row["rendered"]]
    moved = [row for row in spun if row["seat_moved"]]
    return {"bars": len(rows), "spun_bars": len(spun), "bars_moved": len(moved),
            "move_classes": tally(row["move_class"] for row in moved),
            "census_vi_moves": sum(1 for row in spun if row["census_vi_moves"] is True),
            "walk_notes_changed": _sum(rows, "walk_notes_changed", lambda row: bool(row["rendered"])),
            "fig_notes_changed": _sum(rows, "fig_notes_changed", lambda row: bool(row["rendered"])),
            "pedal_notes_changed": _sum(rows, "notes_changed", lambda row: not row["rendered"])}


def _changed(cell: Mapping[str, object] | None, column: str) -> bool:
    return cell is not None and bool(cell.get(column))


def totals(per_seed: Sequence[Mapping[str, object]], audition: Sequence[int]) -> dict[str, object]:
    """The seeds each hard-stop question names, over all seeds and over the audition subset."""
    def seeds(keep: Callable[[Mapping[str, object]], bool]) -> list[int]:
        return [int(s["seed"]) for s in per_seed if keep(s)]
    listed = {
        "refused_seeds": seeds(lambda s: s["plan"]["stage_reached"] != DONE),
        "ladder_seeds": seeds(lambda s: bool(s["plan"]["rungs"])),
        "entry_seeds": seeds(lambda s: bool(s["plan"]["entry_violations"])),
        "render_refused_seeds": seeds(lambda s: s["render"] is not None and (
            s["render"]["a_refusal"] is not None or s["render"]["b_refusal"] is not None)),
        "fig_changed_seeds": seeds(lambda s: _changed(s["counts"], "fig_notes_changed")),
        "pedal_changed_seeds": seeds(lambda s: _changed(s["counts"], "pedal_notes_changed")),
        "close_changed_seeds": seeds(lambda s: s["render"] is not None and s["render"].get("close_identical") is False),
        "error_seeds_b": seeds(lambda s: _changed(s["render"], "e010_b")),
        "new_error_seeds": seeds(lambda s: s["render"] is not None and (s["render"]["e010_b"] or 0) > (
            s["render"]["e010_a"] or 0))}
    return {"seeds": len(per_seed), "audition_seeds": [seed for seed in audition if seed in seeds(lambda s: True)],
            **listed, "audition": {name: [seed for seed in got if seed in audition] for name, got in listed.items()}}


def provenance(topic: Path, *, genre: str, slice_name: str, seeds: Sequence[int],
               audition: Sequence[int]) -> dict[str, object]:
    """The run's record, its draw path ASSERTED clean over the whole import closure; nothing written."""
    state = plan_draw_state(topic)
    return {"tool": TOOL, "run_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "genre": genre, SLICE_KEY: slice_name, "seeds": list(seeds), "audition": list(audition), "code": state,
            "dirty_measurement_files": sorted(set(dirty_paths(PLAN_MEASUREMENT_ROOTS)) & set(import_closure())),
            "artefacts": [ARTEFACT, PROVENANCE_FILE]}


def stage(topic: Path, artefact: Mapping[str, object], record: Mapping[str, object]) -> None:
    """The old provenance first (a part-written topic never pins a HEAD to a table it did not write), the table,
    the provenance LAST."""
    topic.mkdir(parents=True, exist_ok=True)
    (topic / PROVENANCE_FILE).unlink(missing_ok=True)
    (topic / ARTEFACT).write_text(yaml.safe_dump(dict(artefact), sort_keys=False, width=120, allow_unicode=False),
                                  encoding="utf-8")
    write_plan_provenance(topic, record)


def report(per_seed: Sequence[Mapping[str, object]], total: Mapping[str, object]) -> None:
    for s in per_seed:
        p, c, r = s["plan"], s["counts"] or {}, s["render"] or {}
        print(f"{s['seed']} {s['key']:>3} {s['metre']:>4}  gate {p['gate']}  entry {p['entry_violations']} "
              f"{p['entry_phases']}  rungs {[f['rung'] for f in p['rungs']]} cleared {p['cleared_at_rung']}  "
              f"moved {c.get('bars_moved')} {c.get('move_classes')}  walk {c.get('walk_notes_changed')} "
              f"fig {c.get('fig_notes_changed')} pedal {c.get('pedal_notes_changed')}  "
              f"share {r.get('moved_note_share')}  E010 {r.get('e010_a')}/{r.get('e010_b')}  "
              f"close {r.get('close_identical')}  homes {r.get('staff_homes_rank_order')}")
    print({key: value for key, value in total.items()})


def _seeds(text: str) -> tuple[int, ...]:
    return tuple(int(part) for part in text.split(","))


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="S1.1a's dark reporter (prelude_voices.md sec 10 S1.1a).")
    ap.add_argument("--genre", required=True, help="the arch genre (S1.1a: prelude_arch)")
    ap.add_argument("--slice", required=True, dest="slice_name", help="the register slice overlaid (S1.1a: preludes)")
    ap.add_argument("--seeds", type=_seeds, default=None, help="comma-separated; default the census population's")
    ap.add_argument("--audition", type=_seeds, default=AUDITION, help="comma-separated audition seeds")
    ap.add_argument("--topic", type=Path, default=DEFAULT_TOPIC, help="the folder the artefacts are written to")
    args = ap.parse_args(argv)
    topic, seeds = args.topic.resolve(), args.seeds or population_seeds(args.genre)
    plan_draw_state(topic)   # a dirty draw path refuses before a single plan is built
    started, per_seed, rows = time.perf_counter(), [], []
    for seed in seeds:
        summary, got = measure_seed(genre=args.genre, seed=seed, slice_name=args.slice_name)
        per_seed.append(summary)
        rows.extend(got)
        print(f"[{len(per_seed)}/{len(seeds)}] {args.genre} {seed}: {summary['plan']['stage_reached']}", flush=True)
    total = totals(per_seed, args.audition)
    record = provenance(topic, genre=args.genre, slice_name=args.slice_name, seeds=seeds, audition=args.audition)
    stage(topic, {"summary": {"genre": args.genre, SLICE_KEY: args.slice_name, "per_seed": per_seed,
                              "totals": total}, "rows": rows}, record)
    report(per_seed, total)
    print(f"elapsed {time.perf_counter() - started:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
