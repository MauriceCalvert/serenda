"""Tests for the shared surface-currency definition (`common.currency`).

One definition read by the prelude break-grammar mine and by the Bach-finals vocabulary, so the
class boundaries are pinned here once. Every classifier ships with an input it must REJECT.
"""
import pytest

from common.currency import currency_class, currency_index, currency_of, faster


def check_currency_index_bins_by_class_floor():
    assert currency_index(0.25) == 0 and currency_index(0.125) == 0       # 8th or slower
    assert currency_index(0.0625) == 1                                      # 16th
    assert currency_index(1 / 24) == 2                                      # triplet 16th
    assert currency_index(0.03125) == 3 and currency_index(0.0052) == 3    # 32nd floor


def check_currency_of_names_a_single_running_value():
    """A piece's running note value read as a class: 1/16 is the 16th currency, 1/8 and slower the
    8th floor, 1/32 the 32nd ceiling."""
    assert currency_of(1 / 16) == "16th"
    assert currency_of(1 / 8) == "8th" and currency_of(1 / 4) == "8th"
    assert currency_of(1 / 32) == "32nd"


def check_currency_of_rejects_a_negative_value():
    with pytest.raises(AssertionError):
        currency_of(-1 / 16)


def check_currency_class_ignores_a_grace_note_below_the_floor_share():
    durations = [0.0625] * 20 + [0.0052]
    assert currency_class(durations) == "16th"
    assert currency_class([0.0625] * 20 + [0.03125] * 3) == "32nd"


def check_currency_class_rejects_an_empty_window():
    with pytest.raises(AssertionError):
        currency_class([])


def check_faster_orders_the_classes_and_rejects_unknown():
    assert faster("32nd", "16th") and faster("16th_triplet", "16th") and not faster("8th", "16th")
    with pytest.raises(AssertionError):
        faster("64th", "16th")
