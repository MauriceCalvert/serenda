"""Falsifiable checks for lab_core.compose_args (the args.json record).

args.json is the ONLY artifact a FAILED compose leaves on disk -- a run
that fails writes no run.json -- so it must capture every setting needed
to reproduce the run: the brief, tempo, bar count, AND the knob
overrides. Overrides were the missing piece (a failed dense-knob run was
un-reproducible); these checks pin that they are logged and survive the
JSON round-trip.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import lab_core  # noqa: E402


def check_compose_args_logs_every_setting() -> None:
    overrides: dict[str, object] = {
        "data/rhetoric/affects/freude.yaml::notes_per_bar.0": 6,
        "data/rhetoric/affects/freude.yaml::notes_per_bar.1": 9,
    }
    args: dict = lab_core.compose_args(
        brief={"genre": "invention", "affect": "Freude", "seed": 7742,
               "tension_curve": "arch"},
        tempo_bpm=130,
        total_bars=30,
        overrides=overrides,
        run_dir=Path("output/lab/run-0001"),
        result_path=Path("output/lab/run-0001/result.json"),
    )
    for key in ("brief", "tempo_bpm", "total_bars", "overrides"):
        assert key in args, f"args.json missing setting {key!r}"
    assert args["overrides"] == overrides
    assert args["brief"]["seed"] == 7742


def check_compose_args_round_trips_through_json() -> None:
    """No setting is silently dropped by serialisation (args.json is JSON);
    a None bar count (auto) survives intact."""
    overrides: dict[str, object] = {"data/x.yaml::k.0": 6}
    args: dict = lab_core.compose_args(
        brief={"genre": "invention", "seed": 1},
        tempo_bpm=96,
        total_bars=None,
        overrides=overrides,
        run_dir=Path("d"),
        result_path=Path("r"),
    )
    restored: dict = json.loads(json.dumps(args))
    assert restored["overrides"] == overrides
    assert restored["total_bars"] is None
