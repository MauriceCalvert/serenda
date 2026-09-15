"""Multi-frame campaign for the DCP subject sweep (tools/dcp_subject_search.py).

An overnight campaign runs one exhaustive skeleton sweep per FRAME -- a
{bars, harmonic_rhythm, metre, mode} config -- each into its own metre/bars
subfolder so the frames never collide. Split from subject_dcp_run under M008;
the single-frame sweep (run_search) lives there.
"""
import logging
from pathlib import Path

from subject_generator.subject_dcp_bridge import PER_MODE_LIMIT
from subject_generator.subject_dcp_frame import frame_dirname
from subject_generator.subject_dcp_pool import configure_logging
from subject_generator.subject_dcp_run import run_search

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


def run_campaign(
    *, configs: list[dict], out: Path, n: int, tempo: int, workers: int,
    log_file: Path | None, max_units: int, manifest_limit: int,
    per_mode_limit: int = PER_MODE_LIMIT,
) -> None:
    """Run one exhaustive skeleton sweep per frame config, each into its own
    metre/bars subfolder of *out*. A frame config is a mapping with `bars`,
    `harmonic_rhythm`, `metre` and (optional) `mode`. Logging is configured once
    so the shared --log-file records the whole overnight campaign."""
    assert configs, "run_campaign needs at least one frame config"
    configure_logging(log_file=log_file)
    for i, cfg in enumerate(configs, start=1):
        metre: tuple[int, int] = tuple(cfg["metre"])
        bars: int = int(cfg["bars"])
        harmonic_rhythm: str = str(cfg["harmonic_rhythm"])
        mode: str = str(cfg.get("mode", _DEFAULT_MODE))
        voices: int = int(cfg.get("voices", _DEFAULT_VOICES))
        invertible: bool = cfg.get("invertible", True)   # a boolean: load_frame_configs checked it
        sub: Path = out / frame_dirname(
            metre=metre, bars=bars, harmonic_rhythm=harmonic_rhythm, voice_count=voices,
            invertible=invertible,
        )
        _logger.info("=== CAMPAIGN frame %d/%d: %s ===", i, len(configs), sub.name)
        run_search(
            mode=mode, length_bars=bars, metre=metre,
            harmonic_rhythm=harmonic_rhythm, seeds=0, seed_base=0,
            n=n, tempo=tempo, out=sub, workers=workers, log_file=log_file,
            skeletons=True, max_units=max_units, manifest_limit=manifest_limit,
            per_mode_limit=per_mode_limit, setup_logging=False, voice_count=voices,
            invertible=invertible,
        )
    _logger.info("=== CAMPAIGN complete: %d frame(s) under %s ===",
                 len(configs), out)
