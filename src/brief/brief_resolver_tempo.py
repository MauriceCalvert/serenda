"""Resolve the humanisation intensity and the playback tempo (BPM).

Extracted verbatim from brief_resolver.resolve (M008 size split): Step 9's
humanisation knob and the tempo bpm (explicit override or planner-derived).
brief_resolver re-imports resolve_tempo.
"""

from dataclasses import dataclass

from planner.tempo import derive_tempo_bpm
from common.constants import HUMANISATION_DEFAULT_INTENSITY


@dataclass(frozen=True)
class TempoResolution:
    """The tempo-derived values resolve threads into the ResolvedBrief."""

    humanisation_intensity: float
    tempo_bpm: int


def resolve_tempo(
    *, merged: dict, metre: list, tempo_term: str | None,
) -> TempoResolution:
    """Resolve the humanisation intensity and the tempo bpm (explicit or derived)."""
    # Step 9 -- Build and return ResolvedBrief.
    humanisation_intensity = float(
        merged.get("humanisation_intensity", HUMANISATION_DEFAULT_INTENSITY))
    assert 0.0 <= humanisation_intensity <= 1.0, (
        f"humanisation_intensity must lie in [0, 1], got "
        f"{humanisation_intensity}; fix the genre file or brief"
    )
    # Tempo bpm (finding #0065). An explicit `tempo:` in the genre or brief is
    # sovereign -- a dance carries its characteristic notated speed (the minuet
    # declares 159) and the operator may pin any piece. Absent an explicit
    # value, the bpm DESCENDS from the affect's tempo character: the planner
    # derives it from tempo_term x metre x the piece's PREVAILING note value
    # (base_subdivision, the genre grain -- NOT the affect's generic character
    # density, which read the same [4,7] for every genre and left a
    # running-sixteenth Allegro invention at a quarter-motion Allegro's bpm).
    # So the same term lands at a different bpm in a different context (intent
    # flows down, D002/D005). An unmarked affect (tempo_term is None) derives to
    # the historical default, so an unmarked piece still plays.
    if "tempo" in merged:
        tempo_bpm = int(merged["tempo"])
    else:
        tempo_bpm = derive_tempo_bpm(
            tempo_term=tempo_term,
            metre=tuple(metre),
            base_subdivision=int(merged.get("base_subdivision", 16)),
        )
    assert tempo_bpm > 0, (
        f"tempo must be a positive integer BPM, got {tempo_bpm}; "
        f"fix the genre file or brief"
    )
    return TempoResolution(
        humanisation_intensity=humanisation_intensity,
        tempo_bpm=tempo_bpm,
    )
