"""Per-seed compose orchestration for tools/compose.py.

Split from compose.py (finding #0140, M008): the thin CLI facade keeps the
argument wall + brief builder; the compose orchestration -- the parallel seed
batch, the sequential publish path, and the suite/partita assembly path -- live
here. Behaviour-preserving: the facade imports these unchanged.

Imported by compose.py as a flat sibling: a script's own directory is sys.path[0], so
`import compose_run` needs no path setup. The engine imports below resolve from the
checkout's editable install (pyproject.toml), not from anything compose.py arranges.
"""

import argparse
import logging
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import NamedTuple

from blas_caps import cap_blas_threads
from compose_workers import batch_workers
from driver import compose
from machine_lock import heavy_job_if

_logger: logging.Logger = logging.getLogger("compose")

# The driver's exit code is a STATUS, not a measurement (finding #0287). It
# answers one question -- was every requested piece produced? -- so a shell can
# branch on it. A counterpoint fault is NOT a failure: D015 logs it and
# generation continues, so a piece carrying a parallel fifth still exits OK and
# reports the fault on the dashboard. Shared by every entry point here and in
# compose.py, so the three paths cannot drift apart again.
EXIT_OK: int = 0
EXIT_INCOMPLETE: int = 1


def _resolve_annotate(*, annotate: bool | None, publish: bool) -> bool:
    """The mode-dependent --annotate default (operator 2026-07-21), single source
    of the rule (A007). The CLI flag is tri-state (BooleanOptionalAction, default
    None): left UNSET it means ON for a plain compose (a self-describing score for
    analysis) and OFF for --publish (a clean urtext publication); an explicit
    --annotate / --no-annotate (True / False) wins in either mode."""
    if annotate is None:
        return not publish
    return annotate


class _SeedTask(NamedTuple):
    brief_dict: dict
    seed: int
    out: Path
    tempo: int | None
    bars: int | None
    humanise: str | None
    annotate: bool
    pdf: bool


class _SeedResult(NamedTuple):
    seed: int
    ok: bool
    bars: int
    notes: int
    errors: int
    warnings: int
    row: str
    note_path: Path | None
    human_mid_path: Path | None   # the performance MIDI --render voices; None without a piece
    consort: str | None
    consort_layout: str | None = None           # the resolved brief's consort --render plays it through


def batch_exit_code(results: list[_SeedResult]) -> int:
    """The batch's exit STATUS (#0287). A seed that raised produced no piece and
    is a failure; a seed carrying counterpoint errors DID produce one and is not
    (D015 logs the fault and generation continues). Named and separate so the
    rule is testable without composing a piece that happens to fault."""
    return EXIT_OK if all(r.ok for r in results) else EXIT_INCOMPLETE


def _failed_row(task: _SeedTask, exc: BaseException) -> _SeedResult:
    """The dashboard row for a seed whose compose raised. The parent builds this
    from the worker's future exception (L001: the resilience lives here, not in a
    try/except), so one infeasible seed is reported, never fatal to the batch.

    The row is one truncated line because it is a DASHBOARD cell; the full
    exception and its traceback are logged beside it, or a failed seed is
    undebuggable without re-running it under a debugger (D003: the trace must
    debug without the source). The 60-char row is the summary, never the record."""
    _logger.error(
        "seed %d raised during compose -- full exception follows", task.seed,
        exc_info=(type(exc), exc, exc.__traceback__),
    )
    text: str = str(exc)
    reason: str = text.splitlines()[0][:60] if text else type(exc).__name__
    return _SeedResult(
        seed=task.seed, ok=False, bars=0, notes=0, errors=0, warnings=0,
        row=f"{task.seed:<5} FAILED: {reason}", note_path=None,
        human_mid_path=None, consort=None,
    )


def _compose_seed(task: _SeedTask) -> _SeedResult:
    """Compose one seed and return its dashboard row + counts. Runs in a
    worker process: each seed is an independent, deterministic compose, so
    the per-seed output is identical to a sequential run. A seed that cannot be
    composed raises; the parent turns that into a failed row (via the future's
    exception), so an infeasible seed never aborts the batch."""
    piece_brief: dict = dict(task.brief_dict)
    piece_brief["seed"] = task.seed
    result = compose(
        brief_dict=piece_brief,
        output_dir=task.out,
        tempo_bpm=task.tempo,
        total_bars=task.bars,
        humanise_profile=task.humanise,
        annotate=task.annotate,
        pdf=task.pdf,
    )
    # The resolved/expanded brief beside the .note is compose's own output (driver_outputs.
    # _write_brief), written at the subject draw so even a seed the body refuses leaves one (#0377).
    assert result.brief is not None, "compose did not surface the resolved brief"
    s = result.scores
    errors: int = sum(1 for f in result.faults if f.severity == "error")
    warnings: int = len(result.faults) - errors
    by_voice: tuple[float, ...] = s.smoothness_by_voice
    stepw0: float = by_voice[0] if len(by_voice) > 0 else 0.0
    stepw1: float = by_voice[1] if len(by_voice) > 1 else 0.0
    row: str = (
        f"{task.seed:<5} {result.plan.total_bars:<5} {len(result.notes):<6} "
        f"{errors:<7} {warnings:<6} {s.smoothness:<7.3f} "
        f"{stepw0:<7.3f} {stepw1:<7.3f} "
        f"{s.mean_interval_st:<8.2f} {s.harmonic_quality:<7.3f} "
        f"{s.key_correlation:<8.3f}"
    )
    return _SeedResult(
        seed=task.seed,
        ok=True,
        bars=result.plan.total_bars,
        notes=len(result.notes),
        errors=errors,
        warnings=warnings,
        row=row,
        note_path=result.note_path,
        human_mid_path=result.human_mid_path,
        consort=result.brief.consort,
        consort_layout=result.brief.consort_layout,
    )


def _run_publish(*, brief_dict: dict, seeds: list[int], args: argparse.Namespace) -> int:
    """Publish each seed sequentially into publish/. Sequential by design: each
    piece renders audio and compiles a PDF (heavy IO), and a shared publish/
    index must be allocated without races. An infeasible seed aborts loudly
    (its assert names the cause) -- publishing is deliberate, so a failure is
    surfaced, not swallowed.

    --humanise rides through to the bundle's performance (#0488); each voice's MIDI dialect is
    its consort mix's, so a sustained consort publishes the reading it auditioned, not a flat one."""
    from publisher.publish import publish_piece

    assert not args.mechanical, (
        "--mechanical beside --publish: a bundle's .flac is its PERFORMANCE, and a "
        "mechanical render carries no dynamic at all -- publishing one would ship the "
        "dead-flat reading E010 exists to keep out; drop --mechanical, or compose to "
        "--out to get the mechanical .mid"
    )
    assert args.index is None or len(seeds) == 1, (
        f"--index publishes ONE seed into the chosen slot; got {len(seeds)} seeds "
        f"-- drop --index (auto-indexed) or publish one seed at a time"
    )
    for seed in seeds:
        published = publish_piece(
            brief_dict=brief_dict, seed=seed, tempo=args.tempo, bars=args.bars,
            reverb=args.reverb, pdf=args.pdf, index=args.index, annotate=args.annotate,
            humanise_profile=args.humanise, video=args.video is not False,
        )
        _logger.info("published seed %d -> %s", seed, published.folder)
    return EXIT_OK


def run_batch_held(
    *, brief_dict: dict, seeds: list[int], args: argparse.Namespace,
    humanise: str | None,
) -> list[_SeedResult]:
    """`_run_batch` for the CLI, the OUTERMOST entry: a batch of more than one worker holds the machine lock
    (tools/machine_lock.py) for its pool, so it queues behind another session's heavy job instead of starving
    beside it; a one-worker compose takes no lock. Inside a holder's process tree (a Q1 item) it waits for
    nothing. `_run_batch` itself stays lock-free: the lock belongs to entry points, never to a pool."""
    workers: int = batch_workers(requested=args.workers, seeds=len(seeds))
    with heavy_job_if(workers > 1, f"compose.py batch: {len(seeds)} seeds on {workers} workers -> {args.out}"):
        return _run_batch(brief_dict=brief_dict, seeds=seeds, args=args, humanise=humanise)


def _run_batch(
    *, brief_dict: dict, seeds: list[int], args: argparse.Namespace,
    humanise: str | None,
) -> list[_SeedResult]:
    """Compose the seed batch in parallel processes and return the per-seed rows.

    Each seed is an independent, deterministic compose, so they run in separate
    processes -- the batch uses every core with no shared GIL and per-seed output
    is unchanged. One worker per seed, capped at the cpu count. A seed whose
    compose raises is caught via its future's exception (L001: no try/except) and
    reported as a failed row, so one dead seed never aborts the batch (#0030).
    Futures are collected in submit order, so the dashboard keeps seed order.

    The BLAS caps go into this process's environment immediately before the pool
    starts, so every spawned worker inherits them at creation, before it imports
    numpy (blas_caps). Uncapped, each worker's OpenBLAS starts a core-sized pool,
    and a 32-worker batch lost all 90 seeds to memory (2026-10-01)."""
    tasks: list[_SeedTask] = [
        _SeedTask(
            brief_dict=brief_dict, seed=seed, out=args.out,
            tempo=args.tempo, bars=args.bars, humanise=humanise,
            annotate=args.annotate, pdf=args.pdf,
        )
        for seed in seeds
    ]
    workers: int = batch_workers(requested=args.workers, seeds=len(tasks))
    results: list[_SeedResult] = []
    cap_blas_threads()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        pending = [(task, pool.submit(_compose_seed, task)) for task in tasks]
        for task, future in pending:
            failure: BaseException | None = future.exception()
            results.append(
                _failed_row(task, failure) if failure is not None else future.result()
            )
    return results


def _run_assembly(
    *, occasion: str, brief_dict: dict, seeds: list[int], args: argparse.Namespace,
    humanise: str | None,
) -> int:
    """Compose an assembly occasion (suite / partita) per seed: each seed is a
    whole suite of movements in a shared home key (genre_taxonomy.md Phase 5). The
    movements sequence through the assembly's data-driven list. The exit code is
    the same STATUS as every other path (#0287): a movement that cannot be
    composed raises out of compose_suite, so reaching the end means every
    requested suite was produced. Per-movement hard-fault counts are LOGGED, not
    returned -- a fault is not a failure (D015)."""
    from assembly.suite_composer import compose_suite

    home_key: str = str(brief_dict.get("home_key", "C"))
    for seed in seeds:
        suite = compose_suite(
            occasion=occasion, home_key=home_key, seed=seed,
            output_dir=args.out, tempo_bpm=args.tempo, humanise_profile=humanise, ornamentation=brief_dict.get("ornamentation"),
        )
        for mvt in suite.movements:
            errors: int = sum(1 for f in mvt.result.faults if f.severity == "error")
            _logger.info(
                "suite seed %d movement %d/%s: %d bars, %d notes, %d error(s) -> %s",
                seed, mvt.index, mvt.occasion, mvt.result.plan.total_bars,
                len(mvt.result.notes), errors, mvt.result.note_path,
            )
        if args.render:
            from compose_work_audio import render_assembly
            render_assembly(suite=suite, stem=args.out / f"{occasion}_{home_key}_{seed}", reverb=args.reverb)
    return EXIT_OK
