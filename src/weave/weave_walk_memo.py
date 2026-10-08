# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The MEMO one episode's frame carries (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.20 C2): a pure
read of the frame, filled on first use and read back -- never a decision. ``pitches``: a position sounded at an
onset (``weave_walk_seat.pitch_of``), a pure function of the frame's key and slots. A frame is built once per
episode (``weave_walk_frame_build.frame_for``), so the memo never outlives the frame whose reads it holds.
"""
from dataclasses import dataclass, field


@dataclass  # L022-exempt: the memo of one episode's pure reads, local to its frame (as ``FaultReader`` is)
class WalkMemo:
    pitches: dict[tuple[int, int], int] = field(default_factory=dict)      # (position, onset ticks) -> pitch
