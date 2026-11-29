"""Orchestrator for the DCP subject sweep (tools/dcp/dcp_subject_search.py facade).

Builds the sweep units (seeds or enumerated skeletons), runs the streaming
pool with an incremental manifest rewrite (the durable record a killed run keeps),
writes the top-N demo files, the final manifest and the `_readme.csv` index, and
logs the capability summary. Split out of the CLI facade under M008; the pool
executor lives in subject_dcp_stream, the per-unit tasks in subject_dcp_pool.
"""
import logging
from functools import partial
from pathlib import Path

from common.constants import LIBRARY_LINE_RESTRIKE_MAX, SUBJECT_SWEEP_NOTE_COUNTS
from counterpoint.subject_search_melody import OPENING_DEGREES
from subject_generator.subject_dcp_complex import COMPLEX_SUBJECTS_PER_UNIT
from subject_generator.subject_dcp_mapping import CANDIDATE_METRES, eligible_frames
from subject_generator.subject_dcp_stage_one import StageOneCache
from subject_generator.subject_dcp_pipeline import run_pipeline
from subject_generator.subject_dcp_pipeline_order import FrameOrder
from subject_generator.subject_dcp_brief import build_search_brief
from subject_generator.subject_dcp_layered import run_layered_sweep
from subject_generator.subject_dcp_pool import (
    SweepUnit,
    configure_logging,
    enumerate_sweep_skeletons,
    search_one,
)
from subject_generator.subject_dcp_filter_report import log_filter_counts
from subject_generator.subject_dcp_filters import needs_cs
from subject_generator.subject_dcp_sweep_records import CANDIDATE_DIR, SWEEP_RECORD, record_progress
from subject_generator.subject_dcp_provenance import sweep_subject_source
from subject_generator.subject_dcp_stream import settle_failed_units

_logger: logging.Logger = logging.getLogger("dcp_subject_search")

def modes_for(mode: str) -> list[str]:
    """The mode(s) a sweep runs: "both" walks major then minor (they enumerate
    different progression graphs), else the single named mode."""
    assert mode in ("major", "minor", "both"), (
        f"mode must be major|minor|both, got {mode!r}"
    )
    return ["major", "minor"] if mode == "both" else [mode]


def build_units(
    *, skeletons: bool, mode: str, length_bars: int,
    metre: tuple[int, int], harmonic_rhythm: str,
    seeds_arg: int, seed_base: int, max_units: int, tonal_first: bool = False,
) -> tuple[list[int], list[SweepUnit], int | None]:
    """The sweep units: one per (mode, opening_degree, enumerated skeleton) in
    --skeletons mode, else (mode, opening_degree, None) per seed. The opening degree
    is swept over OPENING_DEGREES (tonic + dominant); the skeleton set is
    opening-degree-independent (a harmonic progression), so it is enumerated once per
    mode and paired with each opening degree. Returns (seeds, unit_args,
    skeletons_enumerated); each unit_arg is (mode, opening_degree, skeleton). Capped to
    *max_units* when > 0."""
    seeds: list[int] = []
    unit_args: list[SweepUnit] = []
    openings = OPENING_DEGREES[::-1] if tonal_first else OPENING_DEGREES
    if skeletons:
        for m in modes_for(mode):
            skels: list[tuple[str, ...]] = enumerate_sweep_skeletons(
                mode=m, length_bars=length_bars, metre=metre,
                harmonic_rhythm=harmonic_rhythm,
            )
            _logger.info("skeleton mode %s: %d distinct harmonic skeletons",
                         m, len(skels))
            for od in openings:
                for skel in skels:
                    seeds.append(len(seeds))
                    unit_args.append((m, od, skel))
        enumerated: int | None = len(unit_args)
    else:
        for m in modes_for(mode):
            for od in openings:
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
    tempo: int, out: Path, workers: int, log_file: Path | None,
    skeletons: bool, max_units: int,
    setup_logging: bool = True,
    voice_count: int = 2,
    invertible: bool = True,
    stage_one_cache: StageOneCache | None = None, stage_one_path: Path | None = None,
    min_notes: int = SUBJECT_SWEEP_NOTE_COUNTS.start, develop_phrasing: bool = True,
    filters: dict[str, int] | None = None, peers: tuple[tuple[tuple[int, int], int], ...] = (),
) -> None:
    """Map unmetered candidates and certify one frame using resumable workers. *peers*: the other frames of the
    campaign, whose lines this frame certifies too wherever they fit (`subject_dcp_mapping.shared_subjects`)."""
    assert metre in CANDIDATE_METRES, f"sweep metre {metre} must be one of {CANDIDATE_METRES}"
    assert invertible or voice_count == 2, (
        "--invertible false sweeps a 2-voice LINE frame: its countersubject is CONSTRUCTED against a composed, "
        "frozen subject (sg_engaging_subjects_solution.md 4.7), which the layered 3-voice sweep does not layer")
    if voice_count == 3:
        run_layered_sweep(
            mode=mode, length_bars=length_bars, metre=metre,
            harmonic_rhythm=harmonic_rhythm, tempo=tempo, out=out,
            workers=workers, log_file=log_file, max_units=max_units,
            setup_logging=setup_logging, develop_phrasing=develop_phrasing,
        )
        return
    assert eligible_frames(metre=metre, bars=length_bars, harmonic_rhythm=harmonic_rhythm,
                           invertible=invertible, develop_phrasing=develop_phrasing), (
        f"frame {metre} in {length_bars} bars cannot carry this subject sweep")
    if setup_logging:
        configure_logging(log_file=log_file)
    unit_seeds, unit_args, _ = build_units(
        skeletons=skeletons, mode=mode, length_bars=length_bars,
        metre=metre, harmonic_rhythm=harmonic_rhythm,
        seeds_arg=seeds, seed_base=seed_base, max_units=max_units,
        tonal_first=bool(filters and filters.get("tonal")),
    )
    cache: StageOneCache = {} if stage_one_cache is None else stage_one_cache
    order = FrameOrder(cache=cache, metre=metre, bars=length_bars, limit=COMPLEX_SUBJECTS_PER_UNIT,
                       develop_phrasing=develop_phrasing, tonal=bool(filters and filters.get("tonal")),
                       filters=dict(filters or {}), peers=peers)
    out.mkdir(parents=True, exist_ok=True)
    record_path = out / SWEEP_RECORD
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
    stamp: dict[str, str | int] = sweep_subject_source(brief=build_search_brief(
        mode=modes_for(mode)[0], seed=seed_base, length_bars=length_bars, metre=metre,
        harmonic_rhythm=harmonic_rhythm, invertible=invertible), restrike_max=restrike_max)

    def _rewrite(pairs: int,
                 completed_units: list[tuple[str, int, int]], failed_units: list[tuple[str, int, int]]) -> None:
        record_progress(path=record_path, frame=frame, source=stamp, count=pairs,
                        complete=completed_units, failed=failed_units)

    task = partial(search_one, length_bars=length_bars, metre=metre,
                   harmonic_rhythm=harmonic_rhythm, invertible=invertible,
                   restrike_max=restrike_max, checkpoints=out / CANDIDATE_DIR, tempo=tempo,
                   develop_phrasing=develop_phrasing, filters=filters)
    if not record_path.exists():
        _rewrite(0, [], [])
    pairs_collected, failed_units, starved_units = run_pipeline(
        jobs=list(zip(unit_seeds, unit_args, strict=True)), order=order, task=task,
        workers=workers, log_file=log_file, on_progress=_rewrite,
        checkpoints=stage_one_path, min_notes=min_notes,
    )
    _logger.debug("Stage 2: %d pairs checked in %s", pairs_collected, out)
    if filters and needs_cs(filters) and stage_one_cache is None:   # a campaign reports one funnel for all its subjects
        log_filter_counts(frames=(out / CANDIDATE_DIR,), filters=filters, label=out.name)
    # A crashed unit is recorded (failed_units) and the partial results ARE written. One a
    # MemoryError killed twice is logged and the sweep completes; any other crash fails non-zero
    # so a batch never mistakes a faulted sweep for a finished one (never swallowed).
    settle_failed_units(failed_units=failed_units, starved_units=starved_units, what="sweep")
