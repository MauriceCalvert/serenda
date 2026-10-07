"""Orchestrator for the DCP subject sweep (tools/dcp_subject_search.py facade).

Builds the sweep units (seeds or enumerated skeletons), runs the streaming
pool with an incremental manifest rewrite (the durable record a killed run keeps),
writes the top-N demo files, the final manifest and the `_readme.csv` index, and
logs the capability summary. Split out of the CLI facade under M008; the pool
executor lives in subject_dcp_stream, the per-unit tasks in subject_dcp_pool.
"""
import logging
from functools import partial
from pathlib import Path

from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from subject_generator.subject_dcp_brief import build_search_brief
from subject_generator.subject_dcp_layered import run_layered_sweep
from subject_generator.subject_dcp_pool import (
    capability_counts,
    configure_logging,
    enumerate_sweep_skeletons,
    search_one,
)
from subject_generator.subject_dcp_frame import PRIZES_MANIFEST
from subject_generator.subject_dcp_output import (
    clean_output_dir,
    rank_stems,
    write_top_n,
)
from subject_generator.subject_dcp_provenance import sweep_subject_source
from subject_generator.subject_dcp_readme import write_frame_readme
from subject_generator.subject_dcp_report import write_dcp_manifest
from subject_generator.subject_dcp_search import DcpSubjectResult
from subject_generator.subject_dcp_stream import run_pool, settle_failed_units

_logger: logging.Logger = logging.getLogger("dcp_subject_search")

# The opening degree is swept exhaustively, like the invertibility modes: every frame
# is mined for BOTH tonic-opening (1) and dominant-opening (5) subjects. It is a
# search-DOMAIN dimension (which scale degree the subject opens on), not a style, so it
# is not a per-frame config knob -- the library carries both, and the compose draw picks
# among them. A dominant-opening subject is answered tonally (counterpoint.answer).
OPENING_DEGREES: tuple[int, ...] = (1, 5)


def modes_for(mode: str) -> list[str]:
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
) -> tuple[list[int], list[tuple[str, int, tuple[str, ...] | None]], int | None]:
    """The sweep units: one per (mode, opening_degree, enumerated skeleton) in
    --skeletons mode, else (mode, opening_degree, None) per seed. The opening degree
    is swept over OPENING_DEGREES (tonic + dominant); the skeleton set is
    opening-degree-independent (a harmonic progression), so it is enumerated once per
    mode and paired with each opening degree. Returns (seeds, unit_args,
    skeletons_enumerated); each unit_arg is (mode, opening_degree, skeleton). Capped to
    *max_units* when > 0."""
    seeds: list[int] = []
    unit_args: list[tuple[str, int, tuple[str, ...] | None]] = []
    if skeletons:
        for m in modes_for(mode):
            skels: list[tuple[str, ...]] = enumerate_sweep_skeletons(
                mode=m, length_bars=length_bars, metre=metre,
                harmonic_rhythm=harmonic_rhythm,
            )
            _logger.info("skeleton mode %s: %d distinct harmonic skeletons",
                         m, len(skels))
            for od in OPENING_DEGREES:
                for skel in skels:
                    seeds.append(len(seeds))
                    unit_args.append((m, od, skel))
        enumerated: int | None = len(unit_args)
    else:
        for m in modes_for(mode):
            for od in OPENING_DEGREES:
                for sv in range(seed_base, seed_base + seeds_arg):
                    seeds.append(sv)
                    unit_args.append((m, od, None))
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
    setup_logging: bool = True,
    voice_count: int = 2,
    invertible: bool = True,
) -> None:
    """Run the whole sweep: build units, stream the pool with incremental
    manifest writes, then write the top-N demos and the final manifest.
    *setup_logging* is False when a campaign has already configured logging (so
    the per-config runs do not stack duplicate handlers). *voice_count* 3 dispatches
    the layered sinfonia sweep (design S8) instead of fresh 2-voice generation.
    *invertible* False sweeps a LINE frame (sg_engaging_subjects_solution.md 4.6/4.7): 2-voice, each
    composed subject frozen against CONSTRUCTED countersubjects. The frame header records the flag
    either way, and a line frame promotes into its own `_line` folder."""
    assert invertible or voice_count == 2, (
        "--invertible false sweeps a 2-voice LINE frame: its countersubject is CONSTRUCTED against a composed, "
        "frozen subject (sg_engaging_subjects_solution.md 4.7), which the layered 3-voice sweep does not layer")
    if voice_count == 3:
        run_layered_sweep(
            mode=mode, length_bars=length_bars, metre=metre,
            harmonic_rhythm=harmonic_rhythm, n=n, tempo=tempo, out=out,
            workers=workers, log_file=log_file, max_units=max_units,
            manifest_limit=manifest_limit, setup_logging=setup_logging,
        )
        return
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
    manifest_path: Path = out / PRIZES_MANIFEST
    # The sweep frame, recorded in the manifest so any row is renderable from the
    # file alone (dcp_render_entry) -- including from a killed run's manifest.
    # Its kind is recorded too: a line frame's header says so, and promotion keys its `_line` folder on it.
    frame: dict = {
        "metre": list(metre), "bars": length_bars, "harmonic_rhythm": harmonic_rhythm,
        "invertible": invertible,
    }
    # The LIBRARY sweep: every countersubject re-strikes at most LIBRARY_LINE_RESTRIKE_MAX notes (R1,
    # operator ruling 2026-09-29), in its maker and the gate alike. Bound ONCE, for the stamp and the gates
    # (addendum A10, D003), so the manifest records the cap its rows were made and gated under.
    restrike_max: int = LIBRARY_LINE_RESTRIKE_MAX
    # WHICH composer builds this sweep's rows, stamped in the manifest header: read from the
    # brief every unit resolves, not from the CLI.
    subject_source: dict[str, str | int] = sweep_subject_source(brief=build_search_brief(
        mode=modes_for(mode)[0], seed=seed_base, length_bars=length_bars, metre=metre,
        harmonic_rhythm=harmonic_rhythm, invertible=invertible), restrike_max=restrike_max)

    def _rewrite(ranked: list[DcpSubjectResult], pairs: int,
                 completed_units: list[tuple[str, int, int]],
                 failed_units: list[tuple[str, int, int]]) -> None:
        # The incremental durable record a killed run keeps is the CURATED file (small,
        # written every _REWRITE_EVERY units); the `_readme.csv` index and the demo files are
        # written once at the end. The complete subject_all.yaml is retired (operator ruling
        # 2026-09-01) -- an uncapped rewrite-per-unit wrote the whole survivor set every unit.
        # Every row is NAMED by its rank at this rewrite (rank_stems, a pure function of the
        # survivors and their ranks): an unlisted grail's rank is recorded nowhere else, so a killed
        # run's prizes are finalizable only because the record names them (subject_dcp_finalize).
        write_dcp_manifest(
            results=ranked, stems=rank_stems(ranked),
            completed_units=completed_units, failed_units=failed_units,
            pairs_collected=pairs, path=manifest_path, subject_source=subject_source,
            skeletons_enumerated=enumerated, list_limit=manifest_limit, frame=frame,
        )

    task = partial(search_one, length_bars=length_bars, metre=metre,
                   harmonic_rhythm=harmonic_rhythm, invertible=invertible,
                   restrike_max=restrike_max)
    pairs_collected, ranked, completed_units, failed_units, starved_units = run_pool(
        seeds=unit_seeds, unit_args=unit_args,
        unit_id=lambda s, ua: (ua[0], ua[1], s),   # (mode, opening_degree, seed)
        task=task, workers=workers, log_file=log_file, rewrite_manifest=_rewrite,
    )
    stems: list[str] = write_top_n(ranked=ranked, n=n, out=out, tempo=tempo)
    write_dcp_manifest(  # curated: the --manifest-limit best + the prize span (compose reads this)
        results=ranked, stems=stems,
        completed_units=completed_units, failed_units=failed_units,
        pairs_collected=pairs_collected, path=manifest_path, subject_source=subject_source,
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
    # A crashed unit is recorded (failed_units) and the partial results ARE written. One a
    # MemoryError killed twice is logged and the sweep completes; any other crash fails non-zero
    # so a batch never mistakes a faulted sweep for a finished one (never swallowed).
    settle_failed_units(failed_units=failed_units, starved_units=starved_units, what="sweep")
