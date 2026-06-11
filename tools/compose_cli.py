"""Compose pieces from a brief YAML.

Usage:
    python tools/compose_cli.py briefs/v1_freude_c.yaml [--seed N ...]
        [--out output/v1] [--tempo 96] [--bars N]

One piece per seed; with no --seed the brief's own seed is used.
Exit code is the total hard-fault count across the batch.
"""

import argparse
import logging
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from driver import compose  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
_logger: logging.Logger = logging.getLogger("compose_cli")


def main() -> int:
    parser = argparse.ArgumentParser(description="Serenda composition driver")
    parser.add_argument("brief", type=Path)
    parser.add_argument("--seed", type=int, action="append", default=None)
    parser.add_argument("--out", type=Path, default=Path("output") / "v1")
    parser.add_argument("--tempo", type=int, default=96)
    parser.add_argument("--bars", type=int, default=None)
    args = parser.parse_args()

    assert args.brief.exists(), f"Brief not found: {args.brief}"
    with args.brief.open(encoding="utf-8") as fh:
        brief_dict: dict = yaml.safe_load(fh)

    seeds: list[int] = args.seed if args.seed else [int(brief_dict.get("seed", 42))]
    total_faults: int = 0
    dashboard: list[str] = [
        "seed  bars  notes  errors  warns  smooth  stepw0  stepw1  "
        "mean_iv  harm_q  key_corr",
    ]
    for seed in seeds:
        piece_brief: dict = dict(brief_dict)
        piece_brief["seed"] = seed
        result = compose(
            brief_dict=piece_brief,
            output_dir=args.out,
            tempo_bpm=args.tempo,
            total_bars=args.bars,
        )
        s = result.scores
        errors: int = sum(1 for f in result.faults if f.severity == "error")
        warnings: int = len(result.faults) - errors
        by_voice: tuple[float, ...] = s.smoothness_by_voice
        stepw0: float = by_voice[0] if len(by_voice) > 0 else 0.0
        stepw1: float = by_voice[1] if len(by_voice) > 1 else 0.0
        dashboard.append(
            f"{seed:<5} {result.plan.total_bars:<5} {len(result.notes):<6} "
            f"{errors:<7} {warnings:<6} {s.smoothness:<7.3f} "
            f"{stepw0:<7.3f} {stepw1:<7.3f} "
            f"{s.mean_interval_st:<8.2f} {s.harmonic_quality:<7.3f} "
            f"{s.key_correlation:<8.3f}"
        )
        _logger.info(
            "seed %d: %d bars, %d notes, %d error(s), %d warning(s) -> %s",
            seed, result.plan.total_bars, len(result.notes),
            errors, warnings, result.note_path,
        )
        total_faults += errors
    summary: str = "\n".join(dashboard) + "\n"
    print(summary)
    if args.out is not None:
        (args.out / "batch_summary.txt").write_text(summary, encoding="ascii")
    return total_faults


if __name__ == "__main__":
    sys.exit(main())
