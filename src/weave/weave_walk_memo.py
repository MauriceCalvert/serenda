# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The MEMOS one episode's frame carries (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.20 C2): pure reads
of the frame, filled on first use and read back -- never a decision. ``fits``: the reachable set's figure verdicts
(``weave_walk_fits``), keyed on everything the verdict reads; ``pitches``: a position sounded at an onset
(``weave_walk_seat.pitch_of``), a pure function of the frame's key and slots; ``spelt``: a walk note's spelling verdict
before its next note, and its slot's start (``weave_walk_spell``, C6). A frame is built once per episode
(``weave_walk_frame_build.frame_for``), so a memo never outlives the frame whose reads it holds.
"""
from dataclasses import dataclass, field
from fractions import Fraction


@dataclass  # L022-exempt: the memo of one episode's pure reads, local to its frame (as ``FaultReader`` is)
class WalkMemo:
    fits: dict[tuple, bool] = field(default_factory=dict)
    pitches: dict[tuple[int, Fraction], int] = field(default_factory=dict)
    spelt: dict[tuple, tuple[bool, Fraction]] = field(default_factory=dict)      # C6: a walk note's pass-1 verdict
