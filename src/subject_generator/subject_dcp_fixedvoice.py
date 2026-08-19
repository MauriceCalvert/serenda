"""``FixedVoice`` -- one solved-against voice's fixed contour (the solver's input).

Extracted from ``subject_generator.solver_seam`` (retirement Phase 2) so the DCP
bridge can name the type without importing the OLD solver core. It is a pure
stdlib dataclass; ``solver_seam`` re-imports it here so every existing
``from subject_generator.solver import FixedVoice`` keeps resolving unchanged.
"""
import dataclasses
from fractions import Fraction


@dataclasses.dataclass(frozen=True)
class FixedVoice:
    degrees: list[int]
    durations: list[Fraction]
    onsets: list[Fraction]
    distance: int
    consonance_only: bool = False
    # #0028 ask 1: the voice's explicit pitch-level contour. When present,
    # the solver couples the solved voice against this voice at the
    # REALISED pitch level over the union of common offsets (not just the
    # solved voice's strong-beat attacks, %7) -- catching a solved-voice
    # attack during a sustained note and the realised octave. Empty keeps
    # the legacy degree-class strong-beat coupling only (byte-identical).
    pitch_levels: list[int] = dataclasses.field(default_factory=list)
