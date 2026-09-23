"""The peer-rhythm mine's split by the FIGURE's currency (`analysis.device.peer_currency_profile`) and
the one profiling floor it shares with the pooled profile.

A bar is classed by its figure -- the actuator that is not the peer -- and pooled per (currency, metre);
a (currency, metre) under the floor is counted, never profiled. The helpers are pure: each returns a
new pool and leaves the one it was handed untouched. The end-to-end check runs the real pure mine over
synthetic 3/8 movements, so the split is proved on the path the artefact is written by.
"""
from fractions import Fraction

from analysis.device.extract_peer_rhythm import mine_peer_rhythm
from analysis.device.peer_currency_profile import (
    MIN_PROFILE_BARS, SlotCounts, add_counts, add_currency_counts, bar_figure_currency,
    build_currency_profiles, build_profiles, slot_counts,
)
from analysis.device.peer_rhythm_types import NoteRow

_E = Fraction(1, 8)
_S = Fraction(1, 16)
_THREE_EIGHT: tuple[int, int] = (3, 8)


def _notes(*, actuator: int, bar: int, offsets: list[Fraction]) -> list[NoteRow]:
    """Notes of one 3/8 bar at bar-relative offsets (beat = 1 + offset in 8ths)."""
    start = (bar - 1) * Fraction(3, 8)
    return [NoteRow(actuator=actuator, bar=bar, beat=float(1 + o / _E), offset=start + o)
            for o in offsets]


def check_a_bar_is_classed_by_its_figure_not_its_peer() -> None:
    bar = {1: _notes(actuator=1, bar=1, offsets=[Fraction(0)]),
           2: _notes(actuator=2, bar=1, offsets=[Fraction(0), _E, 2 * _E])}
    assert bar_figure_currency(bar_notes=bar, peer_act=1) == "8th"
    busy = {1: _notes(actuator=1, bar=1, offsets=[Fraction(0), 2 * _E]),
            2: _notes(actuator=2, bar=1, offsets=[k * _S for k in range(6)])}
    assert bar_figure_currency(bar_notes=busy, peer_act=1) == "16th"


def check_a_figure_that_strikes_once_has_no_currency() -> None:
    bar = {1: _notes(actuator=1, bar=1, offsets=[Fraction(0)]),
           2: _notes(actuator=2, bar=1, offsets=[Fraction(0)])}
    assert bar_figure_currency(bar_notes=bar, peer_act=1) is None


def check_the_floor_admits_the_floor_and_refuses_one_under() -> None:
    at = {_THREE_EIGHT: SlotCounts(attacks=(MIN_PROFILE_BARS, 0, 0, 0, 0, 0), bars=MIN_PROFILE_BARS)}
    under = {_THREE_EIGHT: SlotCounts(attacks=(MIN_PROFILE_BARS - 1, 0, 0, 0, 0, 0),
                                      bars=MIN_PROFILE_BARS - 1)}
    got, dropped = build_profiles(pooled=at)
    assert [p.metre for p in got] == ["3/8"] and not dropped
    got, dropped = build_profiles(pooled=under)
    assert not got and dropped == {"3/8": MIN_PROFILE_BARS - 1}


def check_adding_counts_returns_a_new_pool_and_mutates_nothing() -> None:
    """L014: the pool handed in is left exactly as it was."""
    start: dict = {_THREE_EIGHT: SlotCounts(attacks=(1, 0, 0, 0, 0, 0), bars=1)}
    grown = add_counts(pool=start, metre=_THREE_EIGHT,
                       counts=slot_counts(slot_sets=[frozenset({0, 2})], slots=6))
    assert grown[_THREE_EIGHT] == SlotCounts(attacks=(2, 0, 1, 0, 0, 0), bars=2)
    assert start == {_THREE_EIGHT: SlotCounts(attacks=(1, 0, 0, 0, 0, 0), bars=1)}


def check_a_currency_under_the_floor_everywhere_is_only_excluded() -> None:
    pools = add_currency_counts(pools={}, metre=_THREE_EIGHT, slots=6,
                                bars=[(frozenset({0}), "8th"), (frozenset({0, 2}), "16th"),
                                      (frozenset({0}), None)])
    assert pools["8th"][_THREE_EIGHT] == SlotCounts(attacks=(1, 0, 0, 0, 0, 0), bars=1)
    assert set(pools) == {"8th", "16th"}, "a bar with no currency enters no currency pool"
    profiles, excluded = build_currency_profiles(pools=pools)
    assert profiles == {} and excluded == {"16th": {"3/8": 1}, "8th": {"3/8": 1}}


def check_the_mine_splits_a_movement_by_figure_currency() -> None:
    """Two synthetic 3/8 movements: one runs its figure in 8ths with the peer on the downbeat, one in
    16ths with the peer on the beats. Each lands in its own currency's profile and the pooled profile
    holds both."""
    rows: dict[int, list[NoteRow]] = {1: [], 2: []}
    for bar in range(1, MIN_PROFILE_BARS + 1):
        rows[1] += (_notes(actuator=1, bar=bar, offsets=[Fraction(0)])
                    + _notes(actuator=2, bar=bar, offsets=[Fraction(0), _E, 2 * _E]))
        rows[2] += (_notes(actuator=1, bar=bar, offsets=[Fraction(0), _E, 2 * _E])
                    + _notes(actuator=2, bar=bar, offsets=[k * _S for k in range(6)]))
    meta = {m: {"catalog_number": str(900 + m), "ordinal": 1, "title": "", "time_num": 3,
                "time_den": 8, "metre_changes": False} for m in (1, 2)}
    got = mine_peer_rhythm(rows_by_movement=rows, meta_by_movement=meta)
    assert got.currency_profiles["8th"][0].rates == (1.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    assert got.currency_profiles["16th"][0].rates == (1.0, 0.0, 1.0, 0.0, 1.0, 0.0)
    assert got.profiles[0].bars == 2 * MIN_PROFILE_BARS
    assert got.profiles[0].rates == (1.0, 0.0, 0.5, 0.0, 0.5, 0.0)
    assert got.single_onset_bars == 0 and got.currency_profile_excluded == {}
