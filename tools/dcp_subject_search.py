"""Exhaustive search for subjects in invertible double counterpoint at the
octave, tenth OR twelfth, ideally with viable stretto (overlap >= 50%).

Criterion (OR, operator ruling 2026-07-20): a subject is kept if it is
invertible at AT LEAST ONE of the octave (8), tenth (10) or twelfth (12); the
output LABELS each with which distances it is capable of (7/9/11 in
diatonic-step form) and its stretto offsets. Every statement-clean pair
certifies at the octave by construction, so this keeps the clean subjects and
surfaces the rarer tenth/twelfth-capable ones by ranking, rather than
discarding all but the near-empty all-three set.

Per sweep unit the full kopfmotiv pool is enumerated (no top-K trim), every
continuation is walked, and every cascade-clean pair is collected, gated by
the production statement walk, then certified for DCP at 7/9/11 directly on
the realised derivative combinations. Survivors are ranked twelfth-capable
first, then tenth-capable, then breadth, then stretto, and written like
subject_writer.py: <out>/<stem>.mid / .note / .yaml / .stats.txt, plus a sweep
manifest <out>/dcp_search_results.yaml, rewritten after every unit so it is the
live, durable record (a killed run keeps every survivor found so far).

Usage (from the repo root):
    python tools/dcp_subject_search.py --key C --seeds 24 --n 10
    python tools/dcp_subject_search.py --skeletons --workers 8   # EXHAUSTIVE
    python tools/dcp_subject_search.py --skeletons --workers 8 --log-file output/dcp_sweep.log

--skeletons is the truly exhaustive sweep: a sweep seed's only generative
choice is the Phase-0 harmonic skeleton, so the mode enumerates EVERY skeleton
the brief can draw (57 for the 3-bar half-bar fugue) and runs one unit per
skeleton -- full coverage without the ~6.6x coupon-collector redundancy of a
random seed sweep. --log-file mirrors the live progress for watching
(Get-Content -Wait / tail -f); --max-units caps a sanity slice.

This module is a thin CLI facade: the orchestration lives in
subject_generator.subject_dcp_run (and subject_dcp_pool) so it is importable
and testable, and the engine imports stay behind the BLAS cap below.
"""
import argparse
import os
import sys
from pathlib import Path

# Cap BLAS threading BEFORE the engine (numpy/OpenBLAS) loads, exactly as the
# sibling parallel-seed tools do (genresamples.py, compose_run.py): an uncapped
# OpenBLAS pool spins one core-sized thread buffer per worker (cores^2 blow-up)
# and, under memory pressure, degrades the solves. setdefault so an operator
# override wins. The per-worker CP-SAT pool division is set in run_search.
_BLAS_THREAD_VARS: tuple[str, ...] = (
    "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)
for _var in _BLAS_THREAD_VARS:
    os.environ.setdefault(_var, "1")

_ROOT: Path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "src"))

from subject_generator.subject_dcp_run import run_search  # noqa: E402

_DEFAULT_OUT: Path = _ROOT / "output" / "subjects_dcp"
# Under the OR criterion octave-only survivors are plentiful; cap the ranked
# entries written out in full so the manifest stays readable (the capability
# tallies still cover every survivor). Every tenth/twelfth-capable subject, and
# the best octave-only, always make the cut.
_MANIFEST_LIST_DEFAULT: int = 500


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Exhaustive DCP 8/10/12 (OR) subject search")
    parser.add_argument("--genre", default="fugue", help="Genre preset (default: fugue)")
    parser.add_argument("--affect", default=None, help="Affect (default: genre's default)")
    parser.add_argument("--key", default="C", help="Home key, e.g. C or Am (default: C)")
    parser.add_argument("--seeds", type=int, default=24, help="Sweep seed count (default: 24)")
    parser.add_argument("--seed-base", type=int, default=0, help="First sweep seed (default: 0)")
    parser.add_argument("--n", type=int, default=20, help="Max survivors written (default: 20)")
    parser.add_argument("--tempo", type=int, default=110, help="Demo tempo BPM (default: 110)")
    parser.add_argument("--out", type=Path, default=_DEFAULT_OUT, help="Output directory")
    parser.add_argument("--workers", type=int, default=1, help="Worker processes (default: 1)")
    parser.add_argument("--log-file", type=Path, default=None,
                        help="Also mirror progress logging to this file "
                             "(watch with Get-Content -Wait / tail -f)")
    parser.add_argument("--skeletons", action="store_true",
                        help="Exhaustive mode: one unit per ENUMERATED harmonic "
                             "skeleton (the sweep's only generative axis) "
                             "instead of sampling seeds; --seeds/--seed-base ignored")
    parser.add_argument("--max-units", type=int, default=0,
                        help="Cap the units actually run (0 = all); a quick slice")
    parser.add_argument("--manifest-limit", type=int, default=_MANIFEST_LIST_DEFAULT,
                        help="Max survivors listed in full in the manifest "
                             "(0 = all); tallies always cover all")
    return parser


def main() -> None:
    args = _build_parser().parse_args()
    run_search(
        genre=args.genre, affect=args.affect, key=args.key, seeds=args.seeds,
        seed_base=args.seed_base, n=args.n, tempo=args.tempo, out=args.out,
        workers=args.workers, log_file=args.log_file, skeletons=args.skeletons,
        max_units=args.max_units, manifest_limit=args.manifest_limit,
    )


if __name__ == "__main__":
    main()
