# Degree convention: 1-based (tonic=1, leading tone=7)

"""The LINE a solo line plans, note by note (see common.domain facade).

`LineNote` is one note of the planned line: natural pitch and degree, spelled against the grid only when the line
is emitted. The passage engine writes it (`solo_line_passage`); the plan carries it (`PlanSpans.line`,
`FormalPlan.line`) and the Form's render emits it. The module was `domain_figure`, named for the model figure; that
figure, its templates and their move counts left with the weave, and the module took the name of what it holds
(`docs/Tier3_Design/cello_prelude_passage.md` S5.5, S7.11 commit 9).
"""
from dataclasses import dataclass
from fractions import Fraction

from common.constants import FULL_MIDI_RANGE

_DIATONIC_STEPS = 7
_DEGREES = range(1, _DIATONIC_STEPS + 1)


@dataclass(frozen=True)
class LineNote:
    """One planned note of the line: onset and duration (whole notes), NATURAL pitch and scale degree (1-7) in
    its bar's local key -- the grid raises what its chord declares when the line is spelled."""
    onset:    Fraction
    duration: Fraction
    midi:     int
    degree:   int

    def __post_init__(self) -> None:
        assert self.onset >= 0 and self.duration > 0, f"a line note at {self.onset} lasting {self.duration}"
        assert FULL_MIDI_RANGE[0] <= self.midi <= FULL_MIDI_RANGE[1] and self.degree in _DEGREES, (
            f"a line note's pitch {self.midi} / degree {self.degree}")
