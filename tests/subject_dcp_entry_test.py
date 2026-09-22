"""Tests for the lean catalogue entry writer (subject_dcp_entry).

The entry persists the primary material + the search verdicts and NOTHING
derived-and-bulky. The falsifiers: the derived cell tables never appear, and the
subject is written once (no nested-block / flat-key duplication).
"""
from fractions import Fraction

from subject_generator.subject_dcp_entry import CatalogueEntry
from subject_generator.subject_dcp_format import format_entry

_Q = [Fraction(1, 4)] * 8


def _entry(**over) -> CatalogueEntry:
    base = dict(
        metre=(4, 4), bars=2, harmonic_rhythm="half_bar", mode="minor",
        home_key="Cm", seed=7, opening_degree=1,
        subject_degrees=[1, 3, 5, 3, 6, 5, 3, 1], subject_durations=_Q,
        subject_pitch_levels=[0, 2, 4, 2, 5, 4, 2, 0],
        cs_degrees=[1, 1, 1, 1, 1, 1, 1, 1], cs_durations=_Q,
        cs_pitch_levels=[0] * 8,
        subject_alteration=None, cs_alteration=None, kopfmotiv_notes=4,
        # The composer's own spin boundary, stored beside the head (#0496): an 8-note
        # subject with a 4-note head, a 3-note spin and a 1-note close -- the shape the
        # composer actually builds, which the old proportional re-guess did not preserve.
        fortspinnung_notes=7,
        cs_rhythm_changes=3, cs_dovetail=5, harmonic_skeleton=["i", "V"],
        certified_distances=(9, 11),
        shift_by_distance={9: 16, 11: 18},
        stretto_offsets=[("1", 0.82)], inversion_stretto_offsets=[],
    )
    base.update(over)
    return CatalogueEntry(**base)


def check_entry_carries_the_realisable_lines() -> None:
    """Pitch levels + head length are PRIMARY (degrees wrap mod 7 and cannot be
    realised alone); alterations appear only when chromatic colour exists."""
    text = format_entry(_entry())
    assert "  pitch_levels: [0, 2, 4, 2, 5, 4, 2, 0]" in text, text
    assert "  kopfmotiv_notes: 4" in text, text
    assert "  fortspinnung_notes: 7" in text, (
        "the spin boundary must be WRITTEN, not re-guessed at read time (#0496)", text)
    assert "alteration:" not in text, "a wholly diatonic line must not emit alterations"
    coloured = format_entry(_entry(subject_alteration=[0, 0, 0, 0, 0, 0, 1, 0]))
    assert "  alteration: [0, 0, 0, 0, 0, 0, 1, 0]" in coloured, coloured


def check_entry_holds_primary_and_verdicts() -> None:
    text = format_entry(_entry())
    assert "frame: {metre: [4, 4], bars: 2, harmonic_rhythm: half_bar, mode: minor}" in text, text
    assert "rhythm: {changes: 3, dovetail: 5}" in text, text
    assert "invertible_at: [10, 12]" in text, text          # interval names
    assert "{distance: 10, diatonic_shift: 16}" in text, text
    assert "{distance: 12, diatonic_shift: 18}" in text, text
    assert "stretto_offsets:" in text, text


def check_entry_drops_the_derived_tables() -> None:
    """The 200KB of derivations never appear as data blocks -- they are rebuilt
    at instantiation. (Checks the block KEYS; the header comment may name them.)"""
    text = format_entry(_entry())
    for banned in ("episode_cells:", "chaining:", "vertical:", "summary:"):
        assert banned not in text, f"{banned!r} leaked into the lean entry:\n{text}"


def check_subject_is_written_once() -> None:
    """No nested-block + flat-key duplication: the subject and CS are the nested
    blocks only, never also the flat `subject_degrees:` / `cs_degrees:` keys the
    generic writer emitted alongside them."""
    text = format_entry(_entry())
    assert "subject_degrees:" not in text, text
    assert "cs_degrees:" not in text, text


def check_entry_answers_with_the_rows_own_head() -> None:
    """The catalogue writes the answer the piece sounds: judged over the row's kopfmotiv (4 notes
    here), where the leap 3-5 makes the dominant structural, so the answer is tonal. The writer used
    the default two-note head and wrote `real`, disagreeing with the compose path (subject_dcp_render)."""
    text = format_entry(_entry())
    assert "optimal: tonal" in text, text
    assert "mutations: [[2, " in text, text
