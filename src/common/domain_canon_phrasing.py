# Degree convention: 1-based. Duration convention: whole-note units.

"""The PHRASING of a canon's dux (`docs/Tier3_Design/canon_engine.md` section 11.14): the plan
that gives a long strict body its phrases, its cadences, its entries and its register.

A preset opts in with a `phrasing:` block. Without one the span schedule draws a cell family per
span, which suits the corpus-length body it was built for (section 11.8). Over thirty bars the
same draw leaves the subject unheard past its first statement, so a phrased canon plans each key
station as phrases: the subject restated at every station arrival on its own degree, each
interior phrase entering on a stable degree at its register target, a thinned cadence bar closing
every phrase, and the target set by each phrase's formal role. All fields are hashable, so the
value rides the frozen `CanonSpec` (A009).
"""

from dataclasses import dataclass
from fractions import Fraction

_DEGREES_PER_OCTAVE: int = 7


@dataclass(frozen=True)
class CanonPhrasing:
    """One preset's phrase plan. `stable_degrees` are the local-key degrees a cadence arrival and a
    phrase entry may sound; `cadence_hold` is a fraction of the BAR, the shortest arrival a cadence
    bar holds; `entry_reach` is how many diatonic steps from its target a phrase entry may land;
    the three register values are diatonic offsets from the subject's own opening level."""

    phrase_bars: int
    stable_degrees: tuple[int, ...]
    cadence_hold: Fraction
    entry_reach: int
    register_home: int
    register_away: int
    register_climax: int

    def __post_init__(self) -> None:
        assert self.phrase_bars >= 3, (
            f"phrasing.phrase_bars must be >= 3 (a head, a continuation and a cadence bar), "
            f"got {self.phrase_bars}")
        assert 0 < self.cadence_hold < 1, (
            f"phrasing.cadence_hold is a fraction of the bar strictly between 0 and 1, got "
            f"{self.cadence_hold}")
        assert self.stable_degrees and all(
            1 <= d <= _DEGREES_PER_OCTAVE for d in self.stable_degrees), (
            f"phrasing.stable_degrees must be a non-empty list of degrees 1-7, got "
            f"{self.stable_degrees}")
        assert 0 <= self.entry_reach < _DEGREES_PER_OCTAVE, (
            f"phrasing.entry_reach must be 0-6 diatonic steps, got {self.entry_reach}")
