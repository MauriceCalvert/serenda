"""The locally-complete quality palette, derived and reproduced (quality_layering.md Phase A).

`locally_complete_qualities` is the vocabulary the chord-quality draw is allowed to choose
from -- the diatonic triad and its diatonic seventh, less every dependency-creating chord
the neighbour-blind draw cannot legally place (quality_layering.md sections 3-4). It is
DERIVED (third-stacked within each scale form, classified against the chord templates), so
the tests here pin it to the ruled section-4 table and, crucially, ship the rejections that
make the derivation falsifiable: the dependency-seventh gate must actually remove `dom7` and
`halfdim7` where they are borrowed rather than diatonic.
"""

from pathlib import Path

import pytest

from theory.chord_spelling import QUALITIES
from theory.locally_complete import locally_complete_qualities
from planner.quality_table import load_quality_table

_ARTEFACT: Path = (
    Path(__file__).resolve().parents[1]
    / "data" / "mined" / "_corpus" / "chord_quality.yaml"
)

# The ruled table (quality_layering.md section 4), keyed (mode, degree). This is the LC set
# AS THE DRAW SEES IT -- after intersection with the emittable vocabulary -- so `augmented`
# (minor 3) and the minmaj7/augmaj7 the vocabulary cannot spell are already absent.
_LC_TABLE: dict[tuple[str, int], frozenset[str]] = {
    ("major", 1): frozenset({"major", "major7"}),
    ("major", 2): frozenset({"minor", "minor7"}),
    ("major", 3): frozenset({"minor", "minor7"}),
    ("major", 4): frozenset({"major", "major7"}),
    ("major", 5): frozenset({"major", "dom7"}),
    ("major", 6): frozenset({"minor", "minor7"}),
    ("major", 7): frozenset({"diminished", "halfdim7"}),
    ("minor", 1): frozenset({"minor", "minor7"}),
    ("minor", 2): frozenset({"diminished", "halfdim7", "minor", "minor7"}),
    ("minor", 3): frozenset({"major", "major7"}),
    ("minor", 4): frozenset({"minor", "minor7", "major"}),
    ("minor", 5): frozenset({"minor", "minor7", "major", "dom7"}),
    ("minor", 6): frozenset({"major", "major7", "diminished"}),
    ("minor", 7): frozenset({"major", "dom7", "diminished", "dim7"}),
}


def check_derivation_reproduces_the_ruled_table() -> None:
    """The derived palette, restricted to what the mine attests the draw can emit, is
    exactly the ruled section-4 table -- on every one of the fourteen diatonic slots."""
    if not _ARTEFACT.is_file():
        pytest.skip(f"mined artefact absent: {_ARTEFACT}")
    emittable = set(load_quality_table(path=_ARTEFACT).qualities)
    for (mode, degree), expected in sorted(_LC_TABLE.items()):
        got = locally_complete_qualities(mode=mode, degree=degree) & emittable
        assert got == expected, (
            f"LC({mode}, {degree}) projected onto the emittable vocabulary is "
            f"{sorted(got)}, not the ruled {sorted(expected)}")


def check_the_dependency_seventh_gate_removes_a_borrowed_dom7() -> None:
    """THE REJECT FIXTURE for the dom7 gate: a `dom7` on major IV (V7/bVII, an applied
    dominant) is a dependency chord and must NOT be locally complete. Its diatonic home --
    the dominant seventh on V -- must still carry it, or the gate is a blanket ban."""
    assert "dom7" not in locally_complete_qualities(mode="major", degree=4)
    assert "dom7" not in locally_complete_qualities(mode="minor", degree=4)
    assert "dom7" in locally_complete_qualities(mode="major", degree=5)
    assert "dom7" in locally_complete_qualities(mode="minor", degree=5)
    assert "dom7" in locally_complete_qualities(mode="minor", degree=7)


def check_the_dependency_seventh_gate_removes_a_borrowed_halfdim7() -> None:
    """THE REJECT FIXTURE for the halfdim7 gate: the raised-6 melodic form spells a
    `halfdim7` on minor vi/vii, a borrowed colour that must NOT be locally complete. Its
    diatonic homes -- the leading-tone halfdim7 in major and the supertonic halfdim7 in
    minor -- keep it."""
    assert "halfdim7" not in locally_complete_qualities(mode="minor", degree=6)
    assert "halfdim7" not in locally_complete_qualities(mode="minor", degree=7)
    assert "halfdim7" in locally_complete_qualities(mode="major", degree=7)
    assert "halfdim7" in locally_complete_qualities(mode="minor", degree=2)


def check_a_major_tonic_admits_no_mode_contradicting_quality() -> None:
    """THE REJECT FIXTURE for the reported fault (bar 2, prelude_C_1000): the tonic of a
    MAJOR key is locally complete only as its major triad or major seventh. Every
    mode-contradicting quality -- the minor tonic that fired `chord_not_stated` among them
    -- is absent, so the draw cannot stamp one."""
    lc = locally_complete_qualities(mode="major", degree=1)
    for forbidden in ("minor", "minor7", "diminished", "halfdim7", "dom7"):
        assert forbidden not in lc, f"major tonic must not admit {forbidden!r}"
    assert lc & QUALITIES == lc, "the derived palette must name only known qualities"


def check_augmented_and_minmaj7_are_dropped_as_out_of_vocabulary() -> None:
    """The harmonic-minor III+ (augmaj7) and i7 (minmaj7) have no template, so they are
    dropped; the surviving augmented triad on minor 3 falls out only on the emittable
    intersection. This documents WHY the raw derivation and the table differ there."""
    raw = locally_complete_qualities(mode="minor", degree=3)
    assert "augmented" in raw, "minor III is an augmented triad in harmonic minor"
    assert "augmented" not in _LC_TABLE[("minor", 3)]
