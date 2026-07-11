"""The ritornello movement plan type (the genre's whole-piece assembly).

`RitornelloPlan` is ritornello-specific: part A + part B segments plus the da-capo
replay window (bwv1054_genre.md S4). The shared engine renders its Segments; the
da-capo A B A-prime orchestration is the model's, not the engine's.
"""

from dataclasses import dataclass

from grammar.plan_types import Segment


@dataclass(frozen=True)
class RitornelloPlan:
    """The whole movement: part A segments, part B segments, and the da capo
    replay window. A-prime is an exact plan replay of the A segments shifted to
    `dacapo_start_bar` (bwv1054_genre.md S4): the same frozen Segments are
    re-rendered at the offset -- composition-level return, not a MIDI copy."""

    home_key: str
    a_segments: tuple[Segment, ...]   # R1..R5, bars 1..a_bars
    b_segments: tuple[Segment, ...]   # B1..B7
    dacapo_start_bar: int             # 1-based bar where A-prime begins
    total_bars: int                   # includes the engine-rendered final close
