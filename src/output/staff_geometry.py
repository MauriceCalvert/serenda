"""Staff coordinates: middles, line spans, ledger counts (S3.3, S3.4, S9).

Positions are diatonic staff steps (`pitch_letters.staff_step`): one step per
line/space, so an enharmonic respelling moves the position while the pitch
stands. Two clefs exist in this idiom; an exotic clef is a fault, not a case.
"""

# (bottom line, middle line, top line) in staff steps per clef.
_TREBLE: tuple[int, int, int] = (30, 34, 38)   # E4, B4, F5
_BASS:   tuple[int, int, int] = (18, 22, 26)   # G2, D3, A3

_LINES: dict[str, tuple[int, int, int]] = {"treble": _TREBLE, "bass": _BASS}


def middle_step(clef: str) -> int:
    """The middle-line staff step (stem-direction pivot, S3.4)."""
    assert clef in _LINES, f"unknown clef {clef!r}; this idiom engraves treble/bass"
    return _LINES[clef][1]


def ledger_lines(clef: str, step: int) -> int:
    """Ledger lines needed to draw *step* under *clef* (0 on/inside the staff).

    The count A1's migration trigger and the cross-staff heuristic share
    (S3.3, S10.1): the note one step outside the staff needs none; middle C
    under the treble needs one."""
    bottom, _middle, top = _LINES[clef]
    if step < bottom:
        return (bottom - step) // 2
    if step > top:
        return (step - top) // 2
    return 0


def default_clef(staff_index: int) -> str:
    """The grand staff's resting clefs: 1 = treble, 2 = bass."""
    assert staff_index in (1, 2), f"staff_index {staff_index} outside {{1, 2}}"
    return "treble" if staff_index == 1 else "bass"
