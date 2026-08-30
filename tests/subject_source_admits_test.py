"""Tests for the Tier-1 consort-admissibility gate (#0345): a subject row is
inadmissible for a consort when a line's internal leap or total span exceeds the
consort's strictest actuator max_leap / narrowest compass. Necessary, not
sufficient (developability is not tested here -- it needs the solve)."""
from __future__ import annotations

from subject_source_admits import consort_admits

# The stepped wind trio: strictest max_leap 12 (all three), narrowest compass 23
# (recorder_bass [53,76]). A single wide-body keyboard for contrast.
_TRIO: tuple[str, ...] = ("flute_concert", "recorder_bass", "bassoon")
_KEYBOARD: tuple[str, ...] = ("harpsichord",)


def _row(*, degrees: list[int], pitch_levels: list[int]) -> dict:
    """A minimal subject-only row (no cs/cs2 -- absent lines are skipped)."""
    return {"subject_degrees": degrees, "subject_pitch_levels": pitch_levels}


def check_admits_a_playable_subject() -> None:
    """A narrow, stepwise line is admitted by the trio (no reasons)."""
    row = _row(degrees=[1, 2, 3, 2, 1], pitch_levels=[0, 1, 2, 1, 0])
    assert consort_admits(row=row, instruments=_TRIO, mode="major") == []


def check_rejects_a_wide_internal_leap() -> None:
    """An internal leap of an octave-plus (8 diatonic steps = 14 st) exceeds the
    trio's max_leap 12, so the subject is rejected, and the reason names the leap."""
    row = _row(degrees=[1, 2], pitch_levels=[0, 8])
    reasons = consort_admits(row=row, instruments=_TRIO, mode="major")
    assert reasons, "a 14-semitone internal leap must be rejected by a max_leap-12 consort"
    assert any("leap" in r for r in reasons), reasons


def check_rejects_a_span_over_the_narrowest_compass() -> None:
    """A line that steps within max_leap but accumulates a span of 24 st exceeds the
    trio's narrowest compass (recorder_bass, 23 st), so it is rejected on span."""
    row = _row(degrees=[1, 3, 6, 1], pitch_levels=[0, -5, -9, -14])
    reasons = consort_admits(row=row, instruments=_TRIO, mode="major")
    assert any("span" in r for r in reasons), reasons


def check_strictest_instrument_binds() -> None:
    """The consort ceiling is the STRICTEST actuator: a 14-st leap the trio (12)
    rejects is admitted by the wide keyboard (max_leap 24)."""
    row = _row(degrees=[1, 2], pitch_levels=[0, 8])
    assert consort_admits(row=row, instruments=_TRIO, mode="major"), "trio rejects"
    assert consort_admits(row=row, instruments=_KEYBOARD, mode="major") == [], (
        "the wider keyboard (max_leap 24) admits the same subject"
    )
