"""Per-track register-rank -> S/A/T/B labels (spec S4).

Within a piece the non-blank tracks are ranked by mean MIDI pitch, high -> low, and
the label *set* is fixed by track count (the outer-voice convention): 2 -> S,B;
3 -> S,A,B; 4 -> S,A,T,B. Absolute-band assignment was rejected (keyboard voices are
register-compressed; nearest-band collides on 97% of 4-voice pieces -- spec S4 /
Appendix A). Ties break deterministically by (mean, min pitch), high -> low -- no RNG
(A005). Polyphony inside a track is ignored: every note in a track inherits one label.
"""
from __future__ import annotations

from dataclasses import dataclass

_LABELS: dict[int, tuple[str, ...]] = {
    2: ("S", "B"),
    3: ("S", "A", "B"),
    4: ("S", "A", "T", "B"),
}


@dataclass(frozen=True)
class TrackStat:
    track_id: int
    mean_pitch: float
    min_pitch: int


def label_tracks(stats: list[TrackStat]) -> dict[int, str]:
    """Map each track_id to its S/A/T/B label. ``stats`` must have 2-4 entries
    (1-track and >4-track pieces are deleted before this pass -- spec S1)."""
    n = len(stats)
    assert n in _LABELS, (
        f"voice labelling needs 2-4 tracks, got {n}; delete 1-track and >4-track "
        f"pieces in the scope pass before voicing (spec S1/S4)")
    # high -> low by (mean, min pitch); deterministic tie-break, no RNG.
    ordered = sorted(stats, key=lambda s: (s.mean_pitch, s.min_pitch), reverse=True)
    labels = _LABELS[n]
    out = {st.track_id: labels[i] for i, st in enumerate(ordered)}
    assert len(out) == n, "duplicate track_id in stats -- tracks must be distinct"
    return out
