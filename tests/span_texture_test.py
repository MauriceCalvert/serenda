"""SeatRole, SpanTexture and OwnerSchedule.turn_at: the planned texture's types (prelude_voices.md S4.3,
S4.6; S10 S1.0 C5). A seat's role, class, material and cause are closed sets, and a span seats its voices
in order with exactly one runner (role R, material figure) and one principal whose family names its
strike rule -- so every refusal
`__post_init__` states has a fixture here it must REJECT, matched on its message (E007).

The expected values are written by hand: the seat vocabularies, the rows and the turns are pinned here,
never read back through the code under test.
"""
import re

import pytest

from common.constants_texture import (
    PRINCIPAL_BY_FAMILY,
    SEAT_CLASSES,
    SEAT_MATERIALS,
    SEAT_ROLES,
)
from common.domain_span_texture import OwnerSchedule, OwnerTurn, SeatRole, SpanTexture, of_bars, seated_texture

_S: str = "soprano"
_B: str = "bass"
_SWAP: str = "swap_turn"
_MIGRATION: str = "migration"
_PEER_STRIKE: str = "runner_strong_onsets_and_drawn_slots"
_HELD_STRIKE: str = "strong_beats_and_window_start"


def _runner(voice: int) -> SeatRole:
    return SeatRole(voice=voice, role="R", klass="runner", material="figure", cause=_SWAP)


def _peer(voice: int) -> SeatRole:
    return SeatRole(voice=voice, role="C", klass="principal", material="peer", cause=_SWAP)


# ---- SeatRole: the closed vocabularies --------------------------------------------------------

def check_the_seat_vocabularies_are_the_closed_sets_the_design_names() -> None:
    """R/C/H/T; runner/principal/secondary; the ten materials, `quote` gone (Q3) and
    `dropped_after_render` living S1.0-S1.4 only."""
    assert SEAT_ROLES == frozenset({"R", "C", "H", "T"}), sorted(SEAT_ROLES)
    assert SEAT_CLASSES == frozenset({"runner", "principal", "secondary"}), sorted(SEAT_CLASSES)
    assert SEAT_MATERIALS == frozenset({
        "figure", "peer", "held", "suspension", "shadow", "leap", "pedal_holder", "line",
        "dropped_after_render", "rest"}), sorted(SEAT_MATERIALS)


def check_a_seat_in_every_closed_set_is_built() -> None:
    seat = SeatRole(voice=2, role="T", klass="secondary", material="rest", cause="phase")
    assert (seat.voice, seat.role, seat.klass, seat.material, seat.cause) == (2, "T", "secondary", "rest", "phase")


def check_a_seat_role_outside_its_set_is_refused() -> None:
    """`runner` is the CLASS; the role is the letter R."""
    with pytest.raises(AssertionError, match="role outside"):
        SeatRole(voice=0, role="runner", klass="runner", material="figure", cause=_SWAP)


def check_a_seat_class_outside_its_set_is_refused() -> None:
    """`companion` is the role C; the class is principal or secondary."""
    with pytest.raises(AssertionError, match="class outside"):
        SeatRole(voice=1, role="C", klass="companion", material="peer", cause=_SWAP)


def check_a_seat_material_outside_its_set_is_refused() -> None:
    """`quote` was removed from the material set by Q3."""
    with pytest.raises(AssertionError, match="material outside"):
        SeatRole(voice=1, role="C", klass="principal", material="quote", cause=_SWAP)


def check_a_seat_cause_outside_its_set_is_refused() -> None:
    """`gather` was in the design's first cause list and has no producer."""
    with pytest.raises(AssertionError, match="cause outside"):
        SeatRole(voice=0, role="R", klass="runner", material="figure", cause="gather")


# ---- SpanTexture: seats in order, one runner, one principal, the family's strike rule ---------

def check_a_soprano_led_texture_seats_the_runner_above_the_principal() -> None:
    texture = SpanTexture(seats=(_runner(0), _peer(1)), principal_family="spun_dialogue",
                          strike_rule=_PEER_STRIKE)
    assert (texture.runner, texture.principal) == (0, 1)


def check_a_bass_led_texture_reads_its_runner_and_principal_off_the_classes_not_the_order() -> None:
    """The principal seats first when the figure runs in the bass: the properties read the CLASS."""
    texture = SpanTexture(seats=(_peer(0), _runner(1)), principal_family="spun_dialogue",
                          strike_rule=_PEER_STRIKE)
    assert (texture.runner, texture.principal) == (1, 0)


def check_a_secondary_seat_between_them_is_accepted() -> None:
    """Secondaries join at S2; the type already seats one between the runner and the principal."""
    inner = SeatRole(voice=1, role="H", klass="secondary", material="held", cause=_SWAP)
    texture = SpanTexture(seats=(_runner(0), inner, _peer(2)), principal_family="spun_dialogue",
                          strike_rule=_PEER_STRIKE)
    assert (texture.runner, texture.principal) == (0, 2)


def check_every_principal_row_builds_a_valid_texture() -> None:
    """Every row's role and material are in the seat vocabularies and its strike rule is the one the
    type demands -- a row that could not seat a principal would refuse every span of its family.
    The family set is pinned by hand, so a new row must be added here too."""
    assert set(PRINCIPAL_BY_FAMILY) == {
        "spun_dialogue", "spun_gesture", "spun_suspension", "spun_parallel", "spun_leapbass", "pedal"}
    for family, (role, material, strike) in PRINCIPAL_BY_FAMILY.items():
        principal = SeatRole(voice=1, role=role, klass="principal", material=material, cause="spin")
        pedal = family == "pedal"
        texture = SpanTexture(seats=(_runner(0), principal), principal_family=family, strike_rule=strike,
                              holder_by_bar=("walk",) if pedal else (), phrase_index=0 if pedal else None,
                              drawn_at_bar=1 if pedal else None)
        assert (texture.runner, texture.principal, texture.principal_family) == (0, 1, family)


def check_seated_texture_seats_the_runner_and_the_familys_principal_in_voice_order() -> None:
    """A bass runner (v1) under a leaping-bass principal (v0): the seats come out in voice order, the principal
    carrying its family's row, both the turn's cause (S1.0 C6: the one construction)."""
    assert seated_texture(runner_voice=1, principal_voice=0, family="spun_leapbass", cause=_SWAP, principal_dropped=False) == SpanTexture(
        seats=(SeatRole(voice=0, role="C", klass="principal", material="leap", cause=_SWAP),
               SeatRole(voice=1, role="R", klass="runner", material="figure", cause=_SWAP)),
        principal_family="spun_leapbass", strike_rule="every_beat")


def check_seated_texture_carries_a_pedal_spans_holders() -> None:
    texture = seated_texture(runner_voice=0, principal_voice=1, family="pedal", cause="pedal", principal_dropped=False,
                             holder_by_bar=("walk", "drone"), phrase_index=3, drawn_at_bar=9)
    assert (texture.holder_by_bar, texture.phrase_index, texture.drawn_at_bar, texture.strike_rule) == (
        ("walk", "drone"), 3, 9, "holder_class_per_bar")


def check_seated_texture_refuses_a_family_with_no_row() -> None:
    with pytest.raises(AssertionError, match=re.escape("figure family 'spun_arpeggio' has no principal row")):
        seated_texture(runner_voice=0, principal_voice=1, family="spun_arpeggio", cause=_SWAP, principal_dropped=False)


def check_a_pedal_texture_must_carry_its_holders_and_no_other_may() -> None:
    """REJECT both halves of the pedal invariant (S1.0 C6): a pedal texture with no holder per bar, and a
    spun texture carrying one."""
    with pytest.raises(AssertionError, match="a PEDAL span texture carries its holder per bar"):
        seated_texture(runner_voice=0, principal_voice=1, family="pedal", cause="pedal", principal_dropped=False)
    with pytest.raises(AssertionError, match="a PEDAL span texture carries its holder per bar"):
        seated_texture(runner_voice=0, principal_voice=1, family="spun_gesture", cause=_SWAP, principal_dropped=False,
                       holder_by_bar=("walk",), phrase_index=0, drawn_at_bar=1)


def check_a_dropped_principal_is_tacet_and_named_dropped() -> None:
    """A D.solo span's principal (S1.0 C7): role T, material `dropped_after_render`, the family's strike rule
    kept; the texture names it among its dropped voices, the runner never."""
    texture = seated_texture(runner_voice=1, principal_voice=0, family="spun_dialogue", cause="solo",
                             principal_dropped=True)
    assert texture.seats[0] == SeatRole(voice=0, role="T", klass="principal", material="dropped_after_render",
                                        cause="solo")
    assert (texture.strike_rule, texture.dropped_voices, texture.runner) == (_PEER_STRIKE, frozenset({0}), 1)


def check_a_solo_that_drops_some_non_runners_but_not_all_is_refused() -> None:
    """A D.solo span keeps its runner ALONE (S1.0 C7): at N=3 a dropped principal beside a sounding secondary is
    no solo."""
    dropped = SeatRole(voice=1, role="T", klass="principal", material="dropped_after_render", cause="solo")
    secondary = SeatRole(voice=2, role="H", klass="secondary", material="held", cause="solo")
    with pytest.raises(AssertionError, match="a D.solo span keeps its runner ALONE"):
        SpanTexture(seats=(_runner(0), dropped, secondary), principal_family="spun_dialogue", strike_rule=_PEER_STRIKE)


def check_a_dropped_seat_that_is_not_tacet_is_refused() -> None:
    with pytest.raises(AssertionError, match="a seat dropped after render sounds nothing"):
        SeatRole(voice=0, role="C", klass="principal", material="dropped_after_render", cause=_SWAP)


def check_seats_out_of_voice_order_are_refused() -> None:
    with pytest.raises(AssertionError, match=re.escape("seats [1, 0] are not distinct voices in order")):
        SpanTexture(seats=(_runner(1), _peer(0)), principal_family="spun_dialogue", strike_rule=_PEER_STRIKE)


def check_a_duplicate_voice_is_refused() -> None:
    with pytest.raises(AssertionError, match=re.escape("seats [0, 0] are not distinct voices in order")):
        SpanTexture(seats=(_runner(0), _peer(0)), principal_family="spun_dialogue", strike_rule=_PEER_STRIKE)


def check_two_runners_are_refused() -> None:
    with pytest.raises(AssertionError, match=re.escape(
            "exactly one runner and one principal, got ['runner', 'runner', 'principal']")):
        SpanTexture(seats=(_runner(0), _runner(1), _peer(2)), principal_family="spun_dialogue",
                    strike_rule=_PEER_STRIKE)


def check_no_principal_is_refused() -> None:
    inner = SeatRole(voice=1, role="C", klass="secondary", material="peer", cause=_SWAP)
    with pytest.raises(AssertionError, match=re.escape(
            "exactly one runner and one principal, got ['runner', 'secondary']")):
        SpanTexture(seats=(_runner(0), inner), principal_family="spun_dialogue", strike_rule=_PEER_STRIKE)


def check_a_runner_seat_with_the_companion_role_is_refused() -> None:
    """The runner CLASS with the role C: a companion cannot run the figure."""
    runner = SeatRole(voice=0, role="C", klass="runner", material="figure", cause=_SWAP)
    with pytest.raises(AssertionError, match=re.escape(
            f"the runner seat {runner} must run the figure: role 'R', material 'figure'")):
        SpanTexture(seats=(runner, _peer(1)), principal_family="spun_dialogue", strike_rule=_PEER_STRIKE)


def check_a_runner_seat_with_the_peer_material_is_refused() -> None:
    """The runner CLASS and role R, but the peer's material: the runner's material is the figure."""
    runner = SeatRole(voice=0, role="R", klass="runner", material="peer", cause=_SWAP)
    with pytest.raises(AssertionError, match=re.escape(
            f"the runner seat {runner} must run the figure: role 'R', material 'figure'")):
        SpanTexture(seats=(runner, _peer(1)), principal_family="spun_dialogue", strike_rule=_PEER_STRIKE)


def check_a_family_with_no_principal_row_is_refused_by_name() -> None:
    with pytest.raises(AssertionError, match="family 'spun_arpeggio' has no principal row"):
        SpanTexture(seats=(_runner(0), _peer(1)), principal_family="spun_arpeggio", strike_rule=_PEER_STRIKE)


def check_a_strike_rule_not_the_familys_is_refused() -> None:
    """The dialogue's peer strikes on the runner's strong onsets, not on the held support's beats."""
    with pytest.raises(AssertionError, match=re.escape(
            f"family 'spun_dialogue' runs strike rule '{_PEER_STRIKE}', not '{_HELD_STRIKE}'")):
        SpanTexture(seats=(_runner(0), _peer(1)), principal_family="spun_dialogue", strike_rule=_HELD_STRIKE)


# ---- OwnerSchedule.turn_at --------------------------------------------------------------------

def _schedule() -> OwnerSchedule:
    """Bars 5-10: soprano swap 5-6, bass swap 7-8, bass migration 9, soprano swap 10."""
    return of_bars(first_bar=5, owners=[_S, _S, _B, _B, _B, _S],
                   causes=[_SWAP, _SWAP, _SWAP, _SWAP, _MIGRATION, _SWAP])


def check_turn_at_reads_the_turn_owning_the_first_bar() -> None:
    assert _schedule().turn_at(bar=5) == OwnerTurn(start=5, bars=2, owner=_S, cause=_SWAP)


def check_turn_at_reads_the_turn_owning_a_mid_turn_bar() -> None:
    assert _schedule().turn_at(bar=8) == OwnerTurn(start=7, bars=2, owner=_B, cause=_SWAP)


def check_turn_at_separates_a_cause_change_under_one_owner() -> None:
    assert _schedule().turn_at(bar=9) == OwnerTurn(start=9, bars=1, owner=_B, cause=_MIGRATION)


def check_turn_at_reads_the_turn_owning_the_last_bar() -> None:
    assert _schedule().turn_at(bar=10) == OwnerTurn(start=10, bars=1, owner=_S, cause=_SWAP)


def check_turn_at_refuses_a_bar_before_the_schedule() -> None:
    with pytest.raises(AssertionError, match=re.escape("bar 4 is not inside the owner schedule 5..10")):
        _schedule().turn_at(bar=4)


def check_turn_at_refuses_a_bar_after_the_schedule() -> None:
    with pytest.raises(AssertionError, match=re.escape("bar 11 is not inside the owner schedule 5..10")):
        _schedule().turn_at(bar=11)
