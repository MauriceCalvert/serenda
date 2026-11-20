"""Device D's gate (duetto_genre.md S3.3a): `pseudo_third_admitted`, read by the episode planner
(`episode.episode_planner_build`) when it plans a 10th-exchange episode."""
from common.domain import Note, Scoring
from playability.playability_part_reach import part_reach_faults, part_reaches

# Device D's doubling sounds two notes in one part (duetto_genre.md S3.3a).
_PSEUDO_THIRD_NOTES: int = 2
# The certified interval that licenses Device D (the 12th gives a different, non-3rd doubling).
_PSEUDO_THIRD_INTERVAL: int = 10


def pseudo_third_admitted(*, wanted: bool, exchange_interval: int | None, scoring: Scoring,
                          voices: tuple[int, int]) -> bool:
    """Device D (duetto_genre.md S3.3a), the pseudo-third-voice swell, on this episode: the duetto's own knob
    (*wanted*), its 10th-exchange episode only -- double counterpoint at the tenth licenses the added third-in-thirds
    (Fux) -- and both exchanging parts able to sound two notes at once, because the doubling is a chord member IN ITS
    OWN PART (a keyboard hand). On a single-line player it wrote unplayable tenths (oboe_violone G/1000 b28-29,
    recorder_duo b20, Bob 2026-10-02)."""
    return (wanted and exchange_interval == _PSEUDO_THIRD_INTERVAL
            and all(scoring.voice_capability(v).max_simultaneous >= _PSEUDO_THIRD_NOTES for v in voices))


def reachable_doubles(*, candidates: list[Note], real_notes: list[Note], scoring: Scoring) -> list[Note]:
    """Admit a same-part tenth only where its declared hand can strike both keys."""
    if not candidates:
        return candidates
    bad = {(onset, voice) for onset, voice, _ in part_reach_faults(
        notes=real_notes + candidates, parts=part_reaches(scoring))}
    return [n for n in candidates if (n.onset, n.voice) not in bad]
