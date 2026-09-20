# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The FIGURE of a model piece, and the LINE planned from it (see common.domain facade).

A Form that follows a model draws its figuration from the model's own tiles (`docs/Tier3_Design/cello_prelude.md`
S8.14): `PlanTemplate` is one of them as a line draws it -- its onsets in the model's currency and each note as a
diatonic step above the tile's chord root (the lowest 0-6 steps up); `PlanFigure` is the model's whole vocabulary
with the counts of how its tiles move from one to the next. `LineNote` is one note of the line planned from it:
natural pitch and degree, spelled against the grid only when the line is emitted.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.constants import FULL_MIDI_RANGE

FIGURE_CONTEXTS = ("same_root", "root_change_bass_held", "root_change_bass_moves")
FIGURE_PLACES = ("bar_line", "inside")
FIGURE_MOVES = ("exact_repeat", "refit", "new_shape")
_DIATONIC_STEPS = 7
_DEGREES = range(1, _DIATONIC_STEPS + 1)


@dataclass(frozen=True)
class PlanTemplate:
    """One of the model's tiles: its phase type, whether it opened its bar, its onsets (currency units from
    the tile's start) and each note's diatonic step above the tile's root. No onsets is a silent tile."""
    phase:     str
    opens_bar: bool
    onsets:    tuple[Fraction, ...]
    offsets:   tuple[int, ...]

    def __post_init__(self) -> None:
        assert len(self.onsets) == len(self.offsets), f"a template has {self.onsets} onsets for {self.offsets} notes"
        assert all(a < b for a, b in zip(self.onsets, self.onsets[1:])) and all(o >= 0 for o in self.onsets), (
            f"a template's onsets {self.onsets} must rise from the tile's start")
        assert not self.offsets or 0 <= min(self.offsets) < _DIATONIC_STEPS, (
            f"a template's lowest note sits 0-6 steps above its root, got {self.offsets}")


@dataclass(frozen=True)
class PlanFigure:
    """The model's figure: the WINDOW a tile fills (whole notes), the CURRENCY its onsets count, how its tiles
    moved (`moves[context][place][move]`, the FIGURE_* names) and its templates in order."""
    window:    Fraction
    currency:  Fraction
    moves:     tuple[tuple[str, str, str, int], ...]
    templates: tuple[PlanTemplate, ...]

    def __post_init__(self) -> None:
        assert self.window > 0 and self.currency > 0 and (self.window / self.currency).denominator == 1, (
            f"a figure window of {self.window} must hold a whole number of {self.currency} currency notes")
        assert {(c, p, m) for c, p, m, _n in self.moves} == {
            (c, p, m) for c in FIGURE_CONTEXTS for p in FIGURE_PLACES for m in FIGURE_MOVES} and all(
            type(n) is int and n >= 0 for *_k, n in self.moves), f"the figure's moves {self.moves} are not a count table"
        assert self.templates, "a figure needs at least one template"

    def counts(self, *, context: str, place: str) -> dict[str, int]:
        return {m: n for c, p, m, n in self.moves if (c, p) == (context, place)}

    def windows_per_bar(self, bar_length: Fraction) -> int:
        """How many figure windows this figure tiles a bar into -- BWV 1007's two half bars, BWV 1009's
        three beats. It is the grain the bass's clock counts (S14) and the grain the SOPRANO is planned
        at, one roof to each window (S19)."""
        found = bar_length / self.window
        assert found.denominator == 1 and found >= 1, (
            f"a {bar_length} bar does not hold a whole number of {self.window} figure windows")
        return int(found)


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
