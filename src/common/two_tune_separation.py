"""How many notes a two-tune topic needs before the ear hears two tunes (docs/Tier3_Design/scarlatti_two_tunes.md
S2.1 (7), the operator's listening test `separation_test.mid`, 2026-10-11): just recognisable at 10 notes when the
tunes are a 3rd apart and at 6 an octave apart, and with decent separation 5. One definition for the analysis that
measures topics (`analysis.style.two_tune_topics`) and the planner that writes them (`planner.two_tune_plan`, L017).
"""
from __future__ import annotations

# Topic notes needed, by the tunes' spacing in scale steps (a 3rd = 2): a 3rd 10, a 4th 8, a 5th 6, a 6th or wider 5.
MIN_NOTES: dict[int, int] = {2: 10, 3: 8, 4: 6}
_WIDE_MIN: int = 5
_TIGHT_MIN: int = 10


def min_notes(spacing: int) -> int:
    """The notes a topic whose tunes lie *spacing* scale steps apart needs (tighter than a 3rd: the 3rd's)."""
    return MIN_NOTES.get(spacing, _TIGHT_MIN if spacing < min(MIN_NOTES) else _WIDE_MIN)
