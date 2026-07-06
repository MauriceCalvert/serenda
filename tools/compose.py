"""Compose pieces from a brief YAML, or inline from --genre.

Usage:
    python tools/compose.py briefs/v1_freude_c.yaml [--seed N ...]
        [--out output/v1] [--tempo 96] [--bars N]

    # inline -- no brief file, the fields come from flags:
    python tools/compose.py --genre fortspinnung --home-key C \
        --seed 42 --publish

    # inline vectors (genre_taxonomy.md S4) -- a genre is shorthand for an
    # occasion/form/idiom point; the explicit flags override the preset:
    python tools/compose.py --occasion prelude --form figuration \
        --idiom broken_chord --home-key C --seed 42
    # an omitted --form is inferred from the occasion's default form; an omitted
    # --idiom is seed-drawn from the (occasion, form) legal set.

    # a MINOR home key -- append 'm' (sharps or flats both work):
    python tools/compose.py --genre prelude --home-key Ebm --publish

The brief is EITHER a YAML file (positional) OR an inline --genre (with optional
--home-key / --seed / --total-bars); a minimal genre+home_key+seed triple
resolves fully against the genre file. --home-key takes a MAJOR key as the bare
letter (C, Eb, F#) and a MINOR key with a trailing 'm' (Am, Ebm, F#m); sharp or
flat spellings both resolve. --total-bars sizes the bar-planned genres;
a genre whose length is emergent (fortspinnung's spun tour) self-sizes and IGNORES
it. One piece per seed; with no --seed the brief's own seed is used (42 inline).
Exit code is the total hard-fault count across the batch (0 for --publish).
"""

import argparse
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import NamedTuple

import yaml

_ROOT: Path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "src"))
sys.path.insert(0, str(_ROOT))  # so `import publisher` resolves for --publish

from common.constants import HUMANISATION_DEFAULT_PROFILE  # noqa: E402
from brief.vector_resolver import resolve_vectors  # noqa: E402
from driver import compose  # noqa: E402
from driver_scoring import GENRES_DIR  # noqa: E402
from theory.harmony_scale import KEY_PC  # noqa: E402  (the accepted key roots)

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
_logger: logging.Logger = logging.getLogger("compose")


class _SeedTask(NamedTuple):
    brief_dict: dict
    seed: int
    out: Path
    tempo: int | None
    bars: int | None
    humanise: str | None


class _SeedResult(NamedTuple):
    seed: int
    ok: bool
    bars: int
    notes: int
    errors: int
    warnings: int
    row: str
    note_path: Path | None


def _failed_row(task: _SeedTask, exc: BaseException) -> _SeedResult:
    """The dashboard row for a seed whose compose raised. The parent builds this
    from the worker's future exception (L001: the resilience lives here, not in a
    try/except), so one infeasible seed is reported, never fatal to the batch."""
    text: str = str(exc)
    reason: str = text.splitlines()[0][:60] if text else type(exc).__name__
    return _SeedResult(
        seed=task.seed, ok=False, bars=0, notes=0, errors=0, warnings=0,
        row=f"{task.seed:<5} FAILED: {reason}", note_path=None,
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
    )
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
    )


def _run_publish(*, brief_dict: dict, seeds: list[int], args: argparse.Namespace) -> int:
    """Publish each seed sequentially into publish/. Sequential by design: each
    piece renders audio and compiles a PDF (heavy IO), and a shared publish/
    index must be allocated without races. An infeasible seed aborts loudly
    (its assert names the cause) -- publishing is deliberate, so a failure is
    surfaced, not swallowed."""
    from publisher.publish import publish_piece

    for seed in seeds:
        published = publish_piece(
            brief_dict=brief_dict, seed=seed, tempo=args.tempo, bars=args.bars,
        )
        _logger.info("published seed %d -> %s", seed, published.folder)
    return 0


def _assert_home_key(key: str) -> None:
    """Reject a malformed --home-key at the entry point, with a message that
    names the rule. The resolver silently tolerates a bad root, so catch it here:
    MAJOR is the bare note (C, Eb, F#), MINOR appends 'm' (Am, Ebm, F#m); 'auto'
    lets the seed draw one. Sharps and flats both resolve (KEY_PC carries both);
    only a non-note root (H, Xb, a bare 'm') is refused."""
    if key == "auto":
        return
    root: str = key[:-1] if (key.endswith("m") and len(key) > 1) else key
    assert root in KEY_PC, (
        f"--home-key {key!r} is not a key. MAJOR = the bare note (C, Eb, F#); "
        f"MINOR = append 'm' (Am, Ebm, F#m). Valid roots: "
        f"{', '.join(sorted(KEY_PC))}"
    )


def _brief_dict_from_args(args: argparse.Namespace) -> dict:
    """The brief to compose: EITHER a YAML file (positional ``brief``) OR an
    inline vector triple built from flags (``--genre`` and/or
    ``--occasion``/``--form``/``--idiom``) -- exactly one source. Both, or
    neither, is ambiguous and fails loud; a YAML that is not a mapping (a list, a
    scalar) is rejected before it reaches the resolver (external data is faulty
    until proven otherwise). Seed is not set here -- the per-seed loop injects
    it, so it stays the single owner of the seed.

    `--genre` is a preset (a named occasion/form/idiom point, genre_taxonomy.md
    S4); the explicit `--occasion/--form/--idiom` flags override the preset's
    triple (last writer wins). An omitted `--form` is inferred from the occasion's
    default and an omitted `--idiom` is seed-drawn, both in the vector resolver."""
    from_file: bool = args.brief is not None
    from_flags: bool = (
        args.genre is not None
        or getattr(args, "occasion", None) is not None
    )
    assert from_file != from_flags, (
        "provide EITHER a brief YAML path OR inline vectors (--genre and/or "
        "--occasion/--form/--idiom, with optional --home-key / --seed / "
        "--total-bars), not both and not neither"
    )
    if from_file:
        assert args.brief.exists(), f"Brief not found: {args.brief}"
        with args.brief.open(encoding="utf-8") as fh:
            loaded: object = yaml.safe_load(fh)
        assert isinstance(loaded, dict), (
            f"brief {args.brief} must be a YAML mapping (genre: ...), "
            f"got {type(loaded).__name__}"
        )
        return loaded
    brief: dict = {}
    for field in ("genre", "occasion", "form", "idiom"):
        value: object = getattr(args, field, None)
        if value is not None:
            brief[field] = value
    if args.home_key is not None:
        _assert_home_key(args.home_key)
        brief["home_key"] = args.home_key
    return brief


def _build_parser() -> argparse.ArgumentParser:
    """The CLI parser (split from main for M008: the argument wall is not the
    control flow)."""
    parser = argparse.ArgumentParser(description="Serenda composition driver")
    parser.add_argument(
        "brief", type=Path, nargs="?", default=None,
        help="brief YAML path; omit it and pass --genre to compose inline",
    )
    parser.add_argument(
        "--genre", default=None,
        help="compose inline from this genre preset instead of a brief file "
             "(e.g. fortspinnung, prelude, minuet); a genre is shorthand for an "
             "occasion/form/idiom point. Mutually exclusive with a brief file",
    )
    parser.add_argument(
        "--occasion", default=None,
        help="the Occasion vector (genre_taxonomy.md S3): the piece's title / "
             "function (prelude, minuet, fugue, ...). Use in place of or "
             "alongside --genre; combines with --form/--idiom",
    )
    parser.add_argument(
        "--form", default=None,
        help="the Form vector (the composition_model spine-grammar): imitative, "
             "figuration, periodic, variation. Omit to infer the occasion's "
             "default form; an occasion x form pair outside the legality matrix "
             "throws",
    )
    parser.add_argument(
        "--idiom", default=None,
        help="the Idiom vector (surface manner): broken_chord, chromatic, "
             "walking_bass, fortspinnung, ... . Omit to seed-draw from the "
             "(occasion, form) legal set; an idiom illegal for the form throws",
    )
    parser.add_argument(
        "--home-key", "--home", dest="home_key", default=None, metavar="KEY",
        help="home key for --genre. MAJOR = the bare letter (C, Eb, F#); "
             "MINOR = append 'm' (Am, Ebm, F#m). Sharps or flats both work. "
             "Default: seed-drawn from the affect's key set",
    )
    parser.add_argument("--seed", type=int, action="append", default=None)
    parser.add_argument("--out", type=Path, default=Path("output") / "v1")
    parser.add_argument(
        "--tempo", type=int, default=None,
        help="override playback tempo (BPM); default uses the genre's tempo",
    )
    parser.add_argument(
        "--bars", "--total-bars", dest="bars", type=int, default=None,
        help="total bars for the bar-planned genres (default: the genre's "
             "seed-drawn length); a genre whose length is emergent "
             "(fortspinnung's spun tour) self-sizes and IGNORES this",
    )
    parser.add_argument(
        "--workers", type=int, default=0,
        help="parallel compose workers (0 = one per seed, capped at cpu count)",
    )
    parser.add_argument(
        "--humanise", type=str, default=HUMANISATION_DEFAULT_PROFILE,
        metavar="INSTRUMENT/STYLE",
        help="humanisation profile for the rendered .mid "
             f"(default {HUMANISATION_DEFAULT_PROFILE}); the .note stays "
             "mechanical",
    )
    parser.add_argument(
        "--mechanical", action="store_true",
        help="render a mechanical .mid (disable the default humanisation)",
    )
    parser.add_argument(
        "--publish", action="store_true",
        help="publish each seed to publish/NNN_Title_Key_Mode/ (bundle: .note, "
             ".mid, .flac Werckmeister-III/415, .pdf, resolved .brief, trace); "
             "the .ly is compiled but not kept",
    )
    return parser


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
    Futures are collected in submit order, so the dashboard keeps seed order."""
    tasks: list[_SeedTask] = [
        _SeedTask(
            brief_dict=brief_dict, seed=seed, out=args.out,
            tempo=args.tempo, bars=args.bars, humanise=humanise,
        )
        for seed in seeds
    ]
    requested: int = args.workers if args.workers > 0 else len(tasks)
    workers: int = max(1, min(requested, len(tasks), os.cpu_count() or 1))
    # Each seed-process fans its countersubject solves out over its own thread
    # pool (countersubject._shared_cs_pool). Left unbounded, every process would
    # size that pool to the full core count and the `workers` processes together
    # would oversubscribe the machine many times over. Divide the cores across
    # the processes so the CS pools sum to roughly the core count; the child
    # reads this on import.
    cores: int = os.cpu_count() or 1
    os.environ["SERENDA_CS_SOLVE_WORKERS"] = str(max(1, cores // workers))
    results: list[_SeedResult] = []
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
    movements sequence through the assembly's data-driven list; the total
    hard-fault count across every movement is the exit code."""
    from assembly.suite_composer import compose_suite

    home_key: str = str(brief_dict.get("home_key", "C"))
    total_faults: int = 0
    for seed in seeds:
        suite = compose_suite(
            occasion=occasion, home_key=home_key, seed=seed,
            output_dir=args.out, tempo_bpm=args.tempo, humanise_profile=humanise,
        )
        for mvt in suite.movements:
            errors: int = sum(1 for f in mvt.result.faults if f.severity == "error")
            total_faults += errors
            _logger.info(
                "suite seed %d movement %d/%s: %d bars, %d notes, %d error(s) -> %s",
                seed, mvt.index, mvt.occasion, mvt.result.plan.total_bars,
                len(mvt.result.notes), errors, mvt.result.note_path,
            )
    return total_faults


def main() -> int:
    args = _build_parser().parse_args()
    humanise: str | None = None if args.mechanical else args.humanise

    brief_dict: dict = _brief_dict_from_args(args)

    seeds: list[int] = args.seed if args.seed else [int(brief_dict.get("seed", 42))]

    # An assembly occasion (suite / partita) is a container of movements, not a
    # single piece: route it to the suite composer (genre_taxonomy.md Phase 5). The
    # vector resolver reports the Form; a `--publish` suite is out of scope for now.
    vectors = resolve_vectors(
        brief={**brief_dict, "seed": seeds[0]}, genres_dir=GENRES_DIR,
    )
    if vectors.form == "assembly":
        assert not args.publish, (
            "--publish is not yet supported for an assembly (suite/partita); "
            "compose the movements without --publish"
        )
        return _run_assembly(
            occasion=vectors.occasion, brief_dict=brief_dict, seeds=seeds,
            args=args, humanise=humanise,
        )

    if args.publish:
        return _run_publish(brief_dict=brief_dict, seeds=seeds, args=args)
    results: list[_SeedResult] = _run_batch(
        brief_dict=brief_dict, seeds=seeds, args=args, humanise=humanise,
    )

    total_faults: int = 0
    dashboard: list[str] = [
        "seed  bars  notes  errors  warns  smooth  stepw0  stepw1  "
        "mean_iv  harm_q  key_corr",
    ]
    for r in results:
        dashboard.append(r.row)
        total_faults += r.errors
        if r.ok:
            _logger.info(
                "seed %d: %d bars, %d notes, %d error(s), %d warning(s) -> %s",
                r.seed, r.bars, r.notes, r.errors, r.warnings, r.note_path,
            )
        else:
            _logger.warning("seed %d: %s", r.seed, r.row)
    summary: str = "\n".join(dashboard) + "\n"
    print(summary, file=sys.stdout)   # deliberate CLI stdout (L016-exempt)
    if args.out is not None:
        (args.out / "batch_summary.txt").write_text(summary, encoding="ascii")
    return total_faults


if __name__ == "__main__":
    sys.exit(main())
