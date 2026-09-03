"""Falsifiable tests for the anacrusis-preserving rebase (corpus.tools.build_subjects).

The bug this pins: `_voice_rows` used to rebase every voice on the subject's FIRST NOTE, so an
anacrusis opening (a pickup off the downbeat) was flattened onto bar 1 beat 1 -- every note's
metric position then wrong, the precondition the geometry tables are built on broken. The fix
rebases on the BAR LINE at/before the first note, preserving the true metric grid (source
offset 0 = bar 1 beat 1). A downbeat opening is unchanged; an anacrusis keeps its true beat.
"""
from __future__ import annotations

from fractions import Fraction

from corpus.tools.build_subjects import _bar_line_at, _voice_rows
from corpus.tools.subject_extract import Note

W = Fraction(1, 1)     # 4/4 bar length in whole-note units
Q = Fraction(1, 4)
E = Fraction(1, 8)


def _note(off: Fraction, midi: int, dur: Fraction, bar: int) -> Note:
    return (off, midi, dur, bar)


def check_bar_line_at_downbeat_is_the_downbeat() -> None:
    assert _bar_line_at(Fraction(0), W) == Fraction(0)


def check_bar_line_at_anacrusis_floors_to_the_bar() -> None:
    # a 4/4 pickup on beat 4.5 (offset 7/8) is IN bar 1, so its bar line is 0.
    assert _bar_line_at(Fraction(7, 8), W) == Fraction(0)


def check_bar_line_at_second_bar_offset() -> None:
    assert _bar_line_at(Fraction(5, 4), W) == Fraction(1)


def check_bar_line_at_respects_triple_metre() -> None:
    barlen = Fraction(3, 4)  # 3/4
    assert _bar_line_at(Fraction(1, 2), barlen) == Fraction(0)      # beat 3 of bar 1
    assert _bar_line_at(Fraction(7, 8), barlen) == Fraction(3, 4)   # into bar 2 (0.75 < 0.875)


def check_downbeat_opening_is_unchanged() -> None:
    # first note on the downbeat: origin == first offset == 0, so bar 1 beat 1 as before.
    voice = [_note(Fraction(0), 60, Q, 1), _note(Q, 62, Q, 1)]
    origin = _bar_line_at(voice[0][0], W)
    rows = _voice_rows(voice, origin, 0, 1, W, 4, 1)
    assert rows[0][3] == 1 and rows[0][4] == Fraction(1), "downbeat opening must stay bar 1 beat 1"


def check_anacrusis_keeps_its_true_beat() -> None:
    # A 4/4 pickup: first note on beat 4.5 (offset 7/8) leading into bar 2's downbeat.
    voice = [_note(Fraction(7, 8), 67, E, 1), _note(W, 72, Q, 2)]
    origin = _bar_line_at(voice[0][0], W)
    assert origin == Fraction(0), "the rebase origin is the bar line, not the pickup note"
    rows = _voice_rows(voice, origin, 0, 1, W, 4, 1)
    # The pickup stays on beat 4.5 of bar 1 -- NOT flattened to bar 1 beat 1 (the old bug).
    assert rows[0][3] == 1 and rows[0][4] == Fraction(9, 2), "pickup must keep beat 4.5"
    assert rows[0][4] != Fraction(1), "the old rebase-on-first-note bug forced beat 1"
    # The note it leads into is the real downbeat: bar 2 beat 1.
    assert rows[1][3] == 2 and rows[1][4] == Fraction(1), "downbeat after the pickup is bar 2 beat 1"


def check_anacrusis_span_is_the_first_notes_rebased_offset() -> None:
    # The `## anacrusis` header value emitted by _write_subject is (first_offset - origin)*factor;
    # for a beat-4.5 4/4 pickup that is 7/8 (nonzero => anacrusis), and 0 on a downbeat opening.
    assert (Fraction(7, 8) - _bar_line_at(Fraction(7, 8), W)) * 1 == Fraction(7, 8)
    assert (Fraction(0) - _bar_line_at(Fraction(0), W)) * 1 == Fraction(0)
