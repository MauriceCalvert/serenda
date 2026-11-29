"""Compose subjects (or search unmetered lines), then certify them in counterpoint."""
import sys
import argparse
import time
from functools import partial
from pathlib import Path

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

cap_blas_threads()

from common.constants import SUBJECT_SWEEP_NOTE_COUNTS
from dcp.dcp_watch_supervisor import watch_frame
from machine_lock import heavy_job
from subject_generator.subject_dcp_audition_choice import DEVICE_CHOICES
from subject_generator.subject_dcp_campaign import load_frame_configs, run_campaign
from subject_generator.subject_dcp_filters import CLEAN_COUNTERPOINT, add_filters, filters_of, needs_cs
from subject_generator.subject_dcp_mapping import CANDIDATE_METRES, MAX_SUBJECT_BARS, eligible_frames
from subject_generator.subject_dcp_sweep_records import SweepPlan, open_sweep, resume_sweep

_DEFAULT_OUT: Path = Path(__file__).resolve().parents[2] / "output" / "subjectgen"
_DEFAULT_WORKERS: int = 32
_DEFAULT_SEEDS: int = 24
_DEFAULT_TEMPO: int = 110


def _parse_metre(text: str) -> tuple[int, int]:
    parts = text.split("/")
    assert len(parts) == 2 and all(p.isdigit() and int(p) > 0 for p in parts), (
        f"--metre must be N/D with positive integers, e.g. 4/4, got {text!r}")
    metre = int(parts[0]), int(parts[1])
    if metre not in CANDIDATE_METRES:
        supported = ", ".join(f"{n}/{d}" for n, d in CANDIDATE_METRES)
        raise argparse.ArgumentTypeError(f"use a sweep metre of {supported}")
    return metre


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--configs", type=Path, help="YAML frame list for a harmonic-skeleton sweep")
    parser.add_argument("--length-bars", type=int, choices=range(1, MAX_SUBJECT_BARS + 1),
                        help="Restrict Stage 2 to this many whole bars")
    parser.add_argument("--metre", type=_parse_metre,
                        help="Restrict Stage 2 to this metre (default: all eligible metres)")
    parser.add_argument("--harmonic-rhythm", choices=("bar", "half_bar"), default="bar")
    parser.add_argument("--mode", choices=("major", "minor", "both"), default="both")
    parser.add_argument("--voices", type=int, choices=(2, 3), default=2,
                        help="2 searches fresh subjects; 3 layers CS2 onto an explicit committed frame")
    parser.add_argument("--min-notes", type=int, choices=SUBJECT_SWEEP_NOTE_COUNTS,
                        default=SUBJECT_SWEEP_NOTE_COUNTS.start, help="Minimum fresh subject note count")
    parser.add_argument("--seeds", type=int, default=_DEFAULT_SEEDS)
    parser.add_argument("--seed-base", type=int, default=0)
    parser.add_argument("--tempo", type=int, default=_DEFAULT_TEMPO, help="Subject MIDI tempo in BPM")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--out", type=Path, help="Parent of new run directories (default: output/subjectgen)")
    output.add_argument("--resume", type=Path, help="Resume a run directory using its saved plan")
    parser.add_argument("--workers", type=int, default=_DEFAULT_WORKERS, help="Worker process limit (default: 32)")
    parser.add_argument("--log-file", type=Path, help="Override the run's sweep.log")
    parser.add_argument("--skeletons", action="store_true", help="Sweep each harmonic skeleton once")
    parser.add_argument("--max-units", type=int, default=0, help="Cap units per frame for a short sweep (0 = all)")
    parser.add_argument("--invertible", choices=("true", "false"), default="true",
                        help="Use constructed countersubjects when false (two voices, crotchet metres)")
    parser.add_argument("--watch-device", choices=DEVICE_CHOICES,
                        help="Device for automatic audition samples (default: general)")
    add_filters(parser)
    return parser


def _sweep_configs(args: argparse.Namespace) -> list[dict]:
    if args.configs is not None:
        assert args.invertible == "true", "set invertible on each frame in --configs"
        return load_frame_configs(args.configs)
    invertible = args.invertible == "true"
    if args.voices == 3:
        assert args.metre and args.length_bars and invertible, "layering requires an explicit invertible frame"
        frames = [(args.metre, args.length_bars)]
    else:
        frames = eligible_frames(metre=args.metre, bars=args.length_bars,
                                 harmonic_rhythm=args.harmonic_rhythm, invertible=invertible)
    assert frames, "no frame can carry an allowed duration with a strong final attack under these filters"
    return [{"metre": list(metre), "bars": bars, "mode": args.mode, "harmonic_rhythm": args.harmonic_rhythm,
             "voices": args.voices, "invertible": invertible} for metre, bars in frames]


def _open_run(args: argparse.Namespace) -> tuple[Path, SweepPlan]:
    filters = filters_of(args)
    if args.resume is not None:
        assert not filters, "resume uses the saved capability filters"
        return args.resume.resolve(), resume_sweep(args.resume)
    if needs_cs(filters) and not filters.get("cs2"):
        filters[CLEAN_COUNTERPOINT] = 1
    configs = _sweep_configs(args)
    assert not filters or all(cfg.get("voices", 2) == 2 for cfg in configs), "use --cs2 for a fresh filtered triple sweep"
    configs = [{**cfg, "filters": filters} if cfg.get("voices", 2) == 2 else cfg for cfg in configs]
    assert not filters.get("nooctave") or all(cfg.get("invertible", True) for cfg in configs), (
        "--nooctave is incompatible with constructed --invertible false frames")
    plan = SweepPlan(configs=configs, seeds=args.seeds, seed_base=args.seed_base,
                     skeletons=args.skeletons or args.configs is not None, max_units=args.max_units,
                     tempo=args.tempo, min_notes=args.min_notes)
    assert plan.tempo > 0 and plan.max_units >= 0 and (plan.seeds > 0 or plan.skeletons), (
        "use a positive tempo and seed count and a non-negative unit limit")
    return open_sweep(root=(args.out or _DEFAULT_OUT).resolve(), plan=plan), plan


def main() -> None:
    args = _build_parser().parse_args()
    assert args.workers > 0, "--workers must be positive"
    start = time.perf_counter()
    with heavy_job("subject sweep"):
        run, plan = _open_run(args)
        print(f"Subject sweep directory {run}", flush=True)
        run_campaign(
            configs=plan.configs, out=run, tempo=plan.tempo,
            workers=args.workers, log_file=args.log_file or run / "sweep.log", max_units=plan.max_units,
            seeds=plan.seeds, seed_base=plan.seed_base, skeletons=plan.skeletons, min_notes=plan.min_notes,
            develop_phrasing=plan.develop_phrasing,
            frame_watcher=partial(watch_frame, tempo=plan.tempo, device=args.watch_device),
        )
    print(f"Run time {time.perf_counter() - start:.1f} s")


if __name__ == "__main__":
    main()
