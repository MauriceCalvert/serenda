"""The per-piece feature record (analysis_harness.md move B). Kept in its own module
so features.py stays within the M008 cap. Built once and emitted as JSON, never
mutated -- frozen (L022)."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Feat:
    num: int
    piece_id: int
    key: str
    mode: str
    metre: str
    tempo: int
    polyphony: int
    tracks: int
    total_notes: int
    bars_covered: int
    voices: int
    rh_onsets: int
    lh_onsets: int
    dur_profile: dict[str, float] = field(default_factory=dict)
    fastest_currency: str = ""
    running_share: float = 0.0
    homorhythm: float = 0.0
    imitation_lag: float | None = None
    rh_axis_pitch: str = ""
    rh_axis_share: float = 0.0
    rh_max_pedal_run: int = 0
    lh_max_pedal_run: int = 0
    lh_step: float = 0.0
    lh_leap: float = 0.0
    lh_static: float = 0.0
    rh_range: int = 0
    lh_range: int = 0
    head_pitches: str = ""
    head_intervals: str = ""
