"""Falsifiable tests for the held-pedal reading of a device-schedule body (device_schedule_pedal,
prelude_break_plan.md B1b).

The harmony walk must be told exactly the bars a SPUN pedal holds (and nothing on a body without
one); the swell exemption must name every pedal block of either kind; a pedal crossing a key seam
must be refused, because the bass it holds would move.
"""
import pytest

from composition_model.device_schedule_pedal import held_degrees, pedal_blocks

_HOME: list[tuple[int, str]] = [(1, "C")]


def check_a_spun_opening_pedal_holds_its_degree_over_its_bars_only():
    """REJECTS a reading that also holds the VM gather (it keeps its own arc harmony) or that
    indexes by absolute bar instead of body index."""
    blocks = [(1, 3, "D.pedal.tonic"), (4, 15, "D.trade"), (19, 2, "D.pedal")]
    assert held_degrees(blocks=blocks, key_journey=_HOME) == {0: 1, 1: 1, 2: 1}


def check_a_body_without_a_spun_pedal_holds_nothing():
    """The `prelude` guarantee: its walk and close draw are unchanged. REJECTS any held bar here."""
    blocks = [(1, 15, "D.trade"), (16, 3, "D.sequence.down"), (19, 2, "D.pedal")]
    assert held_degrees(blocks=blocks, key_journey=_HOME) == {}


def check_a_split_opening_pedal_is_one_held_run_in_one_key():
    blocks = [(1, 2, "D.pedal.tonic"), (3, 1, "D.pedal.tonic"), (4, 15, "D.trade")]
    assert held_degrees(blocks=blocks, key_journey=_HOME) == {0: 1, 1: 1, 2: 1}
    with pytest.raises(AssertionError, match="crosses a key seam"):
        held_degrees(blocks=blocks, key_journey=[(1, "C"), (3, "G")])


def check_every_pedal_block_of_either_kind_is_named_for_the_swell_exemption():
    """REJECTS an exemption that misses the VM gather (a swell there was a silent no-op that widened
    the pedal) or that names a spin block."""
    blocks = [(1, 3, "D.pedal.tonic"), (4, 15, "D.trade"), (19, 3, "D.sequence.up"), (22, 2, "D.pedal")]
    assert pedal_blocks(blocks=blocks) == frozenset({0, 3})
