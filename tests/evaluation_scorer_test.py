"""Tests for the evaluation scorer (ruling 7 dashboard)."""

from fractions import Fraction

from common.domain import Note
from scorer.evaluation_scorer import PieceScores, score_piece


Q: Fraction = Fraction(1, 4)


def _n(pitch: int, onset: Fraction, voice: int, duration: Fraction = Q) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1)


def _scale_piece() -> list[Note]:
    """Stepwise C-major thirds: smooth, consonant, firmly in C."""
    upper = [_n(64 + s, Q * i, 0) for i, s in enumerate((0, 1, 3, 5))]   # E F G A
    lower = [_n(60 + s, Q * i, 1) for i, s in enumerate((0, 2, 4, 5))]   # C D E F
    return upper + lower


def check_scores_in_range() -> None:
    s: PieceScores = score_piece(
        notes=_scale_piece(), metre=(4, 4), home_key="C", hard_fault_count=0,
        tension_plan=(),
    )
    assert 0.0 <= s.smoothness <= 1.0
    assert s.mean_interval_st >= 0.0
    assert 0.0 <= s.harmonic_quality <= 1.0
    assert -1.0 <= s.key_correlation <= 1.0
    assert s.hard_fault_count == 0


def check_stepwise_piece_is_smooth() -> None:
    s = score_piece(
        notes=_scale_piece(), metre=(4, 4), home_key="C", hard_fault_count=0,
        tension_plan=(),
    )
    assert s.smoothness == 1.0
    assert s.mean_interval_st <= 2.0


def check_leapy_piece_is_not_smooth() -> None:
    upper = [_n(p, Q * i, 0) for i, p in enumerate((60, 72, 60, 72))]
    s = score_piece(notes=upper, metre=(4, 4), home_key="C", hard_fault_count=0,
                    tension_plan=())
    assert s.smoothness == 0.0
    assert s.mean_interval_st == 12.0


def check_per_voice_census_splits_voices() -> None:
    # Voice 0 stepwise, voice 1 all octave leaps: the pooled census
    # averages them, the per-voice census (OD-2's target) must not.
    upper = [_n(60 + i, Q * i, 0) for i in range(4)]
    lower = [_n(p, Q * i, 1) for i, p in enumerate((48, 60, 48, 60))]
    s = score_piece(
        notes=upper + lower, metre=(4, 4), home_key="C", hard_fault_count=0,
        tension_plan=(),
    )
    assert s.smoothness_by_voice == (1.0, 0.0)
    assert 0.0 < s.smoothness < 1.0
    assert s.as_dict()["smoothness_v0"] == 1.0
    assert s.as_dict()["smoothness_v1"] == 0.0


def check_consonant_thirds_score_high() -> None:
    s = score_piece(
        notes=_scale_piece(), metre=(4, 4), home_key="C", hard_fault_count=0,
        tension_plan=(),
    )
    assert s.harmonic_quality >= 0.9


def check_dissonant_seconds_score_low() -> None:
    upper = [_n(62, Fraction(0), 0), _n(64, Q, 0)]
    lower = [_n(61, Fraction(0), 1), _n(63, Q, 1)]
    s = score_piece(
        notes=upper + lower, metre=(4, 4), home_key="C", hard_fault_count=0,
        tension_plan=(),
    )
    assert s.harmonic_quality == 0.0


def check_key_correlation_prefers_home_key() -> None:
    s_c = score_piece(
        notes=_scale_piece(), metre=(4, 4), home_key="C", hard_fault_count=0,
        tension_plan=(),
    )
    s_fsharp = score_piece(
        notes=_scale_piece(), metre=(4, 4), home_key="F#", hard_fault_count=0,
        tension_plan=(),
    )
    assert s_c.key_correlation > s_fsharp.key_correlation
    assert s_c.key_correlation > 0.5


def check_no_arc_planned_leaves_tension_unmeasured() -> None:
    # An empty plan is "no arc to conform to", NOT a perfect fit -- the field is
    # None and drops out of the dashboard rather than reporting a spurious zero.
    s = score_piece(
        notes=_scale_piece(), metre=(4, 4), home_key="C", hard_fault_count=0,
        tension_plan=(),
    )
    assert s.tension_dtw is None
    assert "tension_dtw" not in s.as_dict()


def check_tension_conformance_distinguishes_hit_from_missed_arc() -> None:
    # The falsifiable property #0207 exists for: the measurement must tell a piece
    # that realises its arc from one that ignores it. A piece whose upper voice
    # climbs (rising realised tension) must score a SMALLER distance against a
    # rising plan than against a falling one; otherwise the reader is inert.
    rising_upper = [_n(60 + 4 * i, Q * i, 0) for i in range(8)]
    rising_lower = [_n(48, Q * i, 1) for i in range(8)]
    notes = rising_upper + rising_lower
    up_plan: tuple[float, ...] = tuple(i / 7.0 for i in range(8))
    down_plan: tuple[float, ...] = tuple(1.0 - i / 7.0 for i in range(8))
    to_rising = score_piece(
        notes=notes, metre=(4, 4), home_key="C", hard_fault_count=0,
        tension_plan=up_plan,
    ).tension_dtw
    to_falling = score_piece(
        notes=notes, metre=(4, 4), home_key="C", hard_fault_count=0,
        tension_plan=down_plan,
    ).tension_dtw
    assert to_rising is not None and to_falling is not None
    assert to_rising < to_falling
