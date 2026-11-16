"""The EPISODE DOOR: one imitative episode realised at plan time (M3a, output/nvoice_parts/m3/design.md S3.5).

`planner.episode_cascades` realises every episode of a block-path plan over the stamps (rendered at plan time by the
body's own renderers) and the earlier episodes' doors, in time order, as a later layer reads earlier FIXED layers;
`planner.episode_lines` stores one `EpisodeLine` per episode on `FormalPlan.episode_lines`; the compose's emitter
(`driver_pipeline`) writes each door's trace lines and notes where today's render order puts them. Plain frozen
data (L022): no renderer type crosses into `common`.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain_note import Note

# A voice -> MIDI map as its items, in the order the reader built it (an episode reads its seam maps by
# iteration, so the order is part of the input, and a tuple keeps the door hashable and frozen).
VoicePitches = tuple[tuple[int, int], ...]
# One voice's opening in the next stamp: (voice, first pitch, second pitch or None, the key its first is spelled in).
OpeningRow = tuple[int, int, int | None, str]


@dataclass(frozen=True)
class EpisodeSeams:
    """What an episode read of its neighbours (`driver_pipeline.episode_seam_inputs`): the planned pair's last
    common vertical before it and first in the next stamp (#0008), each voice's own planned pitch either side
    (#0518), each voice's opening in the next stamp (the entry-seam law), and the sounding notes within a bar either
    side (the seam clash, plan_execute.md S7.4.1 (B)/(D)). The emitter's tripwire recomputes it over the sounding
    surface and asserts it equal (L030)."""
    prev_seam: VoicePitches | None
    next_seam: VoicePitches | None
    arrival: VoicePitches
    departure: VoicePitches
    entry_seam: tuple[OpeningRow, ...]
    neighbours: tuple[Note, ...]


@dataclass(frozen=True)
class EpisodeLine:
    """One episode, realised: its bar and window [onset, end), its finalised notes in NON-DECREASING (onset, voice)
    order (a Device D chord is two notes on one key, so the order is never strict), its free tail's span, what it
    read of its neighbours, and the trace lines its render wrote."""
    start_bar: int
    onset: Fraction
    end: Fraction
    notes: tuple[Note, ...]
    tail_span: tuple[Fraction, Fraction] | None
    seams: EpisodeSeams
    trace: tuple[str, ...]

    def __post_init__(self) -> None:
        assert self.start_bar >= 1, f"an episode door at bar {self.start_bar}: bars are 1-based"
        assert self.onset < self.end, (
            f"episode door at bar {self.start_bar}: window [{self.onset}, {self.end}) is empty")
        outside = [(n.onset, n.voice) for n in self.notes
                   if not (self.onset <= n.onset and n.onset + n.duration <= self.end)]
        assert not outside, (
            f"episode door at bar {self.start_bar}: notes {outside[:4]} lie outside [{self.onset}, {self.end}) "
            f"(R016): the episode owns its window and nothing past it")
        keys = [(n.onset, n.voice) for n in self.notes]
        assert keys == sorted(keys), (
            f"episode door at bar {self.start_bar}: notes are not in non-decreasing (onset, voice) order; the stage "
            f"stores them stably sorted")
