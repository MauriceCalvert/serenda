"""Falsifiable guards for the surface profile (grid, continuity, hygiene)."""
from __future__ import annotations

from analysis.io.corpus_reader import Row
from analysis.piece.piece_profile import compass, durations, grid_unit, hygiene, surface

_16 = 0.0625


def _run(midis: list[int], *, start: float = 0.0, step: float = _16,
         dur: float = _16, track: str = "S") -> list[Row]:
    return [Row(offset=start + i * step, midi=m, duration=dur, track=track,
                bar=1 + int((start + i * step) // 1.0), beat=1.0, pitch="")
            for i, m in enumerate(midis)]


def check_grid_unit_is_the_modal_onset_spacing() -> None:
    """Derived from the data, not from Duration: a run of 16ths yields 1/16 even
    though one note is held longer than its slot."""
    rows = _run([60, 62, 64, 65, 67], dur=0.5)
    assert grid_unit(rows) == _16


def check_grid_unit_ignores_a_minority_spacing() -> None:
    rows = _run([60, 62, 64, 65]) + _run([72], start=1.0)
    assert grid_unit(rows) == _16


def check_unbroken_surface_scores_full_occupancy() -> None:
    rows = _run(list(range(60, 76)))
    s = surface(rows)
    assert s.occupancy == 1.0 and s.longest_gap == 0 and s.filled == s.slots


def check_gapped_surface_is_detected_and_located() -> None:
    """REJECT fixture for the continuity claim: a piece with a hole must NOT score
    1.0, and the gap must be measured and located. An occupancy that always returns
    1.0 proves nothing."""
    rows = _run([60, 62, 64]) + _run([67, 69], start=5 * _16)
    s = surface(rows)
    assert s.occupancy < 1.0
    assert s.longest_gap == 2 and abs(s.gap_at - 3 * _16) < 1e-9


def check_two_streams_share_one_lattice() -> None:
    """Occupancy is over the COMBINED attack stream: two voices each half-present
    still make an unbroken surface between them (the perpetual-motion case)."""
    rows = _run([60, 64], start=0.0, step=2 * _16)
    rows += _run([48, 52], start=_16, step=2 * _16, track="B")
    assert surface(rows).occupancy == 1.0


def check_compass_and_currency_are_per_stream_and_ranked() -> None:
    rows = _run([60, 72, 65]) + _run([48, 36], start=0.0, dur=0.25, track="B")
    assert compass(rows) == {"S": (60, 72, 3), "B": (36, 48, 2)}
    assert durations(rows)[0] == ("16th", 3)


def check_hygiene_flags_a_singleton_duration_and_a_stranded_onset() -> None:
    """Both halves of the check fire on the real defect they were written for: a
    velocity-1 stuck note after the final chord is the only quarter in the piece AND
    sits clear of everything else."""
    rows = _run(list(range(60, 76))) + _run([50], start=2.0, dur=0.25)
    flags = hygiene(rows, surface(rows))
    assert any("quarter" in f for f in flags), flags
    assert any("stranded" in f for f in flags), flags


def check_hygiene_is_silent_on_a_clean_surface() -> None:
    """REJECT fixture: a uniform gapless run must produce NO warnings. A checker that
    always warns is noise."""
    assert hygiene(_run(list(range(60, 80))), surface(_run(list(range(60, 80))))) == []
