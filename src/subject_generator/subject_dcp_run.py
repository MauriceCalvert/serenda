"""Orchestrator for the DCP subject sweep (tools/dcp_subject_search.py facade).

Builds the sweep units (seeds or enumerated skeletons), runs the streaming
pool with an incremental manifest rewrite AND a per-unit grail safety net (each
unit's prizes are rendered to `<out>/prizes_streamed/` the instant it lands, so a
killed long hunt keeps its grails without a re-render pass), writes the top-N demo
files and the final manifest, and logs the capability summary. Split out of the CLI
facade under M008; the pool executor lives in subject_dcp_pool.
"""
import logging
from functools import partial
from pathlib import Path

from subject_generator.subject_dcp_bridge import PER_MODE_LIMIT
from subject_generator.subject_dcp_pool import (
    capability_counts,
    configure_logging,
    enumerate_sweep_skeletons,
    run_pool,
    search_one,
)
from subject_generator.subject_dcp_frame import MANIFEST_NAME
from subject_generator.subject_dcp_output import (
    clean_output_dir,
    clean_stream_dir,
    stream_unit_prizes,
    write_top_n,
)
from subject_generator.subject_dcp_readme import write_frame_readme
from subject_generator.subject_dcp_report import write_dcp_manifest
from subject_generator.subject_dcp_search import DcpSubjectResult

_logger: logging.Logger = logging.getLogger("dcp_subject_search")


def _modes_for(mode: str) -> list[str]:
    """The mode(s) a sweep runs: "both" walks major then minor (they enumerate
    different progression graphs), else the single named mode."""
    assert mode in ("major", "minor", "both"), (
        f"mode must be major|minor|both, got {mode!r}"
    )
    return ["major", "minor"] if mode == "both" else [mode]


def _build_units(
    *, skeletons: bool, mode: str, length_bars: int,
    metre: tuple[int, int], harmonic_rhythm: str,
    seeds_arg: int, seed_base: int, max_units: int,
) -> tuple[list[int], list[tuple[str, tuple[str, ...] | None]], int | None]:
    """The sweep units: one per (mode, enumerated skeleton) in --skeletons
    mode, else (mode, None) per seed. Returns (seeds, unit_args,
    skeletons_enumerated); each unit_arg is (mode, skeleton). Capped to
    *max_units* when > 0."""
    seeds: list[int] = []
    unit_args: list[tuple[str, tuple[str, ...] | None]] = []
    if skeletons:
        for m in _modes_for(mode):
            skels: list[tuple[str, ...]] = enumerate_sweep_skeletons(
                mode=m, length_bars=length_bars, metre=metre,
                harmonic_rhythm=harmonic_rhythm,
            )
            _logger.info("skeleton mode %s: %d distinct harmonic skeletons",
                         m, len(skels))
            for skel in skels:
                seeds.append(len(seeds))
                unit_args.append((m, skel))
        enumerated: int | None = len(unit_args)
    else:
        for m in _modes_for(mode):
            for sv in range(seed_base, seed_base + seeds_arg):
                seeds.append(sv)
                unit_args.append((m, None))
        enumerated = None
    if max_units > 0:
        seeds, unit_args = seeds[:max_units], unit_args[:max_units]
        _logger.info("capped to the first %d unit(s)", len(seeds))
    return seeds, unit_args, enumerated


def run_search(
    *, mode: str, length_bars: int, metre: tuple[int, int],
    harmonic_rhythm: str, seeds: int, seed_base: int,
    n: int, tempo: int, out: Path, workers: int, log_file: Path | None,
    skeletons: bool, max_units: int, manifest_limit: int,
    per_mode_limit: int = PER_MODE_LIMIT,
    setup_logging: bool = True,
) -> None:
    """Run the whole sweep: build units, stream the pool with incremental
    manifest writes, then write the top-N demos and the final manifest.
    *setup_logging* is False when a campaign has already configured logging (so
    the per-config runs do not stack duplicate handlers)."""
    if setup_logging:
        configure_logging(log_file=log_file)
    unit_seeds, unit_args, enumerated = _build_units(
        skeletons=skeletons, mode=mode, length_bars=length_bars,
        metre=metre, harmonic_rhythm=harmonic_rhythm,
        seeds_arg=seeds, seed_base=seed_base, max_units=max_units,
    )
    out.mkdir(parents=True, exist_ok=True)
    # Clear any prior sweep's files first, so a smaller re-run cannot leave higher-index
    # orphans that make the directory misrepresent this run's result (file count > prizes).
    clean_output_dir(out)
    clean_stream_dir(out)   # and the streamed-prize safety-net subdir
    manifest_path: Path = out / MANIFEST_NAME
    # The sweep frame, recorded in the manifest so any row is renderable from the
    # file alone (dcp_render_entry) -- including from a killed run's manifest.
    frame: dict = {
        "metre": list(metre), "bars": length_bars, "harmonic_rhythm": harmonic_rhythm,
    }

    def _rewrite(ranked: list[DcpSubjectResult], pairs: int) -> None:
        write_dcp_manifest(
            results=ranked, stems=[""] * len(ranked), seeds=unit_seeds,
            pairs_collected=pairs, path=manifest_path,
            skeletons_enumerated=enumerated, list_limit=manifest_limit, frame=frame,
        )
        write_frame_readme(frame_dir=out)   # the browsable prize index, alongside every rewrite

    def _stream(unit_results: list[DcpSubjectResult]) -> None:
        streamed: int = stream_unit_prizes(results=unit_results, out=out, tempo=tempo)
        if streamed:
            _logger.info("streamed %d grail(s) to the safety net (%s/)",
                         streamed, out.name + "/prizes_streamed")

    task = partial(search_one, length_bars=length_bars, metre=metre,
                   harmonic_rhythm=harmonic_rhythm, per_mode_limit=per_mode_limit)
    pairs_collected, ranked = run_pool(
        seeds=unit_seeds, unit_args=unit_args, task=task,
        workers=workers, log_file=log_file, rewrite_manifest=_rewrite,
        stream_prizes=_stream,
    )
    stems: list[str] = write_top_n(ranked=ranked, n=n, out=out, tempo=tempo)
    write_dcp_manifest(
        results=ranked, stems=stems, seeds=unit_seeds,
        pairs_collected=pairs_collected, path=manifest_path,
        skeletons_enumerated=enumerated, list_limit=manifest_limit, frame=frame,
    )
    write_frame_readme(frame_dir=out)   # final index, now with the rendered prize stems
    tenth, twelfth, stretto = capability_counts(ranked)
    mirror: int = sum(1 for r in ranked if r.inversion_stretto_offsets)
    prizes: int = sum(1 for r in ranked if r.is_prize)
    _logger.info(
        "DONE: %d pairs collected, %d invertible (%d @tenth, %d @twelfth, "
        "%d self-stretto, %d mirror-stretto, %d GRAIL {10&12}+self+mirror stretto), "
        "demos written to %s",
        pairs_collected, len(ranked), tenth, twelfth, stretto, mirror, prizes, out,
    )
