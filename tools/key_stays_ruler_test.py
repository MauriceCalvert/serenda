"""The key-stay ruler (tools/key_stays_ruler.py): the held reading, the plan reading.

Falsifiers: a one-bar area is never an arrival and a held key absorbs it; a held arrival needs 2+ bars in a NEW key;
the plan's areas run from each arrival to the bar before the next and the last to the body's end. REJECT: a trace
without its journey or body line; arrivals that do not ascend from bar 1.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from key_stays_ruler import held_spans, interior, plan_spans  # noqa: E402


def check_a_one_bar_area_is_never_an_arrival() -> None:
    rows = [(1, 2, "C major"), (3, 3, "G major"), (4, 8, "G major"), (9, 9, "D minor"), (10, 12, "C major")]
    assert held_spans(rows) == [(1, 3), (4, 9), (10, 12)]
    assert interior(held_spans(rows)) == [(4, 9)]


def check_a_held_arrival_needs_a_new_key() -> None:
    rows = [(1, 4, "C major"), (5, 5, "G major"), (6, 9, "C major"), (10, 12, "A minor")]
    assert held_spans(rows) == [(1, 9), (10, 12)]


def check_the_plan_reads_each_arrival_to_the_next() -> None:
    trace = "L1 SeedForm: bars=35 close=2\nL1 KeyJourney: A@1 E@7 Bm@18 A@29\n"
    assert plan_spans(trace) == [(1, 6), (7, 17), (18, 28), (29, 35)]


@pytest.mark.parametrize("trace", [
    "L1 KeyJourney: A@1 E@7\n",                               # no body line
    "L1 SeedForm: bars=35 close=2\n",                         # no journey line
    "L1 SeedForm: bars=35\nL1 KeyJourney: A@1 E@9 B@7\n",     # arrivals out of order
    "L1 SeedForm: bars=35\nL1 KeyJourney: A@2 E@9\n",         # not from bar 1
])
def check_a_faulty_trace_is_refused(trace: str) -> None:
    with pytest.raises(AssertionError):
        plan_spans(trace)
