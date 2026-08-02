"""Descent-break unit tests (operator ear 2026-07-15; device_schedule_executor.md S14).

A develop rosalia must not run monotonic past _MAX_DEVELOP_RUN bars ("6 bars descending in a row
is too much; alternate material after 3"). It breaks into <=3-bar chunks alternating develop/state,
the harmony CONTINUING across every chunk ("continuing E,A,D"). Positive: the break shape + the
harmonic continuity. Negative: no develop chunk spans the whole long run.

The continuity used to come from a shared descending-fifths CURSOR that each chunk advanced. That
cursor is gone (harmonic_grammar_campaign step 3 -- it was measured at a fifth on 1.000 of this
path's barlines): the body's roots are planned once and each device is handed its slice, so a
chunk SPENDS its share of that slice. The property under test is unchanged -- the chunks must not
share harmony and must abut without restarting -- only its mechanism moved.
"""
from fractions import Fraction

from common.domain import GestureCell
from device_schedule.device_isa import (_MAX_DEVELOP_RUN, _SPUN, _chunk_sizes,
                                        _develop_specs)

_CELL = GestureCell(intervals=(2, -3), durations=(Fraction(1, 16),) * 3)
# A six-bar slice of a planned walk, standing in for whatever the piece-level grammar produced.
# Deliberately NOT a fifths cycle: the chunking must be indifferent to what the harmony says.
_WALK: tuple[int, ...] = (1, 2, 6, 4, 5, 1)


def check_chunk_sizes_cap_at_max_run():
    assert _chunk_sizes(6) == [3, 3]
    assert _chunk_sizes(4) == [3, 1]
    assert _chunk_sizes(3) == [3]
    assert _chunk_sizes(7) == [3, 3, 1]
    assert all(n <= _MAX_DEVELOP_RUN for b in range(1, 10) for n in _chunk_sizes(b)), \
        "no chunk may exceed the monotonic-run cap"


def check_long_descend_alternates_develop_and_state():
    specs = _develop_specs(start_bar=1, bars=6, key="C", cell=_CELL, progression=_WALK,
                           develop="descend", family=_SPUN)
    assert [s.spun_develop for s in specs] == ["descend", None], \
        "a 6-bar descend must break into descend(3) then state(3)"
    assert [s.bars for s in specs] == [3, 3]
    assert all(s.lead_role == "soprano" for s in specs)


def check_break_is_not_one_monotonic_run():
    # the falsifier for '6 bars descending in a row': no develop chunk spans the whole span.
    specs = _develop_specs(start_bar=1, bars=6, key="C", cell=_CELL, progression=_WALK,
                           develop="descend", family=_SPUN)
    develop_runs = [s.bars for s in specs if s.spun_develop is not None]
    assert develop_runs and max(develop_runs) <= _MAX_DEVELOP_RUN, \
        f"a develop run must not exceed {_MAX_DEVELOP_RUN} bars, got {develop_runs}"


def check_harmony_continues_across_the_break():
    """The harmony CONTINUES through the state chunk ('continuing E,A,D'): the two chunks take
    consecutive, abutting slices of the planned walk, so the break never restarts the progression.

    Falsifiable three ways -- sharing harmony between the chunks, dropping a bar at the seam, or
    re-deriving a fresh progression per chunk all fail the concatenation assert."""
    specs = _develop_specs(start_bar=1, bars=6, key="C", cell=_CELL, progression=_WALK,
                           develop="descend", family=_SPUN)
    assert specs[0].progression != specs[1].progression, "the chunks must not share harmony"
    assert specs[0].progression + specs[1].progression == _WALK, \
        "the planned slice must run continuously across the break, losing no bar"


def check_short_develop_is_a_single_unbroken_chunk():
    # <= _MAX_DEVELOP_RUN bars: no split, one develop spec (short spans unchanged).
    specs = _develop_specs(start_bar=1, bars=3, key="C", cell=_CELL, progression=_WALK[:3],
                           develop="descend", family=_SPUN)
    assert len(specs) == 1 and specs[0].spun_develop == "descend" and specs[0].bars == 3
