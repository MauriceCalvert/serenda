"""Bach's SUBJECT ENDINGS: the scale degree each imitated subject's LAST note sounds, by the degree it OPENED on
(operator ruling E1, 2026-09-29: the library draws its final degree from Bach's FULL subject endings by opening
degree, over all seven degrees, so a library subject may end off the final chord). The loader, which serves
these shares over the degrees its caller admits (the library admits all seven), is counterpoint.subject_endings;
the miner is tools/research/mine_subject_openings.py, which writes this census as the
`endings` section of data/mined/_corpus/subject_spin.yaml, beside the spin census of the same subjects.

POPULATION: the spin census's (subject_quality_first.md P4) -- the voice-faithful mine's IMITATED openings,
each subject part's single line from its first attack to the answer's first onset (answer_onset). The LAST
note is the line's last note before answer_onset, read UNCAPPED (extract_subject_extent.subject_ending), so a
subject longer than the spin census's 16-note cap still ends on its own last note. A subject whose single line
stops before the answer (a chord, or an attack under a held note) has no known end: it is skipped and
counted, never defaulted.

DEGREES are 1-based scale degrees of the subject's own key, read by LETTER from the C major / A minor
spelling, so a minor key's raised leading note is degree 7 as its natural one is: (diatonic position - the
tonic's letter) mod 7, plus 1.

THE TABLE: `by_opening[d0][d]` counts the subjects opening on degree d0 that end on degree d, every d0 and d
in 1..7 written, zeros included, so the loader can refuse a missing cell; `subjects` is their sum and
`skipped` the counted skips.
"""
from collections import Counter
from collections.abc import Sequence

from analysis.device.extract_countersubject_io import _flow, _quoted
from analysis.device.extract_countersubject_streams import _LETTER_OF_PC
from analysis.device.extract_subject_openings import SubjectOpening
from common.constants import DIATONIC_DEGREE_COUNT, HEAD_IMITATED
from corpus.tools.subject_extract import TARGET_PC

_DEGREES: range = range(1, DIATONIC_DEGREE_COUNT + 1)
_SKIP_UNENDED: str = "the subject part's single line stops before the answer"

ENDINGS_POPULATION: str = (
    "the imitated openings of subject_heads.yaml (the spin census's subjects): each subject's LAST note is its "
    "part's single-line note last before answer_onset, read uncapped; a line stopping before the answer is "
    "skipped and counted; degrees 1..7 of the subject's own key, read by letter (a raised leading note is 7)")
ENDINGS_HEADER: tuple[str, ...] = (
    "# endings: J.S. Bach's SUBJECT ENDINGS (operator ruling 2026-09-29) -- by_opening[d0][d] counts the",
    "# imitated subjects opening on scale degree d0 whose last note before the answer is degree d. The library",
    "# draws its final degree from its opening degree's row over all seven degrees (ruling E1)",
    "# (counterpoint.subject_endings); every cell is written, zeros included.")


def _degree(position: int, mode: str) -> int:
    """The 1-based scale degree of a diatonic *position* in C major / A minor letters."""
    return (position - _LETTER_OF_PC[TARGET_PC[mode]]) % DIATONIC_DEGREE_COUNT + 1


def endings_census(openings: Sequence[SubjectOpening]) -> dict[str, object]:
    """Every imitated subject's (opening degree, ending degree), counted; the unended ones skipped."""
    imitated: list[SubjectOpening] = [o for o in openings if o.selection == HEAD_IMITATED]
    pairs: Counter[tuple[int, int]] = Counter(
        (_degree(o.notes[0].pos, o.mode), _degree(o.ending.pos, o.mode)) for o in imitated if o.ending is not None)
    unended: int = sum(1 for o in imitated if o.ending is None)
    return {"subjects": sum(pairs.values()), "skipped": {_SKIP_UNENDED: unended} if unended else {},
            "by_opening": {d0: {d: pairs[(d0, d)] for d in _DEGREES} for d0 in _DEGREES}}


def emit_endings(census: dict[str, object]) -> list[str]:
    """The census as the YAML `endings` section, its comment header first."""
    by_opening: dict[int, dict[int, int]] = census["by_opening"]
    return [*ENDINGS_HEADER, "endings:", f"  subjects: {census['subjects']}",
            f"  skipped: {_flow(census['skipped'])}", "  by_opening:",
            *(f"    {d0}: {_flow(row)}" for d0, row in by_opening.items())]


def population_line() -> str:
    """The spin table's meta line naming this section's population."""
    return f"  endings_population: {_quoted(ENDINGS_POPULATION)}"
