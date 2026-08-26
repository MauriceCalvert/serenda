"""Reject/accept fixtures for the S10.6 pitch-field gate (E007: a checker that never fails proves
nothing). ``check_pitch_field`` warns when a movement of >= 32 bars sounds < 10 distinct pitch
classes; it is silent for a shorter movement (length conditioning) or a richer one.
"""
from fractions import Fraction

from checker.piece_checker_pitch_field import check_pitch_field as _pitch_field
from common.domain import Note

_METRE: tuple[int, int] = (4, 4)  # bar_length 1 whole note; bar b spans [b-1, b)


def _piece(*, bars: int, pitches: list[int]) -> list[Note]:
    """One note per bar, cycling *pitches*; the movement spans exactly *bars* bars."""
    return [
        Note(pitch=pitches[b % len(pitches)], onset=Fraction(b), duration=Fraction(1),
             voice=0, degree=1, local_key="C", ornament=None)
        for b in range(bars)
    ]


# 9 distinct pitch classes (0..8) and 10 (0..9).
_NINE: list[int] = [60, 61, 62, 63, 64, 65, 66, 67, 68]
_TEN: list[int] = _NINE + [69]


def check_long_movement_with_too_few_pcs_warns() -> None:
    """MUST REJECT: 32 bars, 9 distinct pitch classes -- one below the floor."""
    faults = _pitch_field(notes=_piece(bars=32, pitches=_NINE), metre=_METRE)
    assert len(faults) == 1, f"a 32-bar 9-pc movement must warn, got {faults}"
    assert faults[0].kind == "monotone_pitch_field"
    assert faults[0].severity == "error"  # constructed default; check_piece re-tiers to warning


def check_long_movement_at_the_floor_is_clean() -> None:
    """MUST NOT REJECT: 32 bars, exactly 10 distinct pitch classes -- at the floor."""
    assert _pitch_field(notes=_piece(bars=32, pitches=_TEN), metre=_METRE) == []


def check_short_movement_with_few_pcs_is_clean() -> None:
    """MUST NOT REJECT: the length conditioning -- a 16-bar movement legitimately visits few pitch
    classes, so the gate is silent however sparse. Falsifiable: an unconditioned gate would fire."""
    assert _pitch_field(notes=_piece(bars=16, pitches=_NINE), metre=_METRE) == []


def check_the_boundary_bar_count_is_inclusive() -> None:
    """The gate is >= 32 bars: exactly 31 bars is clean, 32 warns -- pins the boundary so a
    len-off-by-one cannot slip through (measured band is >= 32)."""
    assert _pitch_field(notes=_piece(bars=31, pitches=_NINE), metre=_METRE) == []
    assert len(_pitch_field(notes=_piece(bars=32, pitches=_NINE), metre=_METRE)) == 1
