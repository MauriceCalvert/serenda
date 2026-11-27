"""Run independent unmetered searches before assigning their results to metre."""
import json
import logging
from concurrent.futures import as_completed
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from common.constants import SUBJECT_SWEEP_NOTE_COUNTS
from common.domain import Subject
from counterpoint.subject_search_melody import spell_melody
from counterpoint.subject_search_meterless import UnmeteredSubject
from subject_generator.subject_dcp_brief import sweep_key
from subject_generator.subject_dcp_compose_pool import compose_pool
from subject_generator.subject_dcp_filters import tonal_match
from subject_generator.subject_dcp_mapping import mapped_subjects
from subject_generator.subject_dcp_pool import MappedUnit, SweepUnit
from subject_generator.subject_dcp_worker_pool import new_worker_pool, submit_unit

StageOneKey = tuple[str, int, int]
_logger: logging.Logger = logging.getLogger("dcp_subject_search")


@dataclass(frozen=True)
class StageOneFailure:
    detail: str


StageOneResult = tuple[UnmeteredSubject, ...] | StageOneFailure
StageOneCache = dict[StageOneKey, StageOneResult]


def _restored(entry: list, *, key: str, opening: int) -> UnmeteredSubject:
    levels, durations, *zoning = entry
    head, spin = zoning[:2] if zoning else (None, None)
    return UnmeteredSubject(spell_melody(levels=tuple(levels), opening_degree=opening, key=key),
                            tuple(Fraction(d) for d in durations), key, head, spin)


def search_stage_one(*, key: str, opening: int, seed: int,
                     checkpoints: Path | None,
                     min_notes: int = SUBJECT_SWEEP_NOTE_COUNTS.start) -> tuple[UnmeteredSubject, ...]:
    """Reuse a completed unmetered batch or compose it and persist it once."""
    if checkpoints is None:
        return compose_pool(key=key, opening_degree=opening, seed=seed, min_notes=min_notes)
    suffix = "" if min_notes == SUBJECT_SWEEP_NOTE_COUNTS.start else f"_n{min_notes}"
    path = checkpoints / f"{key}_d{opening}_s{seed}{suffix}.json"
    if path.is_file():
        return tuple(_restored(entry, key=key, opening=opening)
                     for entry in json.loads(path.read_text(encoding="utf-8")))
    pool = compose_pool(key=key, opening_degree=opening, seed=seed, min_notes=min_notes)
    checkpoints.mkdir(parents=True, exist_ok=True)
    pending = path.with_suffix(".pending")
    pending.write_text(json.dumps([(s.melody.levels, [str(d) for d in s.durations], s.head_notes, s.spin_notes)
                                   for s in pool]), encoding="utf-8")
    pending.replace(path)
    return pool


def _search_wave(*, keys: list[StageOneKey], workers: int, log_file: Path | None,
                 cache: StageOneCache, checkpoints: Path | None, min_notes: int) -> list[StageOneKey]:
    """Complete each unit independently, preserving failures for retry and reporting."""
    retry: list[StageOneKey] = []
    with new_worker_pool(workers=min(workers, len(keys)), log_file=log_file) as pool:
        futures = {submit_unit(pool, search_stage_one, key=key, opening=degree, seed=seed,
                               checkpoints=checkpoints, min_notes=min_notes): (key, degree, seed)
                   for key, degree, seed in keys}
        for future in as_completed(futures):
            unit = futures[future]
            fault = future.exception()
            if fault is None:
                cache[unit] = future.result()
                continue
            _logger.error("Stage 1 unit %s failed (%s: %s); continuing", unit, type(fault).__name__, fault)
            cache[unit] = StageOneFailure(f"{type(fault).__name__}: {fault}")
            retry.append(unit)
    return retry


def prepare_stage_one(*, seeds: list[int], units: list[SweepUnit], cache: StageOneCache,
                      workers: int, log_file: Path | None, checkpoints: Path | None = None,
                      min_notes: int = SUBJECT_SWEEP_NOTE_COUNTS.start) -> None:
    """Search each missing (key, opening, seed) once across all requested frames."""
    missing = list(dict.fromkeys((sweep_key(mode), opening, seed)
                                 for seed, (mode, opening, _) in zip(seeds, units, strict=True)
                                 if (sweep_key(mode), opening, seed) not in cache))
    if not missing:
        return
    _logger.info("Stage 1: searching %d unmetered units on %d workers", len(missing), min(workers, len(missing)))
    retry_stage_one(failed=[], unstarted=missing, cache=cache, workers=workers,
                    log_file=log_file, checkpoints=checkpoints, min_notes=min_notes)


def retry_stage_one(*, failed: list[StageOneKey], unstarted: list[StageOneKey],
                    cache: StageOneCache, workers: int, log_file: Path | None,
                    checkpoints: Path | None, min_notes: int) -> None:
    if unstarted:
        failed = [*failed, *_search_wave(keys=unstarted, workers=workers, log_file=log_file,
                                        cache=cache, checkpoints=checkpoints, min_notes=min_notes)]
    for key in failed:
        _search_wave(keys=[key], workers=1, log_file=log_file, cache=cache, checkpoints=checkpoints, min_notes=min_notes)


def map_units(*, seeds: list[int], units: list[SweepUnit], cache: StageOneCache,
              metre: tuple[int, int], bars: int, limit: int, develop_phrasing: bool = True,
              filters: dict[str, int] | None = None,
              ) -> tuple[list[int], list[MappedUnit], list[tuple[str, int, int]]]:
    """Assign only the successful, compatible candidates to this frame."""
    mapped_seeds: list[int] = []
    mapped_units: list[MappedUnit] = []
    failed: list[tuple[str, int, int]] = []
    seen: set[UnmeteredSubject] = set()
    select = tonal_match if filters and filters.get("tonal") else None
    for seed, (mode, opening, skeleton) in zip(seeds, units, strict=True):
        result = cache[sweep_key(mode), opening, seed]
        if isinstance(result, StageOneFailure):
            failed.append((mode, opening, seed))
            continue
        subjects: list[Subject] = mapped_subjects(result, metre=metre, bars=bars, limit=limit, seen=seen,
                                                 develop_phrasing=develop_phrasing, select=select)
        mapped_seeds.append(seed)
        mapped_units.append((mode, opening, skeleton, subjects))
    return mapped_seeds, mapped_units, failed
