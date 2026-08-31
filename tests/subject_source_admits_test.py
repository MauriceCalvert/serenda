"""Tests for the Tier-1 consort-admissibility gate (#0345): a subject row is
inadmissible for a consort when a line's total span exceeds the consort's
narrowest actuator compass. Necessary, not sufficient (developability is not
tested here -- it needs the solve)."""
from __future__ import annotations

from subject_source_admits import consort_admits

# The stepped wind trio: narrowest compass 23 (recorder_bass [53,76]). A single
# wide-body keyboard for contrast.
_TRIO: tuple[str, ...] = ("flute_concert", "recorder_bass", "bassoon")
_KEYBOARD: tuple[str, ...] = ("harpsichord",)


def _row(*, degrees: list[int], pitch_levels: list[int]) -> dict:
    """A minimal subject-only row (no cs/cs2 -- absent lines are skipped)."""
    return {"subject_degrees": degrees, "subject_pitch_levels": pitch_levels}


def check_admits_a_playable_subject() -> None:
    """A narrow, stepwise line is admitted by the trio (no reasons)."""
    row = _row(degrees=[1, 2, 3, 2, 1], pitch_levels=[0, 1, 2, 1, 0])
    assert consort_admits(row=row, instruments=_TRIO, mode="major") == []


def check_rejects_a_span_over_the_narrowest_compass() -> None:
    """A line whose span reaches 24 st exceeds the trio's narrowest compass
    (recorder_bass, 23 st), so it is rejected on span."""
    row = _row(degrees=[1, 3, 6, 1], pitch_levels=[0, -5, -9, -14])
    reasons = consort_admits(row=row, instruments=_TRIO, mode="major")
    assert any("span" in r for r in reasons), reasons


def check_narrowest_compass_binds() -> None:
    """The consort ceiling is the NARROWEST actuator compass: a span the trio's
    recorder_bass (23 st) rejects is admitted by the wide keyboard."""
    row = _row(degrees=[1, 3, 6, 1], pitch_levels=[0, -5, -9, -14])
    assert consort_admits(row=row, instruments=_TRIO, mode="major"), "trio rejects on span"
    assert consort_admits(row=row, instruments=_KEYBOARD, mode="major") == [], (
        "the wider keyboard admits the same subject"
    )
