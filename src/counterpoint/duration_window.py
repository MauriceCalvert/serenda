# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Corpus-grounded fractional-relation duration model (design S3).

The legal duration set is a pure function of two parameters plus the metre:

    legal_durations(longest, ratiospan):
        shortest = longest * ratiospan          # the grid unit = the shortest note
        return [k * shortest for k in 1 .. (longest / shortest)]

The two parameters are CORPUS FACTS, not authored numbers. The measured subject mix
(data/counterpoint/subject_geometry.yaml `timing`) is ~42% 1/16, 35% 1/8, 11% 1/4,
3% 1/2, nothing on-grid shorter than 1/16, minims rare and positional. So
(longest=1/4, ratiospan=1/4) -> shortest 1/16, grid 1/16, legal {1/16, 1/8, 3/16, 1/4}
is the corpus window: it covers the bulk of subject note values and excludes the
off-grid 3/32 and the 1/32 that is an ornament, not a subject value. This replaces the
authored CS_MIN_NOTE_DURATION floor -- the grid FALLS OUT of the corpus, not asserted.

The per-voice note-value MIXES (CORPUS_NOTE_VALUE_SHARE soprano, CS_NOTE_VALUE_SHARE
bass) are LOADED from that same measured YAML below -- one source of truth, regenerated
by tools/corpus/build_subject_geometry.py, never hand-transcribed.
"""

from dataclasses import dataclass
from fractions import Fraction

import yaml

from common.constants import _ROOT

# The note-value mixes are LOADED, not authored: the single source of truth is the measured
# subject geometry (tools/corpus/build_subject_geometry.py -> this YAML). CORPUS_ is the
# SOPRANO/subject mix (its `timing` section), CS_ the BASS/lower-voice mix (its `bass`
# section) -- so the countersubject draws slower than the subject (the fast-bass fix) and
# neither is a hand-transcribed constant that can drift from the measurement.
_GEOMETRY_YAML = _ROOT / "data" / "counterpoint" / "subject_geometry.yaml"
# The on-grid note values the fixed 1/16 solve lattice can carry (k/16 for k in 1,2,4,8,16).
# The measured mix also holds off-grid 1/32, 1/64 and an 'irregular' bucket; those cannot sit
# on the grid, so they are dropped -- the draw only ever picks an on-grid value anyway.
_ONGRID_KEYS: dict[str, Fraction] = {
    "1/16": Fraction(1, 16), "1/8": Fraction(1, 8), "1/4": Fraction(1, 4),
    "1/2": Fraction(1, 2), "1": Fraction(1),
}


def _measured_share(doc: dict, section: str) -> dict[Fraction, float]:
    """The on-grid note-value share of *section* (`timing` or `bass`) of the geometry YAML."""
    assert section in doc, (
        f"{_GEOMETRY_YAML} has no `{section}` section; regenerate it with "
        f"tools/corpus/build_subject_geometry.py")
    dist: dict = doc[section]["note_value_class_share"]["distribution"]
    share: dict[Fraction, float] = {
        frac: dist[key]["share"] for key, frac in _ONGRID_KEYS.items() if key in dist
    }
    assert share, f"no on-grid note value in the `{section}` mix of {_GEOMETRY_YAML}"
    return share


def _load_mixes() -> tuple[dict[Fraction, float], dict[Fraction, float]]:
    assert _GEOMETRY_YAML.is_file(), (
        f"missing {_GEOMETRY_YAML}; the counterpoint note-value mixes load from it -- run "
        f"tools/corpus/build_subject_geometry.py to generate it")
    doc: dict = yaml.safe_load(_GEOMETRY_YAML.read_text(encoding="utf-8"))
    return _measured_share(doc, "timing"), _measured_share(doc, "bass")


CORPUS_NOTE_VALUE_SHARE, CS_NOTE_VALUE_SHARE = _load_mixes()

# The default corpus window: longest a crotchet, shortest a semiquaver. Drawn
# per D018 when the minim opening is wanted (longest mostly 1/4, occasionally
# 1/2); a fixed 1/4 is the deliberate corpus-informed exclusion of the minim
# opening (design S3).
DEFAULT_LONGEST: Fraction = Fraction(1, 4)
DEFAULT_RATIOSPAN: Fraction = Fraction(1, 4)


@dataclass(frozen=True)
class DurationWindow:
    """The legal duration set for a solve, as corpus-grounded fractional relations.

    `unit` is the grid cell (the shortest note); `max_cells` is the longest note in
    cells. Both voices draw from `cell_counts` with no further restriction -- rhythm
    is a relation, not a floor/cap/density rule.
    """
    longest: Fraction
    ratiospan: Fraction

    @property
    def unit(self) -> Fraction:
        """The grid cell = the shortest legal note = longest * ratiospan."""
        return self.longest * self.ratiospan

    @property
    def max_cells(self) -> int:
        """The longest note measured in grid cells = longest / shortest = 1/ratiospan."""
        ratio: Fraction = self.longest / self.unit
        assert ratio.denominator == 1, (
            f"duration window ({self.longest}, {self.ratiospan}) is off-grid: "
            f"longest/shortest = {ratio} is not integral. Pick a ratiospan that "
            f"divides the longest an integral number of times."
        )
        return int(ratio)

    @property
    def cell_counts(self) -> tuple[int, ...]:
        """The legal note lengths in cells: 1 .. max_cells. Always contiguous from 1,
        because legal = [k*shortest for k in 1..(longest/shortest)]; a gap of any
        length in this range is legal, which is why the grid gap constraint reduces
        to a single sustain-run cap (design S3 / model_grid)."""
        return tuple(range(1, self.max_cells + 1))

    @property
    def legal_durations(self) -> tuple[Fraction, ...]:
        """The legal note durations in whole-note units."""
        return tuple(k * self.unit for k in self.cell_counts)


def default_window() -> DurationWindow:
    """The corpus default window (1/4, 1/4) -> grid 1/16, legal {1/16..1/4}."""
    return DurationWindow(longest=DEFAULT_LONGEST, ratiospan=DEFAULT_RATIOSPAN)
