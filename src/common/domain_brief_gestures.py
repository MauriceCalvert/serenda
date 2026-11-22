"""Optional per-run controls shared by resolved briefs."""

from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class BriefGestures:
    variant: str | None = None
    metric_feint: bool = False
    ornamentation: str = "plain"
    playback_tempo_bpm: int | None = None
    duration_seconds: int | None = None
    consort_layout: str | None = None
    # Automatic draws can restrict the committed library to its prize span.
    subject_prizes_only:    bool = False

    def ornament_tempo_bpm(self, *, score_tempo_bpm: int) -> int:
        """Use the fastest tempo at which the score is intended to sound."""
        if self.playback_tempo_bpm is None:
            return score_tempo_bpm
        return max(score_tempo_bpm, self.playback_tempo_bpm)
