"""The tonal BANDS -- the journey and the harmonic grid (annotation.md S5a).

Four per unit (E004): positive/negative technical (the fold tiles the grid; a
mis-merged fold is rejected) and positive/negative musical (a real journey reads
as a journey; a chord line that hides Bach's doubled-run measurement is rejected).
"""

from dataclasses import replace
from fractions import Fraction

import pytest

from annotation import tonal_bands, validate, vocab
from annotation.model import Band
# `validate` is imported as a MODULE, never `from ... import check_annotation`:
# pytest.ini collects `check_*` functions, so importing the name by hand would
# make the validator itself a collected test with an unresolvable fixture.
from common.testing.dto_builders import a_grid, a_slot
from tests.annotation_fixtures import (
    build_sample_annotation,
    sample_brief,
    sample_plan,
)

_f = Fraction

# The four qualities the prelude's S18 draw actually emits, rooted on C / G / D.
_C_MAJ:   frozenset[int] = frozenset({0, 4, 7})
_G_DOM7:  frozenset[int] = frozenset({7, 11, 2, 5})
_D_MIN7:  frozenset[int] = frozenset({2, 5, 9, 0})
_B_HALF:  frozenset[int] = frozenset({11, 2, 5, 9})


# --- chord naming ---------------------------------------------------------


def check_chord_name_spells_each_quality() -> None:
    """POSITIVE TECHNICAL: a quality is recovered from pcs and spelt, not restated."""
    assert vocab.chord_name(root_pc=0, pcs=_C_MAJ) == "C"
    assert vocab.chord_name(root_pc=7, pcs=_G_DOM7) == "G7"
    assert vocab.chord_name(root_pc=2, pcs=_D_MIN7) == "Dm7"
    assert vocab.chord_name(root_pc=11, pcs=_B_HALF) == "Bm7b5"
    assert vocab.chord_name(root_pc=9, pcs=frozenset({9, 0, 4})) == "Am"


def check_chord_name_admits_an_unnameable_chord() -> None:
    """NEGATIVE TECHNICAL: a chord matching no template says so rather than
    printing a wrong name. The cadence and dominant-prep paths build these."""
    assert vocab.chord_name(root_pc=0, pcs=frozenset({0, 1, 2, 6})) == "C?"


def check_chord_name_never_emits_a_roman_numeral() -> None:
    """POSITIVE MUSICAL: the band is checked by ear, so it is an ABSOLUTE name.
    CLAUDE.md forbids Roman numerals; the slot carries one and it must not leak."""
    slot = a_slot(root_pc=7, chord_pcs=_G_DOM7, numeral="V/V", local_key="C")
    label: str = vocab.chord_name(root_pc=slot.root_pc, pcs=slot.chord_pcs)
    assert label == "G7"
    assert slot.numeral not in label


# --- the fold -------------------------------------------------------------


def check_key_bands_merge_a_run_and_keep_its_extent() -> None:
    """POSITIVE TECHNICAL: consecutive slots in one key become ONE band whose end
    is the run's end -- the extent a `Mod` point mark cannot state."""
    grid = a_grid(slots=(
        a_slot(start=_f(0), end=_f(1), local_key="C"),
        a_slot(start=_f(1), end=_f(2), local_key="C"),
        a_slot(start=_f(2), end=_f(3), local_key="G"),
        a_slot(start=_f(3), end=_f(4), local_key="C"),
    ))
    bands: tuple[Band, ...] = tonal_bands.key_bands(grid=grid)
    assert [b.text for b in bands] == ["C major", "G major", "C major"]
    assert (bands[0].start, bands[0].end) == (_f(0), _f(2))
    assert (bands[1].start, bands[1].end) == (_f(2), _f(3))
    assert bands[-1].end == grid.slots[-1].end


def check_chord_bands_are_one_per_slot_and_never_merged() -> None:
    """NEGATIVE MUSICAL: a repeated chord must stay visible. #0290 measured our
    doubled-run rate at the top of Bach's range; merging would hide the finding."""
    grid = a_grid(slots=(
        a_slot(start=_f(0), end=_f(1), root_pc=0, chord_pcs=_C_MAJ),
        a_slot(start=_f(1), end=_f(2), root_pc=0, chord_pcs=_C_MAJ),
        a_slot(start=_f(2), end=_f(3), root_pc=0, chord_pcs=_C_MAJ),
    ))
    bands: tuple[Band, ...] = tonal_bands.chord_bands(grid=grid)
    assert len(bands) == 3, "a doubled run collapsed -- the repetition is now invisible"
    assert [b.text for b in bands] == ["C", "C", "C"]


def check_chord_bands_report_the_plan_not_the_surface() -> None:
    """POSITIVE MUSICAL: a planned seventh prints as a seventh even though #0291
    says the broken-chord renderer voices a plain triad. The band is the witness
    to that gap; an annotator reading the notes could never report it."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), root_pc=7, chord_pcs=_G_DOM7),))
    assert tonal_bands.chord_bands(grid=grid)[0].text == "G7"


def check_bands_refuse_an_empty_grid() -> None:
    """NEGATIVE TECHNICAL: no grid is not an empty journey, it is a broken plan."""
    empty = a_grid(slots=())
    with pytest.raises(AssertionError, match="empty"):
        tonal_bands.key_bands(grid=empty)
    with pytest.raises(AssertionError, match="empty"):
        tonal_bands.chord_bands(grid=empty)


# --- the validator's reject fixtures (E007) -------------------------------


def check_real_annotation_bands_are_valid() -> None:
    """POSITIVE: the built annotation's bands tile its own plan."""
    violations: list[str] = validate.check_annotation(
        annotation=build_sample_annotation(), plan=sample_plan(), brief=sample_brief(),
    )
    assert violations == [], violations


@pytest.mark.parametrize(
    "mutate,expected",
    [
        (lambda bs: bs[1:],                                    "start at"),
        (lambda bs: bs[:-1],                                   "end at"),
        (lambda bs: (replace(bs[0], end=bs[0].end - _f(1, 2)),) + bs[1:], "gap/overlap"),
        (lambda bs: (replace(bs[0], end=bs[0].end + _f(1, 2)),) + bs[1:], "gap/overlap"),
    ],
    ids=["late-start", "short-end", "gap", "overlap"],
)
def check_a_broken_chord_line_is_rejected(mutate, expected: str) -> None:
    """NEGATIVE: a chord line that does not tile is refused. Untiled, every label
    after the fault prints under the wrong bar while the page still looks right --
    which is why this is the property worth checking."""
    annotation = build_sample_annotation()
    broken = replace(annotation, chords=tuple(mutate(annotation.chords)))
    violations: list[str] = validate.check_annotation(
        annotation=broken, plan=sample_plan(), brief=sample_brief(),
    )
    assert any(expected in v for v in violations), violations


def check_a_merged_chord_line_is_rejected() -> None:
    """NEGATIVE: one band per slot is a counted invariant, so a fold that merged
    two chords is caught even when the merged line still tiles perfectly."""
    annotation = build_sample_annotation()
    chords = annotation.chords
    merged = (replace(chords[0], end=chords[1].end),) + chords[2:]
    violations: list[str] = validate.check_annotation(
        annotation=replace(annotation, chords=merged), plan=sample_plan(),
        brief=sample_brief(),
    )
    assert any("one band per slot" in v for v in violations), violations
