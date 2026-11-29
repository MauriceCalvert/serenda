"""Multi-frame campaign for the DCP subject sweep (tools/dcp/dcp_subject_search.py).

An overnight campaign runs one exhaustive skeleton sweep per FRAME -- a
{bars, harmonic_rhythm, metre, mode} config -- each into its own metre/bars
subfolder so the frames never collide. Split from subject_dcp_run under M008;
the single-frame sweep (run_search) lives there.
"""
import logging
from collections.abc import Callable
from contextlib import AbstractContextManager, nullcontext
from pathlib import Path

from common.constants import SUBJECT_SWEEP_NOTE_COUNTS

from subject_generator.subject_dcp_stage_one import StageOneCache, prepare_stage_one

from subject_generator.subject_dcp_frame import frame_dirname
from subject_generator.subject_dcp_pool import configure_logging
from subject_generator.subject_dcp_mapping import CANDIDATE_METRES
from subject_generator.subject_dcp_filter_report import log_filter_counts
from subject_generator.subject_dcp_filters import needs_cs
from subject_generator.subject_dcp_sweep_records import CANDIDATE_DIR
from subject_generator.subject_dcp_run import build_units, run_search

__all__ = ["frame_dirname", "load_frame_configs", "run_campaign"]

_logger: logging.Logger = logging.getLogger("dcp_subject_search")

# A config's default mode when the frame does not name one.
_DEFAULT_MODE: str = "both"
# Subject-library frames are BAR-rate only (operator 2026-08-19: "we work in
# bars"). A `beat`-rate subject packs a chord onto every beat -- a cadence/
# sequence device, not a subject's baseline -- so it is excised as a mineable
# subject frame. `half_bar` is retained for future longer (2-bar) subjects.
_VALID_HR: frozenset[str] = frozenset({"bar", "half_bar"})
_VALID_MODE: frozenset[str] = frozenset({"major", "minor", "both"})
# A frame's voice count: 2 (the invention S+CS1 sweep, the default) or 3 (the sinfonia
# layered-CS2 sweep, design S8). A 3-voice frame writes into its own `_3v` subfolder and
# LAYERS a third line onto the committed 2-voice library rather than generating fresh.
_DEFAULT_VOICES: int = 2
_VALID_VOICES: frozenset[int] = frozenset({2, 3})


def load_frame_configs(path: Path) -> list[dict]:
    """Load and validate a campaign frame list: a YAML sequence of mappings, each
    with `bars`, `harmonic_rhythm`, `metre` and an optional `mode`. Throws with
    the offending frame in the message on any malformed entry -- external data is
    faulty until proven otherwise (L001 not needed: no try/except)."""
    import yaml
    with path.open(encoding="utf-8") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, list) and data, (
        f"{path} must be a non-empty YAML list of frame configs"
    )
    for i, cfg in enumerate(data):
        assert isinstance(cfg, dict), f"frame {i} in {path} is not a mapping: {cfg!r}"
        assert isinstance(cfg.get("bars"), int) and cfg["bars"] > 0, (
            f"frame {i}: `bars` must be a positive int, got {cfg.get('bars')!r}"
        )
        assert cfg.get("harmonic_rhythm") in _VALID_HR, (
            f"frame {i}: `harmonic_rhythm` must be in {sorted(_VALID_HR)}, "
            f"got {cfg.get('harmonic_rhythm')!r}"
        )
        metre = cfg.get("metre")
        assert (isinstance(metre, list) and len(metre) == 2
                and all(isinstance(x, int) and x > 0 for x in metre)), (
            f"frame {i}: `metre` must be [num, den] positive ints, got {metre!r}"
        )
        assert tuple(metre) in CANDIDATE_METRES, f"frame {i}: use a sweep metre from {CANDIDATE_METRES}, got {metre}"
        assert cfg.get("mode", _DEFAULT_MODE) in _VALID_MODE, (
            f"frame {i}: `mode` must be in {sorted(_VALID_MODE)}, "
            f"got {cfg.get('mode')!r}"
        )
        assert cfg.get("voices", _DEFAULT_VOICES) in _VALID_VOICES, (
            f"frame {i}: `voices` must be in {sorted(_VALID_VOICES)}, "
            f"got {cfg.get('voices')!r}"
        )
        # An optional LINE frame (sg_engaging_subjects_solution.md 4.6): a YAML boolean, never coerced.
        assert isinstance(cfg.get("invertible", True), bool), (
            f"frame {i}: `invertible` must be true or false, got {cfg.get('invertible')!r}"
        )
    return data


def frame_name(config: dict) -> str:
    return frame_dirname(metre=tuple(config["metre"]), bars=config["bars"],
                         harmonic_rhythm=config["harmonic_rhythm"], voice_count=config.get("voices", _DEFAULT_VOICES),
                         invertible=config.get("invertible", True))


def _peers(cfg: dict, configs: list[dict]) -> tuple[tuple[tuple[int, int], int], ...]:
    """The frames whose subject pools this frame shares: every 2-voice frame of the campaign with the same mode, chord
    rhythm and invertibility (a line fits a frame by its length and rhythm alone), this one included. A line is
    certified in each, so a subject is valid in every metre it fits and passes (`subject_dcp_mapping`)."""
    def family(c: dict) -> tuple:
        return (c.get("mode", _DEFAULT_MODE), c["harmonic_rhythm"], c.get("invertible", True))
    if int(cfg.get("voices", _DEFAULT_VOICES)) != 2:
        return ()
    return tuple((tuple(c["metre"]), int(c["bars"])) for c in configs
                 if int(c.get("voices", _DEFAULT_VOICES)) == 2 and family(c) == family(cfg))


def _log_campaign_filters(groups: dict[tuple[tuple[str, int], ...], list[Path]]) -> None:
    for criteria, paths in groups.items():
        if len(paths) > 1:
            log_filter_counts(frames=paths, filters=dict(criteria), label="all subjects")


def _compose_once(*, configs: list[dict], cache: StageOneCache, out: Path, workers: int, log_file: Path | None,
                  seeds: int, seed_base: int, max_units: int, min_notes: int, skeletons: bool) -> None:
    """Compose every unmetered unit the frames will read, once and in one pool, before any frame certifies: the
    subjects belong to no metre until a frame claims them, so composing waits on none of them. A skeleton sweep
    enumerates its units per frame, so it composes inside each frame instead."""
    if skeletons:
        _logger.info("Stage 2: certifying each subject under the metre it fits")
        return
    all_seeds: list[int] = []
    all_units: list = []
    for cfg in configs:
        if int(cfg.get("voices", _DEFAULT_VOICES)) == 3:
            continue
        unit_seeds, unit_args, _ = build_units(
            skeletons=False, mode=str(cfg.get("mode", _DEFAULT_MODE)), length_bars=int(cfg["bars"]),
            metre=tuple(cfg["metre"]), harmonic_rhythm=str(cfg["harmonic_rhythm"]), seeds_arg=seeds,
            seed_base=seed_base, max_units=max_units, tonal_first=bool((cfg.get("filters") or {}).get("tonal")))
        all_seeds += unit_seeds
        all_units += unit_args
    prepare_stage_one(seeds=all_seeds, units=all_units, cache=cache, workers=workers, log_file=log_file,
                      checkpoints=out / "unmetered", min_notes=min_notes)
    _logger.info("Stage 2: certifying each subject under the metre it fits")


def run_campaign(
    *, configs: list[dict], out: Path, tempo: int, workers: int,
    log_file: Path | None, max_units: int,
    seeds: int = 0, seed_base: int = 0, skeletons: bool = True,
    min_notes: int = SUBJECT_SWEEP_NOTE_COUNTS.start, develop_phrasing: bool = True,
    frame_watcher: Callable[[Path], AbstractContextManager[None]] | None = None,
) -> None:
    """Share the composed unmetered batches across frames and continue after a frame failure."""
    assert configs, "run_campaign needs at least one frame config"
    configure_logging(log_file=log_file)
    cache: StageOneCache = {}
    names = [frame_name(cfg) for cfg in configs]
    assert len(names) == len(set(names)), "duplicate frame in sweep plan; combine its modes in one frame"
    _compose_once(configs=configs, cache=cache, out=out, workers=workers, log_file=log_file, seeds=seeds,
                  seed_base=seed_base, max_units=max_units, min_notes=min_notes, skeletons=skeletons)
    failed: list[str] = []
    diagnostic_groups: dict[tuple[tuple[str, int], ...], list[Path]] = {}
    for i, cfg in enumerate(configs, start=1):
        metre: tuple[int, int] = tuple(cfg["metre"])
        bars: int = int(cfg["bars"])
        harmonic_rhythm: str = str(cfg["harmonic_rhythm"])
        mode: str = str(cfg.get("mode", _DEFAULT_MODE))
        voices: int = int(cfg.get("voices", _DEFAULT_VOICES))
        invertible: bool = cfg.get("invertible", True)   # a boolean: load_frame_configs checked it
        sub = out if voices == 3 else out / frame_name(cfg)
        filters = cfg.get("filters") or {}
        if voices == 2 and needs_cs(filters):
            diagnostic_groups.setdefault(tuple(sorted(filters.items())), []).append(sub / CANDIDATE_DIR)
        _logger.debug("metre group %d/%d: %s", i, len(configs), frame_name(cfg))
        try:  # lawcheck: L001 an independent frame failure must not discard or prevent the remaining frames
            with (nullcontext() if frame_watcher is None else frame_watcher(sub)):
                run_search(
                    mode=mode, length_bars=bars, metre=metre,
                    harmonic_rhythm=harmonic_rhythm, seeds=seeds, seed_base=seed_base,
                    tempo=tempo, out=sub, workers=workers, log_file=log_file,
                    skeletons=skeletons, max_units=max_units,
                    setup_logging=False, voice_count=voices, invertible=invertible, stage_one_cache=cache,
                    stage_one_path=out / "unmetered", min_notes=min_notes, develop_phrasing=develop_phrasing,
                    filters=cfg.get("filters"), peers=_peers(cfg, configs),
                )
        except Exception:
            _logger.exception("frame %s failed; continuing with remaining frames", frame_name(cfg))
            failed.append(frame_name(cfg))
    _log_campaign_filters(diagnostic_groups)
    _logger.info("=== Sweep finished under %s ===", out)
    assert not failed, f"{len(failed)} sweep frame(s) failed after continuation: {', '.join(failed)}"
