"""Measure what the promoted device WALK yields: how many panels, how long, how much ground.

    python tools/research/mine_walk_panels.py --slice <name> --target-bars 30,40,45,50 --seeds 1000-1049

Writes `data/mined/<slice>/walk_panels.yaml`. This is the one measurement of this campaign
that reads no corpus: it is a property of the PROMOTED grammar under
`data/grammars/device_schedule/` and of the walk that draws from it, and it exists so W1's
prediction -- "one ground block with two or three panels cut into it" -- is DERIVED from the
engine rather than asserted about it.

The seeds are COMPOSE seeds: the walk is driven from `seed + SCHEDULE_RNG_SALT`, the same
stream `plan_devices` draws, so a row here names a piece that could be composed. Two things
`plan_devices` does are deliberately NOT done: `forbid_start` (which bars an opening the
composer cannot support, a composition constraint rather than a property of the grammar) and
the pre-cadence gather deployment (a later, prelude-scoped edit of the chain). Both are named
in the artefact so the difference is not silent.

A PANEL is any device other than the ground (`D.trade`) and the terminal `D.close`; the
GROUND RESIDUAL is the target minus the panels' own spans -- how many bars the walk leaves
for the ground to fill.

A010: argv is read out here through `analysis.io.tool_args`; no `__main__` guard under
`src/` (check_a010). `--slice`, `--target-bars` and `--seeds` are REQUIRED (L021). The out
path is DERIVED from `analysis.io.paths.mined_dir`, never taken from argv.
"""
import os
import random
import sys
from collections import Counter
from pathlib import Path

import yaml

from analysis.io.corpus_provenance import from_json
from analysis.io.mined_report import render_flow, render_head, render_mapping
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag
from composition_model.device_schedule_geometry import (GRAMMARS_DIR, SCHEDULE_RNG_SALT,
                                                        grammar_for, recipes)
from device_schedule.device_schedule_walk import walk_schedule

_OUT_NAME: str = "walk_panels.yaml"
_USAGE: str = ("python tools/research/mine_walk_panels.py --slice <name> --target-bars 30,40,45,50 "
               "--seeds 1000-1049")
# The ground and the terminal cadence are not panels: one is what a panel is cut into, the
# other is the walk's terminator.
_NOT_A_PANEL: frozenset[str] = frozenset({"D.trade", "D.close"})
# The device class the corpus's own "about two panels per invention" counts: the
# grammar states a sequence as a multi-bar RUN, where D.imitate and D.solo are
# per-bar points. Both counts are reported so a prediction names which it meant.
_SEQUENCE_PREFIX: str = "D.sequence"


def _ints(text: str, *, flag: str) -> tuple[int, ...]:
    """A comma-separated list of positive ints, or a `lo-hi` inclusive range."""
    if "-" in text:
        lo, _, hi = text.partition("-")
        assert lo.isdigit() and hi.isdigit() and int(lo) <= int(hi), (
            f"{flag} range {text!r} must be `lo-hi` with lo <= hi; usage: {_USAGE}")
        return tuple(range(int(lo), int(hi) + 1))
    parts = [part for part in text.split(",") if part]
    assert parts and all(part.isdigit() and int(part) > 0 for part in parts), (
        f"{flag} {text!r} must be positive integers, comma separated; usage: {_USAGE}")
    return tuple(int(part) for part in parts)


def _grammar_stamp(slice_name: str):
    """The promoted grammar's own corpus stamp -- `ScheduleGrammar` does not carry one."""
    path = GRAMMARS_DIR / f"{slice_name}.yaml"
    assert path.is_file(), (
        f"no promoted grammar at {path}; a walk can only be measured for a slice whose "
        f"grammar has been promoted (that promotion is an operator ruling, not a step here)")
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    return from_json(doc["meta"]["corpus"], source=str(path))


def _walk(grammar, *, seed: int, target: int) -> list[str]:
    """One seed's device chain at one length target, from the compose stream."""
    return walk_schedule(
        grammar, rng=random.Random(seed + SCHEDULE_RNG_SALT), target_bars=target,
        bars_of=lambda device: grammar.bars_of(device, base=recipes().span_bars(device)))


def mine(*, slice_name: str, targets: tuple[int, ...], seeds: tuple[int, ...]) -> dict:
    """Walk the promoted grammar once per (target, seed) and count what came out."""
    grammar = grammar_for(schedule_type=slice_name)
    per_target: dict[int, dict] = {}
    for target in targets:
        paths: Counter = Counter()
        panels: Counter = Counter()
        sequences: Counter = Counter()
        devices: Counter = Counter()
        spans: Counter = Counter()
        residuals: Counter = Counter()
        for seed in seeds:
            chain = _walk(grammar, seed=seed, target=target)
            walked = [device for device in chain if device not in _NOT_A_PANEL]
            used = sum(grammar.bars_of(device, base=recipes().span_bars(device))
                       for device in walked)
            paths[" ".join(chain)] += 1
            panels[len(walked)] += 1
            sequences[sum(1 for d in walked if d.startswith(_SEQUENCE_PREFIX))] += 1
            devices.update(walked)
            spans.update(grammar.bars_of(device, base=recipes().span_bars(device))
                         for device in walked)
            residuals[target - used] += 1
        per_target[target] = {
            "walks": len(seeds), "distinct_paths": len(paths),
            "panels_per_walk": {n: panels[n] for n in sorted(panels)},
            "sequence_panels_per_walk": {n: sequences[n] for n in sorted(sequences)},
            "panels_by_device": dict(devices.most_common()),
            "panel_spans": {n: spans[n] for n in sorted(spans)},
            "ground_residual_bars": {n: residuals[n] for n in sorted(residuals)},
            "commonest_paths": [[path, count] for path, count in paths.most_common(3)]}
    return {"stamp": _grammar_stamp(slice_name), "per_target": per_target,
            "slice_name": slice_name, "targets": list(targets),
            "seeds": [seeds[0], seeds[-1]], "n_seeds": len(seeds)}


def render(*, result: dict) -> str:
    """The whole YAML document (hand-rolled; never yaml.dump)."""
    lines = render_head(
        rel_path=f"data/mined/{result['slice_name']}/{_OUT_NAME}",
        purpose=[
            "What the PROMOTED device walk yields per length target: how many panels a walk",
            "cuts into the ground, how long they are, and how many bars are left for the",
            "ground. A property of the grammar and the walk, NOT of the corpus -- the stamp",
            "below is the grammar's own, carried from its meta.corpus block.",
            "A panel is any device other than D.trade (the ground) and D.close.",
        ],
        regenerate=(f"python tools/research/mine_walk_panels.py --slice {result['slice_name']} "
                    f"--target-bars {','.join(str(n) for n in result['targets'])} "
                    f"--seeds {result['seeds'][0]}-{result['seeds'][1]}"),
        stamp=result["stamp"],
        population={"slice": result["slice_name"], "targets": result["targets"],
                    "seeds": result["seeds"], "walks_per_target": result["n_seeds"]},
        caveats=[
            "The walk here omits two things plan_devices does: forbid_start (a composition "
            "constraint on the OPENING, not a property of the grammar) and the pre-cadence "
            "gather deployment (a later, prelude-scoped edit of the chain). A composed "
            "piece's chain can therefore differ from the row here for the same seed.",
            "A device's span is the slice grammar's own mined span where it has one and the "
            "shared authored base recipe otherwise, exactly as span_bars_of resolves it.",
            "`panels_per_walk` counts EVERY non-ground device, including the per-bar "
            "points D.imitate and D.solo. `sequence_panels_per_walk` counts only the "
            "multi-bar sequence class -- the one the corpus's own `about two panels per "
            "invention` refers to. A prediction must name which of the two it means.",
            "A negative ground residual means the walk's panels already overrun the target: "
            "the length walk stops when it has drawn enough, so overshoot is reported, not "
            "trimmed.",
        ])
    for target, data in result["per_target"].items():
        lines += [f"target_bars_{target}:"]
        lines += render_mapping(
            {key: data[key] for key in
             ("walks", "distinct_paths", "panels_per_walk",
              "sequence_panels_per_walk", "panels_by_device", "panel_spans",
              "ground_residual_bars")}, indent=2)
        lines += ["  commonest_paths:"]
        lines += [f"    - {render_flow(row)}" for row in data["commonest_paths"]]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    slice_name = required_flag(argv, "--slice", usage=_USAGE)
    targets = _ints(required_flag(argv, "--target-bars", usage=_USAGE), flag="--target-bars")
    seeds = _ints(required_flag(argv, "--seeds", usage=_USAGE), flag="--seeds")
    result = mine(slice_name=slice_name, targets=targets, seeds=seeds)
    out = os.path.join(mined_dir(slice_name), _OUT_NAME)
    with open(out, "w", encoding="ascii", newline="\n") as handle:
        handle.write(render(result=result))
    print(f"{out}: {len(targets)} targets x {len(seeds)} seeds")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
