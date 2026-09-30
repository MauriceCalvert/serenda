# Degree convention: 1-based (tonic=1, leading tone=7)

"""Bach's subject-endings census (analysis.device.subject_endings_census; operator ruling 2026-09-29) over
hand-built openings: who enters it (the imitated subjects whose line reaches the answer), the degrees it reads
in major and minor, and the emitted section's round trip through the library's loader
(counterpoint.subject_endings)."""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from analysis.device.extract_subject_extent import HeadStart
from analysis.device.extract_subject_openings import OpeningNote, SubjectOpening
from analysis.device.subject_endings_census import emit_endings, endings_census
from common.constants import HEAD_IMITATED, HEAD_MELODY, HEAD_ONE_PART, HEAD_START_DOWNBEAT
from counterpoint.subject_endings import read_endings

# Diatonic positions in C major / A minor letters: C4 = 28 (octave 4 * 7), so A4 = 33 and G4 = 32.
_C4, _E4, _G4, _A4, _B4 = 28, 30, 32, 33, 34


def _note(pos: int, at: int) -> OpeningNote:
    return OpeningNote(onset=Fraction(at, 16), end=Fraction(at + 1, 16), midi=60, pos=pos, value=Fraction(1, 16))


def _opening(first: int, last: int | None, *, mode: str = "major", selection: str = HEAD_IMITATED) -> SubjectOpening:
    """An opening on position *first* whose subject ends on position *last* (None: its end is unknown)."""
    notes = (_note(first, 0), _note(first + 1, 1), _note(first + 2, 2))
    return SubjectOpening(bwv="0", title="fixture", selection=selection, part_ordinal=1, parts=2, notes=notes,
                          values=tuple(n.value for n in notes), answer_onset=Fraction(1), mode=mode,
                          start=HeadStart(offset=Fraction(0), metre=(4, 4), cls=HEAD_START_DOWNBEAT),
                          ending=None if last is None else _note(last, 15), close=None)


def check_the_census_counts_opening_and_ending_degrees_in_the_subjects_own_key() -> None:
    """C major: C..G twice (in any octave) is 1 -> 5, G..B is 5 -> 7. A minor: A..E is 1 -> 5 and E..G is
    5 -> 7 -- the letter G, raised or not, is the minor key's leading note."""
    census = endings_census([_opening(_C4, _G4), _opening(_C4, _G4 + 7), _opening(_G4, _B4),
                             _opening(_A4, _E4 + 7, mode="minor"), _opening(_E4, _G4, mode="minor")])
    cells = {(d0, d): n for d0, row in census["by_opening"].items() for d, n in row.items() if n}
    assert cells == {(1, 5): 3, (5, 7): 2} and census["subjects"] == 5


def check_only_imitated_subjects_with_a_known_end_enter_and_the_rest_are_counted() -> None:
    """MUST-REJECT: a melody or one-part opening never enters; an imitated subject whose line stops before
    the answer is skipped and counted, never defaulted to its last read note."""
    census = endings_census([_opening(_C4, _G4), _opening(_C4, _G4, selection=HEAD_MELODY),
                             _opening(_C4, _G4, selection=HEAD_ONE_PART), _opening(_C4, None)])
    assert census["subjects"] == 1 and census["by_opening"][1][5] == 1
    assert list(census["skipped"].values()) == [1]
    assert endings_census([_opening(_C4, _G4)])["skipped"] == {}


def check_every_cell_is_written_and_the_section_reads_back_through_the_loader(tmp_path: Path) -> None:
    census = endings_census([_opening(_C4, _G4), _opening(_G4, _B4), _opening(_C4, None)])
    assert all(set(row) == set(range(1, 8)) for row in census["by_opening"].values())
    assert set(census["by_opening"]) == set(range(1, 8))
    path = tmp_path / "subject_spin.yaml"
    path.write_text("\n".join(["meta:", "  corpus: {}", "spin:", "  3: {}", *emit_endings(census)]) + "\n",
                    encoding="utf-8")
    assert read_endings(path) == census["by_opening"]
