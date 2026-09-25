"""The closing ritard is stated ONCE, not twice (#0344).

`liquidation_block` is always the LAST walked block and `transform_block_cell` augments its cell --
the slice's universal contract, "CLOSE with a written-out ritard: density collapses 2-5x". When the
walk puts `D.solo` last, that block ALSO rests the bass (seated T, never rendered), which is itself a
density collapse; stating both turned a running 3/4 prelude into three bare crotchets a bar with no bass
(`prelude Bb/22`, operator's ear: "completely out of place").

This mirrors the diminution's existing rule -- declined where the peer already carries the lift --
so both ends of the density arch now state their device once rather than stacking two.
"""

from fractions import Fraction

from common.domain import GestureCell
from composition_model.device_schedule_climax import transform_block_cell

_E: Fraction = Fraction(1, 8)
_PROBE: GestureCell = GestureCell(intervals=(5, -2), durations=(_E, _E, _E))


def _at(index: int, *, liquidation: int, rests_bass: bool) -> GestureCell:
    return transform_block_cell(
        index=index, climax=None, liquidation=liquidation, probe=_PROBE,
        peer_carries_lift=False, far_point=False, block_rests_a_voice=rests_bass)


def check_a_plain_liquidation_still_augments() -> None:
    """The must-reject: the ritard is the mined contract and must survive for every ordinary
    closing block -- declining it everywhere would delete the feature, not fix the stack."""
    got = _at(3, liquidation=3, rests_bass=False)
    assert got.durations == (_E * 2, _E * 2, _E * 2), got.durations
    assert got.intervals == _PROBE.intervals


def check_a_solo_liquidation_keeps_the_running_figure() -> None:
    """#0344: the solo block already collapses density by resting the bass, so it states the
    ritard by its own tacet and keeps the body's note value."""
    got = _at(3, liquidation=3, rests_bass=True)
    assert got.durations == _PROBE.durations, got.durations
    assert got is _PROBE


def check_a_non_liquidation_solo_is_untouched() -> None:
    """The rule is scoped to the liquidation block: a solo elsewhere in the walk is not a ritard
    and was never augmented, so nothing changes for it either way."""
    for rests in (True, False):
        assert _at(1, liquidation=3, rests_bass=rests) is _PROBE


def check_a_piece_with_no_liquidation_is_untouched() -> None:
    """`liquidation_block` returns None when the last block is too long to be a closing panel."""
    got = transform_block_cell(
        index=3, climax=None, liquidation=None, probe=_PROBE,
        peer_carries_lift=False, far_point=False, block_rests_a_voice=True)
    assert got is _PROBE
