"""Pure-core tests for the interior-cadence mine (`analysis.harmony.cadence_mine`).

The core is pure over already-read tuples, so it needs no DB. Every checker ships alongside a
must-REJECT fixture: a closed vocabulary that pools an unknown type silently is worthless, and
an aggregate that accepts an empty slice reports a vocabulary mined from nothing.
"""
import pytest

from analysis.harmony.cadence_mine import (
    aggregate, home_relative, movement_cadences,
)


def check_home_relative_reads_degree_and_mode():
    # A cadence in G under a C major home is the dominant; A minor is the submediant (cased minor).
    assert home_relative(home_key="C major", cadence_key="G major") == "V"
    assert home_relative(home_key="C major", cadence_key="A minor") == "vi"
    assert home_relative(home_key="A minor", cadence_key="C major") == "III"


def check_movement_cadences_maps_rows():
    rows = [(6, "IAC", 4, "G major", 0.8), (11, "HC", 2, "A minor", 0.7)]
    got = movement_cadences(home_key="C major", rows=rows)
    assert got == [(6, "IAC", 4, "V"), (11, "HC", 2, "vi")]


def check_movement_cadences_rejects_unknown_type():
    # A type outside the closed set must throw, never be pooled into 'unknown'.
    with pytest.raises(AssertionError):
        movement_cadences(home_key="C major", rows=[(6, "half-ish", 4, "G major", 0.8)])


def check_aggregate_counts_and_per_piece():
    pm = [
        ("BWV 1", [(6, "IAC", 4, "V"), (11, "PAC", 5, "V")]),
        ("BWV 2", []),                      # a real datum: no interior cadence stated
    ]
    agg = aggregate(per_movement=pm)
    assert agg["n_cadences"] == 2
    assert agg["type_counts"]["IAC"] == 1 and agg["type_counts"]["PAC"] == 1
    assert agg["token_counts"]["V"] == 2
    assert agg["type_by_token"]["V"]["PAC"] == 1
    assert agg["per_piece"]["zero_pieces"] == 1
    assert agg["per_piece"]["max"] == 2 and agg["per_piece"]["min"] == 0


def check_aggregate_rejects_empty_slice():
    with pytest.raises(AssertionError):
        aggregate(per_movement=[])
