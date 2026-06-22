"""Layer 2 (geometry) tests, including the s10 falsifiable fixture: a forced
wide-leap adjacency must be pruned at a tight cap, and a near-cap one accepted -
falsifiability needs both sides."""

from chromatic.cp_types import ChordRegion, Derivation, ProductionNode
from chromatic.geometry import _voice_against, region_pcs, voice

_DUMMY = ProductionNode(
    symbol="Piece", key="C", production_id="piece_frame", children=(), region=None,
)


def _deriv(*regions: ChordRegion) -> Derivation:
    return Derivation(tree=_DUMMY, regions=regions, logprob=0.0)


def _t(key: str) -> ChordRegion:
    return ChordRegion(numeral="I", function="T", key=key, remoteness=0)


def check_common_tone_retention_is_zero_cost() -> None:
    # Two identical chords: a held voicing, zero displacement.
    init = (60, 64, 67)
    pitches, cost = _voice_against(prev=init, pcs=region_pcs(_t("C")))
    assert cost == 0.0
    assert pitches == init


def check_tritone_leap_exceeds_cost_of_diatonic_move() -> None:
    init = (60, 64, 67)   # C major
    _, fifth_cost = _voice_against(prev=init, pcs=region_pcs(_t("G")))
    _, tritone_cost = _voice_against(prev=init, pcs=region_pcs(_t("Gb")))
    assert fifth_cost <= 3
    assert tritone_cost >= 6
    assert tritone_cost > fifth_cost


def check_wide_leap_is_pruned_at_tight_cap() -> None:
    # Falsifiable fixture (s10): C -> Gb (tritone, cost 6) must be pruned at a
    # cap of 4, and accepted at 8. Both sides demonstrated.
    deriv = _deriv(_t("C"), _t("Gb"))
    assert voice(derivation=deriv, cap=4) is None
    accepted = voice(derivation=deriv, cap=8)
    assert accepted is not None
    assert accepted.vl_cost == (6.0,)


def check_near_cap_move_is_accepted() -> None:
    # C -> G (a fifth, cost 3) survives a cap of 4 (the near-cap side).
    deriv = _deriv(_t("C"), _t("G"))
    skeleton = voice(derivation=deriv, cap=4)
    assert skeleton is not None
    assert skeleton.vl_cost[0] <= 4


def check_voice_returns_costs_for_every_adjacency() -> None:
    deriv = _deriv(_t("C"), _t("G"), _t("C"))
    skeleton = voice(derivation=deriv)
    assert skeleton is not None
    assert len(skeleton.voicing) == 3
    assert len(skeleton.vl_cost) == 2
