"""Falsifiable guards for the voice-interaction measures."""
from __future__ import annotations

from analysis.io.corpus_reader import Row
from analysis.piece.piece_texture import crossings, dovetail, doubling

_16 = 0.0625


def _line(midis: list[int], track: str, *, start: float = 0.0, step: float = _16,
          dur: float = _16, bar: int = 1) -> list[Row]:
    return [Row(offset=start + i * step, midi=m, duration=dur, track=track,
                bar=bar, beat=1.0, pitch="")
            for i, m in enumerate(midis)]


def check_octave_run_is_reported_with_its_span() -> None:
    top = [72, 74, 76, 77, 79, 81]
    rows = _line(top, "S") + _line([m - 12 for m in top], "B")
    runs = doubling(rows)
    assert [(d.slots, d.semitones) for d in runs] == [(6, 12)]


def check_double_octave_run_is_reported_as_such() -> None:
    top = [72, 74, 76, 77, 79]
    rows = _line(top, "S") + _line([m - 24 for m in top], "B")
    assert [d.semitones for d in doubling(rows)] == [24]


def check_short_doubling_is_not_reported() -> None:
    """REJECT fixture: two voices crossing an octave in passing is not a textural
    collapse. Only a sustained run counts."""
    top = [72, 74, 76, 77]
    bottom = [60, 62, 70, 71]          # only the first two are octaves below
    assert doubling(_line(top, "S") + _line(bottom, "B"), min_run=3) == []


def check_parallel_sixths_are_not_doubling() -> None:
    """REJECT fixture: a parallel-interval texture that is NOT a perfect class must
    not be mistaken for a collapse to one line."""
    top = [72, 74, 76, 77, 79, 81]
    rows = _line(top, "S") + _line([m - 9 for m in top], "B")
    assert doubling(rows) == []


def check_crossing_is_measured_against_the_streams_own_registers() -> None:
    """The bass sits below on average, so the one simultaneity where it rises above
    the treble is a crossing."""
    rows = _line([60, 62, 64, 66], "S") + _line([48, 50, 52, 80], "B")
    assert [c[0] for c in crossings(rows)] == [1]


def check_no_crossing_when_the_registers_hold() -> None:
    """REJECT fixture: a well-behaved two-voice texture reports zero."""
    rows = _line([60, 62, 64, 66], "S") + _line([48, 50, 52, 54], "B")
    assert crossings(rows) == []


def check_dovetail_counts_attacks_inside_a_sustain() -> None:
    """One voice holds while the other moves -- the interlock the countersubject
    solver maximises (countersubject_rhythm_life)."""
    rows = _line([60], "S", dur=4 * _16) + _line([48, 50, 52], "B", start=_16)
    assert dovetail(rows) > 0


def check_dovetail_is_zero_when_every_attack_is_aligned() -> None:
    """REJECT fixture: two voices moving in lockstep never interlock. A counter that
    always returns a positive number measures nothing."""
    rows = _line([60, 62, 64], "S") + _line([48, 50, 52], "B")
    assert dovetail(rows) == 0
