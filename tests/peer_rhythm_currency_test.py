"""The peer's rhythm keyed by the figure's currency (stage M1w, design C S4.1; `planner.peer_rhythm_source`).

The coin stream is today's (one coin per bar and slot); only each span's thresholds are its currency's. Must-rejects:
an unprofiled (currency, metre) pair answered by the pooled profile; coins and rates on different slot grids.
"""
from types import SimpleNamespace

import pytest

from planner.peer_rhythm_source import _span_grammar
from planner.peer_rhythm_table import PeerRhythmTable

_COINS = ((0.1, 0.6, 0.3, 0.9), (0.5, 0.05, 0.95, 0.2))


def check_a_span_strikes_where_its_coin_falls_under_its_own_rate() -> None:
    g = _span_grammar(rates=(0.5, 0.5, 0.5, 0.5), coins=_COINS, tilt=1.0, scale={}, handover=frozenset(),
                      lift_bars=frozenset(), unit_bar=1,
                      restating=frozenset())
    assert g.patterns == ((0, 2), (1, 3))


def check_the_same_coins_under_a_sparser_currency_strike_a_subset() -> None:
    dense = _span_grammar(rates=(0.7, 0.7, 0.7, 0.7), coins=_COINS, tilt=1.0, scale={}, handover=frozenset(),
                          lift_bars=frozenset(), unit_bar=1,
                      restating=frozenset())
    sparse = _span_grammar(rates=(0.2, 0.2, 0.2, 0.2), coins=_COINS, tilt=1.0, scale={}, handover=frozenset(),
                           lift_bars=frozenset(), unit_bar=1,
                      restating=frozenset())
    assert all(set(s) <= set(d) for s, d in zip(sparse.patterns, dense.patterns))
    assert sparse.patterns != dense.patterns


def check_a_lift_bar_strikes_every_slot() -> None:
    g = _span_grammar(rates=(0.0,) * 4, coins=_COINS, tilt=1.0, scale={}, handover=frozenset(), lift_bars=frozenset({2}),
                      unit_bar=1, restating=frozenset())
    assert g.patterns == ((), (0, 1, 2, 3))


def check_coins_on_another_slot_grid_refuse() -> None:
    with pytest.raises(AssertionError, match="slot grid"):
        _span_grammar(rates=(0.5,) * 3, coins=_COINS, tilt=1.0, scale={}, handover=frozenset(), lift_bars=frozenset(), unit_bar=1,
                      restating=frozenset())


def check_an_unprofiled_currency_refuses_never_the_pooled_profile() -> None:
    table = SimpleNamespace(currency_profiles={"8th": {"3/4": "the 8th profile"}})
    assert PeerRhythmTable.currency_profile(table, metre="3/4", currency="8th") == "the 8th profile"
    with pytest.raises(AssertionError, match="never substitute the pooled"):
        PeerRhythmTable.currency_profile(table, metre="6/8", currency="8th")
    with pytest.raises(AssertionError, match="never substitute the pooled"):
        PeerRhythmTable.currency_profile(table, metre="3/4", currency="16th")
