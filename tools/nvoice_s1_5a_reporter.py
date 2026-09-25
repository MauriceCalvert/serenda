"""nvoice_s1_5a_reporter -- S1.5a's DARK reporter: every spun-path plan of the S0 census population composed with the
N-voice companion thread off (A, production) and on (B, what S1.5a's commit B wires), before any production code
threads it (prelude_voices.md sec 10 S1.5a; the S1.5a build plan, "Commit R" step 12 and "Commit R-data").

    .venv\\Scripts\\python.exe tools\\nvoice_s1_5a_reporter.py --approved <genre>:<seeds> ...
        --folder <name>=<genre>:<seeds> ...
    .venv\\Scripts\\python.exe tools\\nvoice_s1_5a_reporter.py --topic output\\s1_5a_trial --plans <genre>:<seeds>

THE POPULATION is the S0 plan census's (`data/mined/nvoice/plan_census_2v/plan_population.yaml`), narrowed to the
genres of the Forms that render through the shared span loop -- a model requiring a texture preset -- and read off
their files, so no genre is named in code (M010); `--plans` narrows it further for a trial. The P4-APPROVED plans are
the census registration's referent plus each `--approved genre:seeds`, marked per plan. The CLI shell (the
arguments, the population, the approved plans, the staging order) is the nvoice reporters' shared one
(`nvoice_reporter_shell`). Per plan the render layer (`nvoice_s1_5a_render`) composes A and B in process and the rows
layer (`nvoice_s1_5a_rows`) reads them into its tables and R-data's stops.

THE CROSS-CHECK: the starts B took a decision other than NONE at must EQUAL census (vii)'s S1.5a candidates
(`plan_census_2v/s1_5_candidates.yaml`) on the measured plans, less the solo starts (a D.solo span's principal is T
and threads nothing, S1.4) -- a set equality, never a count. A mismatch is PRINTED LOUDLY and staged; so is every
stop. The tool exits 0 either way: it is a measurement, not a gate -- the build stops on it, not the tool. Two
checks are the INSTRUMENT's own and are ASSERTED instead, aborting the run before anything is staged: the body
equality (R-data's stop 3, the render layer's) and the plan identity (the rows layer's). A failure means the rows
would describe a piece the compose did not play, so the fix is the tool, and R-data re-runs.

THE ARTEFACTS, under the topic (default `data/mined/nvoice/s1_5a_companion/`; a trial goes under the gitignored
`output/`): `s1_5a_companion.yaml` ({summary: {totals, cross_check}, per_plan}); per confirming-compose folder named
by `--folder name=genre:seeds` (the folders the stage's confirming compose writes), `<name>.listed.yaml` -- the
`nvoice_note_delta` listed set (`note_delta_listed` v1) of the folder's moved pieces, keyed by the stem their files
are named by (`driver_pipeline.output_stem`), and validated by `load_listed` once written -- and beside it
`<name>.predicted.yaml`, each moved piece's per-cell changed count and `.trace` delta per line prefix; and
`provenance.json`, written LAST, stamping the sha256 of the registration, the population and census (vii).

A PRE-S1.5a-B INSTRUMENT: `main` asks `assert_not_landed` FIRST -- once B deletes `render_spans`' `thread_companions`
gate there is no unthreaded production left to compare against, and the reporter refuses by that name; it is
reproduced at the commit its provenance names. The draw path is ASSERTED clean (`nvoice_code_state.plan_draw_state`)
before the first plan and again before anything is written.
"""
from __future__ import annotations

import argparse
import datetime
import inspect
import re
import sys
import time
from pathlib import Path
from typing import Mapping, Sequence

import yaml

import census_nvoice_plans as census
import nvoice_s1_5a_render as render_layer
import nvoice_s1_5a_rows as rows_layer
import plan_census_candidates as candidates
from common.testing.spun_plans import genres_on, spun_path_forms
from composition_model import MODELS
from composition_model.base import CompositionModel
from nvoice_code_state import PLAN_MEASUREMENT_ROOTS, REPO, dirty_paths, import_closure, plan_draw_state
from nvoice_note_delta import LISTED_SCHEMA, LISTED_VERSION, load_listed
from nvoice_plan_population_load import POPULATION_FILE, PlanKey
from nvoice_plan_read import brief_dict, tally
from nvoice_reporter_shell import approved_plans, file_sha256, plan_seeds, population, stage
from nvoice_settings import PROVENANCE_FILE
from realizer.companion_state import NONE
from realizer.span_render_loop import render_spans

TOOL = "tools/nvoice_s1_5a_reporter.py"
DEFAULT_TOPIC = REPO / "data" / "mined" / "nvoice" / "s1_5a_companion"
CENSUS_TOPIC = census.DEFAULT_TOPIC   # the S0 plan census: the population, the P4 referent, census (vii)
ARTEFACT, LISTED, PREDICTED = "s1_5a_companion.yaml", ".listed.yaml", ".predicted.yaml"
MATCH, MISMATCH = "match", "mismatch"
CENSUS_KEYS = ("genre", "seed", "bar")   # the census (vii) S1.5a columns read here
Folder = tuple[str, tuple[int, ...]]     # a confirming-compose folder's plans: (genre, seeds)
_FOLDER_NAME = re.compile("[A-Za-z0-9_-]+")   # a folder name: a plain file-name stem, nothing a path parses


def assert_not_landed() -> None:
    """S1.5a's B has landed when `render_spans` no longer takes the `thread_companions` gate: production then threads
    the companion state, and there is no unthreaded compose left to measure the move from. Checked FIRST."""
    assert "thread_companions" in inspect.signature(render_spans).parameters, (
        "S1.5a reporter: S1.5a has landed -- `render_spans` takes no `thread_companions` gate, so production threads "
        "the companion state and there is no unthreaded compose left to measure the move from. A pre-S1.5a-B "
        "instrument: reproduce its artefact at the commit its provenance names "
        "(data/mined/nvoice/s1_5a_companion/provenance.json)")


def spun_models() -> dict[str, CompositionModel]:
    """genre -> its model, for every live genre on a Form that renders through the shared span loop (a Form requiring
    a texture preset), read off the genre files -- through the spun-path plan tests' own statement of both
    (`common.testing.spun_plans`: `spun_path_forms`, `genres_on`), never restated here."""
    return {genre: MODELS[form] for form in spun_path_forms() for genre in genres_on(form=form)}


def folder_arg(text: str) -> tuple[str, Folder]:
    """`name=genre:seed,seed,...` read as (a confirming-compose folder's name, its plans): argparse's `type=`. The name
    becomes a file name in the topic, so it is letters, digits, `_` and `-` only: no `/` or `\\`, no drive colon (`C:x`
    joins as a drive-relative path on Windows), never `.` or `..`."""
    name, sep, plans = text.partition("=")
    assert sep and _FOLDER_NAME.fullmatch(name) is not None, (
        f"S1.5a reporter: {text!r} is not `folder=genre:seed,seed,...` with a plain folder name (letters, digits, _ "
        f"and - only: no / or \\, no drive colon, not . or ..)")
    return name, plan_seeds(text=plans)


def measure_plan(*, genre: str, seed: int, home_key: str | None, model: CompositionModel,
                 approved: bool) -> dict[str, object]:
    """One plan composed unthreaded (A) and threaded (B), read into its tables and stops."""
    request = brief_dict(genre=genre, seed=seed, home_key=home_key, overlay=None)
    a = render_layer.render(request=request, model=model)
    b = render_layer.render(request=request, model=render_layer.threaded(model=model))
    return {"genre": genre, "seed": seed, "stem": a.stem, "p4_approved": approved,
            "solo_starts": [] if a.plan is None else [f.start_bar for f in a.plan.figurations
                                                      if f.texture is not None and f.texture.runner_alone],
            **rows_layer.measure(a=a, b=b)}


def cross_check(*, per_plan: Sequence[Mapping[str, object]],
                census_rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """The starts B took a decision other than NONE at against census (vii)'s S1.5a candidates on the measured plans,
    less the solo starts. A census row lacking a column read here is refused -- re-stage the census, or fix this."""
    assert all("kind" in r and (r["kind"] != candidates.KIND_A or all(k in r for k in CENSUS_KEYS))
               for r in census_rows), f"S1.5a reporter: a census (vii) row lacks `kind` or one of {CENSUS_KEYS}"
    measured = {(p["genre"], p["seed"]) for p in per_plan}
    solo = {(p["genre"], p["seed"], bar) for p in per_plan for bar in p["solo_starts"]}
    census_set = {(str(r["genre"]), int(r["seed"]), int(r["bar"])) for r in census_rows
                  if r["kind"] == candidates.KIND_A and (str(r["genre"]), int(r["seed"])) in measured}
    ours = {(p["genre"], p["seed"], s["bar"]) for p in per_plan for s in p["spans"] if s["decision"] != NONE}
    return {"verdict": MATCH if ours == census_set - solo else MISMATCH, "starts": len(ours),
            "census": len(census_set), "solo_excluded": sorted(list(k) for k in census_set & solo),
            "missing": sorted(list(k) for k in census_set - solo - ours),
            "extra": sorted(list(k) for k in ours - (census_set - solo))}


def stage_listed(*, topic: Path, name: str, per_plan: Sequence[Mapping[str, object]], plans: Folder) -> None:
    """A confirming-compose folder's listed set -- its moved pieces' changed cells by output stem, every plan it names
    measured -- written and validated as `nvoice_note_delta` reads it (`load_listed`, which refuses a malformed one);
    then its prediction beside it: per moved piece, the per-cell changed count and the `.trace` delta per prefix."""
    wanted = {(plans[0], seed) for seed in plans[1]}
    assert wanted <= {(p["genre"], p["seed"]) for p in per_plan}, (
        f"S1.5a reporter: the folder {name} names plans {sorted(wanted)} the run did not measure -- widen --plans")
    moved = [p for p in per_plan if (p["genre"], p["seed"]) in wanted and p["cells"]]
    pieces = {p["stem"]: [[bar, voice] for bar, voice, _count in p["cells"]] for p in moved}
    path = topic / f"{name}{LISTED}"
    path.write_text(yaml.safe_dump({"schema": LISTED_SCHEMA, "version": LISTED_VERSION, "pieces": pieces},
                                   sort_keys=False, width=120), encoding="utf-8")
    assert load_listed(path=path) == {stem: {tuple(cell) for cell in cells} for stem, cells in pieces.items()}, (
        f"S1.5a reporter: {path} does not read back as the cells it was written with")
    (topic / f"{name}{PREDICTED}").write_text(yaml.safe_dump(
        {p["stem"]: {"cells": p["cells"], "trace": p["plan"]["trace"]} for p in moved}, sort_keys=False, width=120),
        encoding="utf-8")


def totals(*, per_plan: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """What R-data's section 10 entry reads, over the population."""
    done = [p for p in per_plan if rows_layer.STOP_REFUSAL not in p["stops"]]
    return {"plans": len(per_plan), "refused": [[p["genre"], p["seed"]] for p in per_plan if p not in done],
            "decisions": tally(values=[s["decision"] for p in done for s in p["spans"] if s["decision"] != NONE]),
            "moved": [[p["genre"], p["seed"], p["plan"]["notes_changed"], p["plan"]["share"]] for p in done if p["cells"]],
            "p4_approved_moved": [[p["genre"], p["seed"]] for p in done if p["cells"] and p["p4_approved"]],
            "swap_join_moves": [[p["genre"], p["seed"], s["bar"], s["swap_join"]] for p in done for s in p["spans"]
                                if any(s["swap_join"].values())],
            "leans": {side: sum(int(p["plan"][f"leans_{side}"]) for p in done) for side in ("a", "b")},
            "stops": {name: [[p["genre"], p["seed"]] for p in per_plan if name in p["stops"]]
                      for name in rows_layer.STOPS}}


def provenance(*, topic: Path, keys: Sequence[PlanKey], approved: set[tuple[str, int]],
               folders: Mapping[str, Folder], registration_sha256: str) -> dict[str, object]:
    """The run's record, its draw path ASSERTED clean over the whole import closure; nothing written."""
    return {"tool": TOOL, "run_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "plans": [list(key) for key in keys], "p4_approved": sorted([list(a) for a in approved]),
            "folders": {name: [genre, list(seeds)] for name, (genre, seeds) in folders.items()},
            "census": {"topic": CENSUS_TOPIC.relative_to(REPO).as_posix(), "registration_sha256": registration_sha256,
                       "population_sha256": file_sha256(path=CENSUS_TOPIC / POPULATION_FILE),
                       "candidates_sha256": file_sha256(path=CENSUS_TOPIC / candidates.ARTEFACT)},
            "code": plan_draw_state(out_dir=topic),
            "dirty_measurement_files": sorted(set(dirty_paths(roots=PLAN_MEASUREMENT_ROOTS)) & set(import_closure())),
            "artefacts": [ARTEFACT, *(f"{name}{suffix}" for name in folders for suffix in (LISTED, PREDICTED)),
                          PROVENANCE_FILE]}


def report(*, per_plan: Sequence[Mapping[str, object]], total: Mapping[str, object],
           check: Mapping[str, object]) -> None:
    for p in (p for p in per_plan if p["cells"] or p["stops"]):
        print(f"{p['genre']:>16} {p['seed']:>4}{' P4' if p['p4_approved'] else '   '}  moved cells {len(p['cells'])}  "
              f"notes {p['plan'].get('notes_changed')}  stops {p['stops']}")
    print(f"plans {total['plans']}  decisions {total['decisions']}  moved {len(total['moved'])}  approved moved "
          f"{total['p4_approved_moved']}  swap-join moves {len(total['swap_join_moves'])}  leans {total['leans']}")
    fired = {name: plans for name, plans in total["stops"].items() if plans}
    print(f"CROSS-CHECK against census (vii): {check['verdict']}; stops fired: {fired or 'none'}")
    if check["verdict"] != MATCH or fired:
        print("!" * 100 + f"\n!!! S1.5a R-DATA STOP -- B waits on the operator: census (vii) missing {check['missing']} "
              f"extra {check['extra']}; stops {sorted(fired)}\n" + "!" * 100)


def main(*, argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="S1.5a's dark reporter (prelude_voices.md sec 10 S1.5a).")
    ap.add_argument("--approved", type=plan_seeds, action="append", default=[],
                    help="genre:seeds heard and approved at P4, beyond the census registration's referent")
    ap.add_argument("--plans", type=plan_seeds, action="append", default=[],
                    help="genre:seeds -- measure only these census plans (a trial); default every spun-path plan")
    ap.add_argument("--folder", type=folder_arg, action="append", default=[],
                    help="name=genre:seeds -- a confirming-compose folder and its plans: stage its listed set")
    ap.add_argument("--topic", type=Path, default=DEFAULT_TOPIC, help="the folder the artefacts are written to")
    args = ap.parse_args(argv)
    assert_not_landed()   # by its own name, before any plan is composed
    topic = args.topic.resolve()
    plan_draw_state(out_dir=topic)   # a dirty draw path refuses before a single plan is composed
    reg, models = census.registration(topic=CENSUS_TOPIC), spun_models()
    keys = tuple(key for key in population(census_topic=CENSUS_TOPIC, filters=args.plans) if key[0] in models)
    approved = approved_plans(census_topic=CENSUS_TOPIC, referent_genre=reg.referent_genre, referent=reg.p4_approved,
                              extra=args.approved)
    started, per_plan = time.perf_counter(), []
    for genre, seed, home_key in keys:
        per_plan.append(measure_plan(genre=genre, seed=seed, home_key=home_key, model=models[genre],
                                     approved=(genre, seed) in approved))
        print(f"[{len(per_plan)}/{len(keys)}] {genre} {seed}: stops {per_plan[-1]['stops']}", flush=True)
    check = cross_check(per_plan=per_plan, census_rows=yaml.safe_load(
        (CENSUS_TOPIC / candidates.ARTEFACT).read_text(encoding="utf-8"))["rows"])
    folders, total = dict(args.folder), totals(per_plan=per_plan)
    record = provenance(topic=topic, keys=keys, approved=approved, folders=folders, registration_sha256=reg.sha256)
    topic.mkdir(parents=True, exist_ok=True)
    (topic / PROVENANCE_FILE).unlink(missing_ok=True)   # the shell's order: no old provenance pins a new table
    for name, plans in folders.items():
        stage_listed(topic=topic, name=name, per_plan=per_plan, plans=plans)
    stage(topic=topic, name=ARTEFACT, artefact={"summary": {"totals": total, "cross_check": check},
                                                "per_plan": per_plan}, record=record)
    report(per_plan=per_plan, total=total, check=check)
    print(f"elapsed {time.perf_counter() - started:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(argv=sys.argv[1:]))
