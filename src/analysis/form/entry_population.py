"""WHICH `tTheme` rows are ENTRIES, and at what confidence -- the population, stated once.

Every spacing number this campaign reports depends on this answer, and the answer is not
one set: the corpus states a head restatement at two confidences, and the two populations
disagree by a factor of three (the inventions carry 55 exact entry rows and 486 contour
ones). So both series are always carried, the `exact` flag is DERIVED from (role,
confidence) rather than thresholded here, and which one a genre draws from is a ruling
recorded in the artefact -- never a default this module picks.

The flag's rule, from the corpus's own writer (`corpus.tools.canonical.interpret_theme`):

  * `head` (0.9) -- the movement's stated subject, exact by definition;
  * `answer` (0.5) -- the FIRST restatement in another actuator, an entry whatever it
    matched, so the 0.5 encodes the structural claim and not the match quality;
  * `ritornello` (0.5) -- likewise: `interpret_theme_verify.returns` promotes only rows whose
    quality is `exact`, and `RETURN_CONF` records the claim;
  * `subject` -- 0.85 is the exact match, 0.5 the contour one. This is the only role whose
    confidence discriminates, and it is the whole exact/contour split.

`countersubject` (0.3) and `episode` (0.4) are not entries and are refused if passed.

TWO ROWS AT ONE OFFSET ARE ONE ENTRY. A head sounding in both actuators at the same moment
is parallel thirds, not two entries (BWV 785 is the case); merging them is a measurement
decision and its count is reported so a reader can undo it.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from analysis.form.beat_grid import as_fraction
from corpus.tools.canonical.interpret_theme import ENTRY_ROLES

# One home for the role vocabulary: the corpus's own entry roles plus the movement's head.
POPULATION_ROLES: frozenset[str] = ENTRY_ROLES | {"head"}
# The confidences the corpus writes on those roles. A value outside this is a schema drift
# and is refused rather than bucketed, exactly as `cadence_mine` refuses an unknown type.
_CONFIDENCES: frozenset[float] = frozenset({0.5, 0.85, 0.9})
_EXACT_SUBJECT_CONFIDENCE: float = 0.85
_EXACT_BY_ROLE: frozenset[str] = frozenset({"head", "answer", "ritornello"})


@dataclass(frozen=True)
class Entry:
    """One entry: where it starts, who sounds it, and how the corpus knows."""
    off_lo: Fraction
    actuator: "int | None"
    role: str
    exact: bool
    in_sequence: bool


def bar_of(*, off_lo: Fraction, bar_length: Fraction) -> int:
    """The 1-based bar an offset falls in. Offsets are movement-relative to the NOTATED
    start, so this is exact even under an anacrusis (#0225)."""
    assert bar_length > 0, f"bar length must be positive, got {bar_length}"
    return int(off_lo // bar_length) + 1


def _inside(runs: tuple[tuple[int, int, int], ...], bar: int) -> bool:
    return any(first <= bar < first + length for first, length, _step in runs)


def entries_from_rows(*, rows: list[tuple[float, "int | None", str, float]],
                      runs: tuple[tuple[int, int, int], ...],
                      bar_length: Fraction) -> tuple[Entry, ...]:
    """`(off_lo, actuator, role, confidence)` rows -> the movement's entries, in order."""
    out: list[Entry] = []
    for off_lo, actuator, role, confidence in sorted(rows, key=lambda r: (r[0], r[1] or 0)):
        assert role in POPULATION_ROLES, (
            f"role {role!r} at offset {off_lo} is not an entry role {sorted(POPULATION_ROLES)}; "
            f"countersubject and episode rows are a different question")
        assert confidence in _CONFIDENCES, (
            f"confidence {confidence!r} on a {role!r} row is outside the corpus's set "
            f"{sorted(_CONFIDENCES)}; the schema and this mine disagree")
        offset: Fraction = as_fraction(off_lo)
        if out and out[-1].off_lo == offset:
            continue                       # the same moment in a second actuator: one entry
        out.append(Entry(
            offset, actuator, role,
            role in _EXACT_BY_ROLE or confidence == _EXACT_SUBJECT_CONFIDENCE,
            _inside(runs, bar_of(off_lo=offset, bar_length=bar_length))))
    return tuple(out)
