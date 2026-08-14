"""The far-point panel's descending-fifths repeat-breaker (#0207 phase 2).

Widening the climax panel over roots the phrase plan does NOT move (it holds the far key, so the
arrival root recurs) re-seats the diminished cell and its suspension support to identical pitches --
a literal repeat. `_sequence_climax_panel` breaks exactly that: a panel bar equal to its predecessor
steps one fifth down; everything else the phrase plan drew is left alone, so the perturbation to the
piece's register trajectory is the least that removes the repeat.
"""
from __future__ import annotations

from composition_model.device_schedule_climax import _descending_fifth, _sequence_climax_panel


def check_descending_fifth_walks_the_diatonic_circle() -> None:
    """One fifth down the 1-based circle: I->IV->vii->iii->vi->ii->V->I."""
    assert [_descending_fifth(degree=d) for d in (1, 4, 7, 3, 6, 2, 5)] == [4, 7, 3, 6, 2, 5, 1]


def check_a_repeated_panel_root_steps_a_fifth_down() -> None:
    """THE FIXTURE. `7 7 2 5` is the measured far-point shape (the arrival degree recurs). The
    second 7 is the literal-repeat seed; it becomes a fifth below (degree 3), and the roots that
    already move are untouched, so the chord now moves EVERY bar."""
    body = (1, 2, 3, 7, 7, 2, 5, 4)                     # panel at index 3, four bars: 7 7 2 5
    out = _sequence_climax_panel(body_roots=body, panel=(4, 4, "D.modulate"), body_start=1)
    assert out[3:7] == (7, 3, 2, 5), "the repeated 7 steps a fifth down; 2 and 5 are left as drawn"
    assert out[:3] == body[:3] and out[7:] == body[7:], "nothing outside the panel is touched"


def check_a_panel_that_already_moves_is_left_unchanged() -> None:
    """No repeat, no change -- the repeat-breaker is a reject fixture: it must NOT rewrite roots
    that already move (that is what tips a marginal-compass piece over, #0298)."""
    body = (1, 6, 3, 2, 5, 1, 4)
    out = _sequence_climax_panel(body_roots=body, panel=(2, 4, "D.modulate"), body_start=1)
    assert out == body


def check_a_run_of_equal_roots_is_fully_broken() -> None:
    """Every bar equal to its predecessor is stepped, so no consecutive pair survives even when the
    far key is held for the whole panel."""
    body = (5, 5, 5, 5)
    out = _sequence_climax_panel(body_roots=body, panel=(1, 4, "D.modulate"), body_start=1)
    assert all(out[i] != out[i - 1] for i in range(1, 4)), f"consecutive repeat survived in {out}"
