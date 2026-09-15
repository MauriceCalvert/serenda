"""The countersubject-figure mine over hand-built rows: the window, its skips, the tables' exclusions
and the emitter (analysis.device.extract_countersubject and its siblings).

Every fixture is a 4/4 movement at 12 ticks per quarter, so a whole note is 48 ticks, a crotchet
beat 12, a 16th 3 and a triplet eighth 4; the origin is tick 0 and the key C major (shift 0).
"""
from __future__ import annotations

from fractions import Fraction

import pytest
import yaml

from analysis.device.countersubject_types import CsCensus, CsMovementRow, CsNoteRow
from analysis.device.extract_countersubject import (
    SKIP_EARLY_ENTRY, extract_window, extract_windows,
)
from analysis.device.extract_countersubject_io import emit
from analysis.device.extract_countersubject_motion import (
    LEAP_AUGMENTED_SECOND, LEAP_WIDER_THAN_OCTAVE,
)
from analysis.device.extract_countersubject_tables import OFF_GRID, tabulate

_PPQ: int = 12
_WHOLE: int = 48
_STAMP: str = '{"schema": "canonical", "db_label": "fixture.db", "derivations": []}'


def _movement(label: str, *, key: str = "C major") -> CsMovementRow:
    return CsMovementRow(label=label, time_num=4, time_den=4, origin_tick=0, ppq=_PPQ,
                         key_label=key, metre_changes=0)


def _note(ordinal: int, midi: int, at: int, ticks: int) -> CsNoteRow:
    return CsNoteRow(ordinal=ordinal, midi=midi, onset_tick=at, release_tick=at + ticks,
                     duration=ticks / _WHOLE, duration_doubt=0)


def _dialogue() -> list[CsNoteRow]:
    """A: E5 for a minim, then from beat 3 G5 (over a chordal E5), A5, B5, C6 in eighths. B enters on
    beat 3: C4, then D4 over a chordal B3. L = a minim; the window is beats 3-4; the CS lies above."""
    return [_note(1, 76, 0, 24), _note(1, 79, 24, 6), _note(1, 76, 24, 6), _note(1, 81, 30, 6),
            _note(1, 83, 36, 6), _note(1, 84, 42, 6),
            _note(2, 60, 24, 12), _note(2, 62, 36, 12), _note(2, 59, 36, 12)]


def _triplets() -> list[CsNoteRow]:
    """Window beats 3-4: 16ths on slots 0, 2, 3 (on the grid), then three triplet eighths."""
    return [_note(1, 72, 0, 24), _note(1, 74, 24, 6), _note(1, 76, 30, 3), _note(1, 77, 33, 3),
            _note(1, 79, 36, 4), _note(1, 77, 40, 4), _note(1, 76, 44, 4), _note(2, 60, 24, 24)]


def _leaps() -> list[CsNoteRow]:
    """Window beats 3-4: F4 -> G#4 (an augmented second), G#4 -> C6 (a tenth), C6 -> A5 (a third)."""
    return [_note(1, 64, 0, 24), _note(1, 65, 24, 3), _note(1, 68, 27, 9), _note(1, 84, 36, 6),
            _note(1, 81, 42, 6), _note(2, 48, 24, 12), _note(2, 50, 36, 12)]


def check_a_window_is_extracted_with_each_line_keeping_its_outer_side() -> None:
    window = extract_window(_movement("dialogue"), _dialogue())
    assert not isinstance(window, str), window
    assert (window.tb, window.t1) == (Fraction(1, 2), Fraction(1))
    assert window.whole_beats() == [Fraction(1, 2), Fraction(3, 4)]
    assert [n.midi for n in window.cs] == [79, 81, 83, 84]          # G5 over the chordal E5
    assert [n.midi for n in window.ans_line.between(window.tb, window.t1)] == [60, 59]   # B3, not D4
    tables = tabulate((window,))
    assert tables.beat_attacks[1][2] == 2                            # each beat: 1 answer, 2 CS attacks
    assert tables.figures_by_attacks[2]["two-step"] == 2
    assert tables.beat_patterns[2] == {"1010": 2}
    # G5 against C4 on beat 3 (strong) is a fifth; B5 on beat 4 is not a strong-beat attack.
    assert tables.strong_attack_verticals == {"unison-octave": 0, "third": 0, "sixth": 0, "fifth": 1,
                                              "fourth": 0, "second-seventh": 0, "tritone": 0}


def check_b_entering_under_one_beat_after_a_is_skipped_and_counted() -> None:
    early = [_note(1, 72, 0, 12), _note(1, 74, 12, 12), _note(1, 76, 24, 12), _note(2, 60, 6, 42)]
    census = extract_windows([(_movement("early"), early), (_movement("dialogue"), _dialogue())])
    assert census.movements == 2
    assert [w.label for w in census.windows] == ["dialogue"]
    assert census.skipped == {SKIP_EARLY_ENTRY: 1}


def check_a_triplet_beat_is_excluded_from_beat_patterns_and_counted() -> None:
    window = extract_window(_movement("triplets"), _triplets())
    assert not isinstance(window, str), window
    tables = tabulate((window,))
    assert tables.beat_patterns == {1: {}, 2: {}, 3: {"1011": 1}, 4: {}}
    assert tables.excluded[OFF_GRID] == 1
    assert tables.beats_4_4 == 2
    assert tables.figures_by_attacks[3]["run"] == 2                  # the figure still counts


def check_an_augmented_second_and_a_leap_past_the_octave_are_excluded_from_leap_sizes() -> None:
    window = extract_window(_movement("leaps"), _leaps())
    assert not isinstance(window, str), window
    tables = tabulate((window,))
    assert tables.note_moves == {"repeat": 0, "step": 0, "leap": 3}
    assert tables.leap_sizes == {2: 1, 3: 0, 4: 0, 5: 0, 6: 0, 7: 0}
    assert tables.excluded[LEAP_AUGMENTED_SECOND] == 1
    assert tables.excluded[LEAP_WIDER_THAN_OCTAVE] == 1
    assert tables.note_turns == {"continue": 1, "turn": 1}


def check_a_key_label_naming_two_different_keys_refuses() -> None:
    flat, sharp = chr(0x266D), chr(0x266F)      # the catalogue's engraved glyphs, from code points
    enharmonic = extract_window(_movement("same key", key=f"E{flat} minor / D{sharp} minor"), _dialogue())
    assert not isinstance(enharmonic, str), enharmonic
    with pytest.raises(AssertionError, match="not one"):
        extract_window(_movement("two keys", key="C major / A minor"), _dialogue())


def check_the_emitter_is_deterministic_whatever_the_window_order() -> None:
    movements = [(_movement(name), rows()) for name, rows in (
        ("dialogue", _dialogue), ("triplets", _triplets), ("leaps", _leaps))]
    census = extract_windows(movements)
    backward = CsCensus(movements=census.movements, windows=census.windows[::-1],
                        skipped=dict(census.skipped))
    text = emit(census=census, tables=tabulate(census.windows), stamp_json=_STAMP)
    assert text == emit(census=census, tables=tabulate(census.windows), stamp_json=_STAMP)
    assert text == emit(census=backward, tables=tabulate(backward.windows), stamp_json=_STAMP)
    loaded = yaml.safe_load(text)
    assert loaded["beat_patterns"][2] == {"1010": 3, "1100": 1}      # string keys survive the load
    assert loaded["meta"]["windows"] == 3
    assert text.splitlines()[text.splitlines().index("meta:") - 1] == (
        "# Regenerable: python tools/mine_countersubject_figures.py")
