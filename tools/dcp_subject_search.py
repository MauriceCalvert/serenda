"""Exhaustive search for subjects in invertible double counterpoint at the
octave, tenth and twelfth, ideally with viable stretto (overlap >= 50%).

Per sweep seed the full kopfmotiv pool is enumerated (no top-K trim), every
continuation is walked, and every cascade-clean pair is collected, gated by
the production statement walk, then certified for DCP at 7/9/11 directly on
the realised derivative combinations. Survivors are ranked (stretto-bearing
first, richer stretto first) and written exactly like subject_writer.py:
<out>/<stem>.mid / .note / .yaml / .stats.txt, plus a sweep manifest
<out>/dcp_search_results.yaml listing every certified subject.

Usage (from the repo root):
    python tools/dcp_subject_search.py --key C --seeds 24 --n 10
    python tools/dcp_subject_search.py --genre fugue --affect Klage --workers 4
    python tools/dcp_subject_search.py --seeds 8 --log-file output/dcp_sweep.log
    python tools/dcp_subject_search.py --skeletons --workers 8   # EXHAUSTIVE

--skeletons is the truly exhaustive sweep: a sweep seed's only generative
choice is the Phase-0 harmonic skeleton, so the mode enumerates EVERY
skeleton the brief can draw (enumerate_harmonic_skeletons; 57 for the
3-bar half-bar fugue brief) and runs one unit per skeleton -- full coverage
with none of the ~6.6x coupon-collector redundancy a random seed sweep needs
(377 seeds to see all 57).

Progress is logged at INFO as the sweep runs: per seed the head-pool size,
a Phase-3 heartbeat every 20 heads (continuation._PROGRESS_STRIDE_KMS), every
cascade-accepted pair (the pipeline's own gate line), every DCP SURVIVOR as
it certifies, and the per-seed funnel summary. --log-file mirrors all of it
to a file you can watch (Get-Content -Wait / tail -f) while a detached or
multi-worker sweep runs.

Determinism: sweep seeds are seed_base..seed_base+seeds-1, every stage is
seed-driven, and the ranking tie-breaks on the seed -- one invocation, one
result set (A005).
"""
import argparse
import logging
import os
import sys
from collections.abc import Callable
from functools import partial
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

# Cap BLAS threading BEFORE the engine (numpy/OpenBLAS) loads, exactly as the
# sibling parallel-seed tools do (genresamples.py, compose_run.py): under
# memory pressure an uncapped OpenBLAS pool spins one core-sized thread buffer
# per worker (cores^2 blow-up) and degrades the solves. setdefault so an
# operator override wins. The SERENDA_CS_SOLVE_WORKERS division (each worker's
# CP-SAT thread pool sized to cores/workers, not the full core count -- the
# 384-thread oversubscription that OOM'd the first sweep) is set in main(),
# where --workers is known, again mirroring the siblings.
_BLAS_THREAD_VARS: tuple[str, ...] = (
    "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)
for _var in _BLAS_THREAD_VARS:
    os.environ.setdefault(_var, "1")

_ROOT: Path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "src"))

from subject_generator.subject_dcp_report import write_dcp_manifest  # noqa: E402
from subject_generator.subject_dcp_search import (  # noqa: E402
    DcpSubjectResult,
    rank_results,
    search_seed,
)
from subject_generator.subject_writer_midi import write_mid, write_note  # noqa: E402
from subject_generator.subject_writer_shared import AFFECTS_DIR, GENRES_DIR  # noqa: E402
from subject_generator.subject_writer_stats import write_stats  # noqa: E402
from subject_generator.subject_writer_yaml import write_yaml  # noqa: E402

_logger: logging.Logger = logging.getLogger("dcp_subject_search")

_DEFAULT_OUT: Path = _ROOT / "output" / "subjects_dcp"
_MANIFEST_NAME: str = "dcp_search_results.yaml"
_LOG_FORMAT: str = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def _configure_logging(*, log_file: Path | None) -> None:
    """Console INFO logging, optionally mirrored to *log_file* so a detached
    sweep can be watched live (Get-Content -Wait / tail -f)."""
    logging.basicConfig(level=logging.INFO, format=_LOG_FORMAT)
    if log_file is None:
        return
    log_file.parent.mkdir(parents=True, exist_ok=True)
    handler: logging.FileHandler = logging.FileHandler(log_file, encoding="utf-8")
    handler.setFormatter(logging.Formatter(_LOG_FORMAT))
    logging.getLogger().addHandler(handler)


def _worker_log_init(log_file: Path | None) -> None:
    """Process-pool initializer: mirror the parent's logging config so worker
    progress lines reach the console and the --log-file too. (Positional
    parameter: ProcessPoolExecutor initargs is positional by mechanism.)"""
    _configure_logging(log_file=log_file)


def _search_one(
    seed: int, skeleton: tuple[str, ...] | None = None, *,
    genre: str, affect: str | None, key: str,
) -> tuple[int, list[DcpSubjectResult]]:
    """Resolve the brief for one sweep unit and run its exhaustive search
    (process-pool task; the brief resolves inside the worker). *skeleton*
    pins the harmonic skeleton (--skeletons mode); None draws it from the
    seed. (seed/skeleton are positional: executor.map feeds them.)"""
    from brief.brief_resolver import resolve
    brief_dict: dict = {"genre": genre, "seed": seed, "home_key": key}
    if affect is not None:
        brief_dict["affect"] = affect
    brief = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief=brief_dict)
    return search_seed(
        brief=brief, seed=seed,
        harmonic_slots=list(skeleton) if skeleton is not None else None,
    )


def _enumerate_sweep_skeletons(
    *, genre: str, affect: str | None, key: str,
) -> list[tuple[str, ...]]:
    """Every harmonic skeleton the brief can draw -- the --skeletons axis."""
    from brief.brief_resolver import resolve
    from subject_generator.layer1_harmony import enumerate_harmonic_skeletons
    brief_dict: dict = {"genre": genre, "seed": 0, "home_key": key}
    if affect is not None:
        brief_dict["affect"] = affect
    brief = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief=brief_dict)
    return enumerate_harmonic_skeletons(
        brief=brief, length_bars=brief.subject_length_bars,
    )


def _set_solve_parallelism(*, workers: int) -> None:
    """Divide the cores across the worker processes so each worker's CP-SAT
    thread pool (solve_pool.SOLVE_WORKERS) sizes to cores/workers, not the
    full core count -- the fix for the 384-thread oversubscription that OOM'd
    the first sweep. Set in the PARENT before the pool spawns so every
    (spawned) child inherits it at import (mirrors compose_run/genresamples)."""
    cores: int = os.cpu_count() or 1
    os.environ["SERENDA_CS_SOLVE_WORKERS"] = str(max(1, cores // max(1, workers)))


_UnitResult = tuple[int, list[DcpSubjectResult]]


def _run_sweep(
    *, seeds: list[int], skeleton_args: list[tuple[str, ...] | None],
    task: Callable[..., _UnitResult], workers: int, log_file: Path | None,
) -> list[_UnitResult]:
    """Run every unit on a process pool with PER-UNIT fault isolation: a
    worker that dies (e.g. an OOM `bad_alloc` from CP-SAT) is recorded as an
    empty unit (0 collected, no survivors) via future.exception() -- L001
    forbids try/except, and this is the canonical isolation the sibling tools
    use -- so one crash never discards the units that already finished."""
    per_unit: list[_UnitResult] = []
    with ProcessPoolExecutor(
        max_workers=max(1, workers),
        initializer=_worker_log_init, initargs=(log_file,),
    ) as pool:
        futures = [
            (s, pool.submit(task, s, sk)) for s, sk in zip(seeds, skeleton_args)
        ]
        for unit_seed, future in futures:
            failure: BaseException | None = future.exception()
            if failure is not None:
                _logger.error("unit %d FAILED (%s: %s); continuing",
                              unit_seed, type(failure).__name__, failure)
                per_unit.append((0, []))
                continue
            per_unit.append(future.result())
    return per_unit


def _write_survivor(
    *, result: DcpSubjectResult, stem: str, out: Path, tempo: int,
) -> None:
    """The subject_writer output family for one survivor."""
    write_mid(pair=result.pair, brief=result.brief,
              path=out / f"{stem}.mid", tempo_bpm=tempo)
    write_note(pair=result.pair, brief=result.brief, path=out / f"{stem}.note")
    assert result.pair.cell_tables is not None, (
        "cascade output always carries cell tables; a pair without them "
        "did not come from _try_candidate"
    )
    write_yaml(pair=result.pair, brief=result.brief,
               tables=result.pair.cell_tables, path=out / f"{stem}.yaml")
    write_stats(pair=result.pair, brief=result.brief,
                tables=result.pair.cell_tables, path=out / f"{stem}.stats.txt")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Exhaustive DCP 8/10/12 subject search")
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
                        help="Also mirror progress logging to this file (watch "
                             "with Get-Content -Wait / tail -f)")
    parser.add_argument("--skeletons", action="store_true",
                        help="Exhaustive mode: run one unit per ENUMERATED "
                             "harmonic skeleton (the seed sweep's only "
                             "generative axis) instead of sampling seeds; "
                             "--seeds/--seed-base are ignored")
    parser.add_argument("--max-units", type=int, default=0,
                        help="Cap the number of sweep units actually run (0 = "
                             "all). A quick sanity slice before the full sweep")
    args = parser.parse_args()
    _configure_logging(log_file=args.log_file)

    if args.skeletons:
        skeleton_args: list[tuple[str, ...] | None] = list(
            _enumerate_sweep_skeletons(
                genre=args.genre, affect=args.affect, key=args.key,
            )
        )
        seeds: list[int] = list(range(len(skeleton_args)))
        _logger.info(
            "skeleton mode: %d distinct harmonic skeletons enumerated",
            len(skeleton_args),
        )
    else:
        seeds = list(range(args.seed_base, args.seed_base + args.seeds))
        skeleton_args = [None] * len(seeds)
    if args.max_units > 0:
        seeds = seeds[:args.max_units]
        skeleton_args = skeleton_args[:args.max_units]
        _logger.info("capped to the first %d unit(s)", len(seeds))
    # Size each worker's CP-SAT thread pool to cores/workers BEFORE the pool
    # spawns (the OOM fix), then run with per-unit fault isolation.
    _set_solve_parallelism(workers=args.workers)
    task = partial(_search_one, genre=args.genre, affect=args.affect, key=args.key)
    per_seed: list[tuple[int, list[DcpSubjectResult]]] = _run_sweep(
        seeds=seeds, skeleton_args=skeleton_args, task=task,
        workers=args.workers, log_file=args.log_file,
    )

    pairs_collected: int = sum(n for n, _ in per_seed)
    ranked: list[DcpSubjectResult] = rank_results(
        results=[r for _, results in per_seed for r in results],
    )
    args.out.mkdir(parents=True, exist_ok=True)
    stems: list[str] = []
    for i, result in enumerate(ranked):
        if i >= args.n:
            stems.append("")
            continue
        stem: str = f"dcp_{result.pair.home_key}_{result.seed}_{i:02d}"
        _write_survivor(result=result, stem=stem, out=args.out, tempo=args.tempo)
        stems.append(stem)
    write_dcp_manifest(
        results=ranked, stems=stems, seeds=seeds,
        pairs_collected=pairs_collected, path=args.out / _MANIFEST_NAME,
        skeletons_enumerated=len(skeleton_args) if args.skeletons else None,
    )
    _logger.info(
        "%d pairs collected, %d DCP-certified (%d with stretto), %d written to %s",
        pairs_collected, len(ranked),
        sum(1 for r in ranked if r.stretto_offsets), min(args.n, len(ranked)),
        args.out,
    )


if __name__ == "__main__":
    main()
