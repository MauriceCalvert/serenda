"""Falsifiable guards for the bar-recurrence engine.

Every relation ships with a fixture it must REJECT: a near-miss the matcher would
happily label if it were sloppy. A matcher that only ever says yes proves nothing.
"""
from __future__ import annotations

from analysis.io.corpus_reader import Row
from analysis.piece.piece_recurrence import MIN_NOTES, recalls, signature

_BAR = 1.0        # whole notes per bar in these fixtures (4/4)
_GRID = 0.25      # quarter-note lattice


def _bar(bar: int, track: str, midis: list[int], *, slots: list[int] | None = None) -> list[Row]:
    """One stream's notes in one bar, on the quarter-note grid."""
    at = slots if slots is not None else list(range(len(midis)))
    return [Row(offset=(bar - 1) * _BAR + s * _GRID, midi=m, duration=_GRID,
                track=track, bar=bar, beat=1.0 + s, pitch="")
            for s, m in zip(at, midis)]


def _find(rows: list[Row], kind: str) -> list:
    return [r for r in recalls(rows, bar_len=_BAR, grid=_GRID) if r.kind == kind]


def check_literal_repeat_is_found_and_named_literal() -> None:
    rows = _bar(1, "S", [60, 62, 64, 65]) + _bar(3, "S", [60, 62, 64, 65])
    hits = _find(rows, "literal")
    assert [(h.bar_a, h.bar_b, h.shifts) for h in hits] == [(1, 3, (0,))]


def check_transposed_restatement_reports_its_shift() -> None:
    rows = _bar(1, "S", [60, 62, 64, 65]) + _bar(2, "S", [57, 59, 61, 62])
    hits = _find(rows, "transposed")
    assert [(h.bar_a, h.bar_b, h.shifts) for h in hits] == [(1, 2, (-3,))]


def check_transposed_rejects_a_changed_interval() -> None:
    """REJECT fixture: one note moved by a semitone is not a transposition. A matcher
    comparing only the first note and the length would pass this."""
    rows = _bar(1, "S", [60, 62, 64, 65]) + _bar(2, "S", [57, 59, 61, 63])
    assert recalls(rows, bar_len=_BAR, grid=_GRID) == []


def check_transposed_rejects_a_changed_rhythm() -> None:
    """REJECT fixture: same pitches, different slots. Shape is rhythm AND pitch."""
    rows = _bar(1, "S", [60, 62, 64, 65]) + _bar(2, "S", [60, 62, 64, 65],
                                                 slots=[0, 1, 2, 4])
    assert recalls(rows, bar_len=_BAR, grid=_GRID) == []


def check_voice_exchange_is_found() -> None:
    """The two streams trade material -- invertible counterpoint, the relation that
    a same-voice-only matcher is blind to."""
    rows = (_bar(1, "S", [72, 74, 76, 77]) + _bar(1, "B", [48, 47, 45, 43])
            + _bar(5, "S", [60, 59, 57, 55]) + _bar(5, "B", [60, 62, 64, 65]))
    hits = _find(rows, "exchanged")
    assert [(h.bar_a, h.bar_b) for h in hits] == [(1, 5)]


def check_voice_exchange_rejects_a_plain_transposition() -> None:
    """REJECT fixture: both streams restated in their OWN voice must be `transposed`,
    never `exchanged`."""
    rows = (_bar(1, "S", [72, 74, 76, 77]) + _bar(1, "B", [48, 47, 45, 43])
            + _bar(5, "S", [74, 76, 78, 79]) + _bar(5, "B", [50, 49, 47, 45]))
    assert _find(rows, "exchanged") == []
    assert [h.shifts for h in _find(rows, "transposed")] == [(2, 2)]


def check_octave_displacement_is_downgraded_to_loose() -> None:
    """The third note is an octave up: the shape survives modulo the octave but is
    NOT an exact transposition. It must be reported, and it must be reported weakly."""
    rows = _bar(1, "S", [60, 62, 64, 65]) + _bar(2, "S", [60, 62, 76, 65])
    assert _find(rows, "transposed") == []
    assert [(h.bar_a, h.bar_b) for h in _find(rows, "loose")] == [(1, 2)]


def check_sparse_bars_never_match() -> None:
    """REJECT fixture: bars below MIN_NOTES match almost anything, so they are
    excluded. Two identical 2-note bars must yield nothing."""
    thin = [60, 62][:MIN_NOTES - 2]
    rows = _bar(1, "S", thin) + _bar(2, "S", thin)
    assert recalls(rows, bar_len=_BAR, grid=_GRID) == []


def check_differing_stream_participation_never_matches() -> None:
    """REJECT fixture: a bar where only one stream is active must not match a bar
    where both are, even if the shared stream agrees."""
    rows = (_bar(1, "S", [60, 62, 64, 65])
            + _bar(4, "S", [60, 62, 64, 65]) + _bar(4, "B", [48, 50, 52, 53]))
    assert recalls(rows, bar_len=_BAR, grid=_GRID) == []


def check_signature_strips_absolute_pitch_but_keeps_slot() -> None:
    notes = _bar(2, "S", [60, 64, 67])
    assert signature(notes, 1.0, _GRID) == ((0, 0), (1, 4), (2, 7))
    assert signature(notes, 1.0, _GRID, fold=True) == ((0, 0), (1, 4), (2, 7))
    high = _bar(2, "S", [60, 64, 79])
    assert signature(high, 1.0, _GRID, fold=True) == ((0, 0), (1, 4), (2, 7))
