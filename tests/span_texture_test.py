"""SeatRole, SpanTexture and OwnerSchedule.turn_at: the planned texture's types (prelude_voices.md S4.3,
S4.6; S10 S1.0 C5). A seat's role, class, material and cause are closed sets, its seat target a MIDI note
(nvoice_parts.md S3.3, K4), a seat is T iff it rests (S1.4 B1), and a span seats its PARTS in order
(nvoice_parts.md S27) with exactly one runner (role R, material figure) and one principal whose family names
its strike rule, a T principal only a D.solo's, never a pedal span's, beside no sounding seat but the runner
(S4.4, hard), and which carries its runner's SIDE as a stamped bool (`runner_above`, nvoice_parts.md S4.5, K5)
-- so every refusal `__post_init__` states, each half of the S4.4
rule on its own text, has a fixture here it must REJECT, matched on its message (E007). `runner_alone`, the
one test of a solo span, is True on a T principal and False on a T secondary beside a sounding principal;
`sounding_secondaries` names a secondary seated anything but T, and no other part.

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
from common.domain_corun import CoRunMaterial
from common.domain_span_texture import SeatRole, SpanTexture, seated_texture
from common.domain_owner_schedule import OwnerSchedule, OwnerTurn, of_bars

_S: int = 0   # owner parts (formation part order, K2): the first part, the foundation at N=2
_B: int = 1
_SWAP: str = "swap_turn"
_MIGRATION: str = "migration"
_PEER_STRIKE: str = "runner_strong_onsets_and_drawn_slots"
_HELD_STRIKE: str = "strong_beats_and_window_start"
# Seat targets (concert MIDI, nvoice_parts.md S3.3): no rule below reads a seat's target but its own range check, so
# an ad hoc seat takes any MIDI note; the constructions distinguish the runner's from the principal's so a swap of
# the two is caught.
_TARGET: int = 60
_RUNNER_T: int = 52
_PRINCIPAL_T: int = 76
_TARGETS: dict[str, int] = {"runner_target": _RUNNER_T, "principal_target": _PRINCIPAL_T}


def _runner(voice: int) -> SeatRole:
    return SeatRole(part=voice, role="R", klass="runner", material="figure", cause=_SWAP, target=_TARGET)


def _peer(voice: int) -> SeatRole:
    return SeatRole(part=voice, role="C", klass="principal", material="peer", cause=_SWAP, target=_TARGET)


# ---- SeatRole: the closed vocabularies --------------------------------------------------------

def check_the_seat_vocabularies_are_the_closed_sets_the_design_names() -> None:
    """R/C/H/T; runner/principal/secondary; the ten materials, `quote` gone (Q3), `dropped_after_render` retired at
    S1.4 B1 (a T seat rests: it is not rendered) and `corun` the co-runner's (A3b)."""
    assert SEAT_ROLES == frozenset({"R", "C", "H", "T"}), sorted(SEAT_ROLES)
    assert SEAT_CLASSES == frozenset({"runner", "principal", "secondary"}), sorted(SEAT_CLASSES)
    assert SEAT_MATERIALS == frozenset({
        "figure", "peer", "held", "suspension", "shadow", "leap", "pedal_holder", "line", "corun", "rest"}), (
        sorted(SEAT_MATERIALS))


def check_a_seat_in_every_closed_set_is_built() -> None:
    seat = SeatRole(part=2, role="T", klass="secondary", material="rest", cause="phase", target=_TARGET)
    assert (seat.part, seat.role, seat.klass, seat.material, seat.cause, seat.target) == (
        2, "T", "secondary", "rest", "phase", _TARGET)


def check_a_seat_role_outside_its_set_is_refused() -> None:
    """`runner` is the CLASS; the role is the letter R."""
    with pytest.raises(AssertionError, match="role outside"):
        SeatRole(part=0, role="runner", klass="runner", material="figure", cause=_SWAP, target=_TARGET)


def check_a_seat_class_outside_its_set_is_refused() -> None:
    """`companion` is the role C; the class is principal or secondary."""
    with pytest.raises(AssertionError, match="class outside"):
        SeatRole(part=1, role="C", klass="companion", material="peer", cause=_SWAP, target=_TARGET)


def check_a_seat_material_outside_its_set_is_refused() -> None:
    """`quote` was removed from the material set by Q3."""
    with pytest.raises(AssertionError, match="material outside"):
        SeatRole(part=1, role="C", klass="principal", material="quote", cause=_SWAP, target=_TARGET)


def check_a_seat_cause_outside_its_set_is_refused() -> None:
    """`gather` was in the design's first cause list and has no producer."""
    with pytest.raises(AssertionError, match="cause outside"):
        SeatRole(part=0, role="R", klass="runner", material="figure", cause="gather", target=_TARGET)


@pytest.mark.parametrize("target", [128, -1, True, 64.0, "64", None])
def check_a_seat_target_that_is_no_midi_note_is_refused(target: object) -> None:
    """Must-reject (S3.3, K4): a seat's target is a MIDI note, an int 0..127 -- a bool or a float is none."""
    with pytest.raises(AssertionError, match=re.escape("the seat target is a MIDI note 0..127")):
        SeatRole(part=0, role="R", klass="runner", material="figure", cause=_SWAP,
                 target=target)  # type: ignore[arg-type]


@pytest.mark.parametrize("target", [0, 127])
def check_a_seat_target_at_either_end_of_midi_is_built(target: int) -> None:
    assert SeatRole(part=0, role="R", klass="runner", material="figure", cause=_SWAP, target=target).target == target


# ---- SpanTexture: seats in order, one runner, one principal, the family's strike rule ---------

def check_a_soprano_led_texture_seats_the_runner_above_the_principal() -> None:
    texture = SpanTexture(runner_above=True, seats=(_runner(0), _peer(1)), principal_family="spun_dialogue",
                          strike_rule=_PEER_STRIKE)
    assert (texture.runner, texture.principal) == (0, 1)


def check_the_runner_and_principal_targets_are_read_off_their_own_seats() -> None:
    """`runner_target` / `principal_target` read the seat of each CLASS, whichever part order the seats take."""
    runner = SeatRole(part=1, role="R", klass="runner", material="figure", cause=_SWAP, target=_RUNNER_T)
    principal = SeatRole(part=0, role="C", klass="principal", material="peer", cause=_SWAP, target=_PRINCIPAL_T)
    texture = SpanTexture(runner_above=False, seats=(principal, runner), principal_family="spun_dialogue",
                          strike_rule=_PEER_STRIKE)
    assert (texture.runner_target, texture.principal_target) == (_RUNNER_T, _PRINCIPAL_T)


def check_a_bass_led_texture_reads_its_runner_and_principal_off_the_classes_not_the_order() -> None:
    """The principal seats first when the figure runs in the bass: the properties read the CLASS."""
    texture = SpanTexture(runner_above=False, seats=(_peer(0), _runner(1)), principal_family="spun_dialogue",
                          strike_rule=_PEER_STRIKE)
    assert (texture.runner, texture.principal) == (1, 0)


def check_a_secondary_seat_between_them_is_accepted() -> None:
    """Secondaries join at S2; the type already seats one between the runner and the principal."""
    inner = SeatRole(part=1, role="H", klass="secondary", material="held", cause=_SWAP, target=_TARGET)
    texture = SpanTexture(runner_above=True, seats=(_runner(0), inner, _peer(2)), principal_family="spun_dialogue",
                          strike_rule=_PEER_STRIKE)
    assert (texture.runner, texture.principal) == (0, 2)


def check_every_principal_row_builds_a_valid_texture() -> None:
    """Every row's role and material are in the seat vocabularies and its strike rule is the one the
    type demands -- a row that could not seat a principal would refuse every span of its family.
    The family set is pinned by hand, so a new row must be added here too."""
    assert set(PRINCIPAL_BY_FAMILY) == {
        "spun_dialogue", "spun_gesture", "spun_suspension", "spun_parallel", "spun_leapbass", "pedal", "spun_corun"}
    for family, (role, material, strike) in PRINCIPAL_BY_FAMILY.items():
        corun = family == "spun_corun"
        principal = SeatRole(part=1, role=role, klass="principal", material=material,
                             cause="swell" if corun else "spin", target=_TARGET)
        pedal = family == "pedal"
        texture = SpanTexture(runner_above=True, seats=(_runner(0), principal), principal_family=family,
                              strike_rule=strike, holder_by_bar=("walk",) if pedal else (),
                              phrase_index=0 if pedal else None,
                              drawn_at_bar=1 if pedal else None, corun=_MATERIAL if corun else None)
        assert (texture.runner, texture.principal, texture.principal_family) == (0, 1, family)


_MATERIAL = CoRunMaterial(member="BWV 821", pace=("B", "F", "C"), direction=1, shape="line")


def check_a_corun_texture_is_refused_off_its_shape() -> None:
    """MUST REJECT (A3b design S5): a role-R principal under a non-corun family; a corun span under `swap_turn`; a
    corun texture with no material."""
    _role, material, strike = PRINCIPAL_BY_FAMILY["spun_corun"]

    def texture(*, family: str, role: str, cause: str, corun: CoRunMaterial | None) -> SpanTexture:
        principal = SeatRole(part=1, role=role, klass="principal", material=material, cause=cause, target=_TARGET)
        return SpanTexture(runner_above=True, seats=(_runner(0), principal), principal_family=family,
                           strike_rule=PRINCIPAL_BY_FAMILY[family][2], corun=corun)
    assert texture(family="spun_corun", role="R", cause="swell", corun=_MATERIAL).corun == _MATERIAL
    with pytest.raises(AssertionError, match="a co-run span"):
        texture(family="spun_dialogue", role="R", cause="spin", corun=None)
    with pytest.raises(AssertionError, match="a co-run span"):
        texture(family="spun_corun", role="R", cause="swap_turn", corun=_MATERIAL)
    with pytest.raises(AssertionError, match="a co-run span"):
        texture(family="spun_corun", role="R", cause="swell", corun=None)
    assert strike == "planned_corun_pace"


def check_seated_texture_seats_the_runner_and_the_familys_principal_in_voice_order() -> None:
    """A bass runner (v1) under a leaping-bass principal (v0): the seats come out in voice order, the principal
    carrying its family's row, both the turn's cause (S1.0 C6: the one construction)."""
    texture = seated_texture(runner=1, principal=0, runner_above=False, family="spun_leapbass", cause=_SWAP,
                             principal_tacet=False, **_TARGETS)
    assert texture == SpanTexture(
        seats=(SeatRole(part=0, role="C", klass="principal", material="leap", cause=_SWAP, target=_PRINCIPAL_T),
               SeatRole(part=1, role="R", klass="runner", material="figure", cause=_SWAP, target=_RUNNER_T)),
        principal_family="spun_leapbass", strike_rule="every_beat", runner_above=False)
    assert (texture.runner_target, texture.principal_target) == (_RUNNER_T, _PRINCIPAL_T)


@pytest.mark.parametrize("runner, principal", [(0, 1), (1, 0)])
def check_seated_texture_carries_the_side_it_is_stamped_with(runner: int, principal: int) -> None:
    """The side is STAMPED (nvoice_parts.md S10.6 item 54): the texture carries the `runner_above` its planner read
    off `Formation.partner_side` and derives it from nothing -- not the part order, so a stamp against the part order
    is kept as given (the across-bodies geometry of K7 may decide against it)."""
    for above in (True, False):
        texture = seated_texture(runner=runner, principal=principal, runner_above=above, family="spun_dialogue",
                                 cause=_SWAP, principal_tacet=False, **_TARGETS)
        assert texture.runner_above is above


@pytest.mark.parametrize("runner_above", [1, 0, None, "above", 1.0])
def check_a_runner_above_that_is_no_bool_is_refused(runner_above: object) -> None:
    """Must-reject (K5): the side is a bool -- an int (1 == True must not pass), None, a side word or a float is
    none -- refused by the type and by the one construction alike."""
    message = re.escape(f"span texture runner_above {runner_above!r} is not a bool")
    with pytest.raises(AssertionError, match=message):
        SpanTexture(seats=(_runner(0), _peer(1)), principal_family="spun_dialogue", strike_rule=_PEER_STRIKE,
                    runner_above=runner_above)  # type: ignore[arg-type]
    with pytest.raises(AssertionError, match=message):
        seated_texture(runner=0, principal=1, runner_above=runner_above,  # type: ignore[arg-type]
                       family="spun_dialogue", cause=_SWAP, principal_tacet=False, **_TARGETS)


def check_seated_texture_carries_a_pedal_spans_holders() -> None:
    texture = seated_texture(runner=0, principal=1, runner_above=True, family="pedal", cause="pedal",
                             principal_tacet=False, holder_by_bar=("walk", "drone"), phrase_index=3, drawn_at_bar=9,
                             **_TARGETS)
    assert (texture.holder_by_bar, texture.phrase_index, texture.drawn_at_bar, texture.strike_rule) == (
        ("walk", "drone"), 3, 9, "holder_class_per_bar")


def check_seated_texture_refuses_a_family_with_no_row() -> None:
    with pytest.raises(AssertionError, match=re.escape("figure family 'spun_arpeggio' has no principal row")):
        seated_texture(runner=0, principal=1, runner_above=True, family="spun_arpeggio", cause=_SWAP,
                       principal_tacet=False, **_TARGETS)


def check_a_pedal_texture_must_carry_its_holders_and_no_other_may() -> None:
    """REJECT both halves of the pedal invariant (S1.0 C6): a pedal texture with no holder per bar, and a
    spun texture carrying one."""
    with pytest.raises(AssertionError, match="a PEDAL span texture carries its holder per bar"):
        seated_texture(runner=0, principal=1, runner_above=True, family="pedal", cause="pedal",
                       principal_tacet=False, **_TARGETS)
    with pytest.raises(AssertionError, match="a PEDAL span texture carries its holder per bar"):
        seated_texture(runner=0, principal=1, runner_above=True, family="spun_gesture", cause=_SWAP,
                       principal_tacet=False, holder_by_bar=("walk",), phrase_index=0, drawn_at_bar=1, **_TARGETS)


def _tacet(voice: int, *, klass: str = "principal", cause: str = "solo") -> SeatRole:
    return SeatRole(part=voice, role="T", klass=klass, material="rest", cause=cause, target=_TARGET)


def check_a_tacet_principal_rests_and_keeps_its_strike_rule() -> None:
    """A D.solo span's principal (S1.0 C7; S1.4 B1): role T, material `rest`, the family's strike rule kept
    (recorded, not run); the texture names it among its tacet voices, the runner never."""
    texture = seated_texture(runner=1, principal=0, runner_above=False, family="spun_dialogue", cause="solo",
                             principal_tacet=True, **_TARGETS)
    assert texture.seats[0] == SeatRole(part=0, role="T", klass="principal", material="rest", cause="solo",
                                        target=_PRINCIPAL_T)
    assert (texture.strike_rule, texture.tacet_parts, texture.runner) == (_PEER_STRIKE, frozenset({0}), 1)
    assert texture.runner_alone


def check_a_sounding_texture_seats_no_voice_tacet() -> None:
    texture = seated_texture(runner=0, principal=1, runner_above=True, family="spun_dialogue", cause=_SWAP,
                             principal_tacet=False, **_TARGETS)
    assert texture.tacet_parts == frozenset()
    assert not texture.runner_alone


def check_an_n3_solo_rests_every_non_runner() -> None:
    """The S4.4 hard rule holds at every N: a D.solo at N=3 seats its principal AND its secondary T."""
    texture = SpanTexture(runner_above=True, seats=(_runner(0), _tacet(1), _tacet(2, klass="secondary")),
                          principal_family="spun_dialogue", strike_rule=_PEER_STRIKE)
    assert (texture.runner, texture.tacet_parts, texture.runner_alone) == (0, frozenset({1, 2}), True)


def check_a_tacet_secondary_beside_a_sounding_principal_is_no_solo() -> None:
    """A structural rest at N=3 -- a T secondary, the principal sounding -- is admitted by the type and is NOT a
    runner-alone span: `runner_alone` reads the principal, never merely whether some voice is T."""
    texture = SpanTexture(runner_above=True, seats=(_runner(0), _peer(1), _tacet(2, klass="secondary", cause=_SWAP)),
                          principal_family="spun_dialogue", strike_rule=_PEER_STRIKE)
    assert (texture.tacet_parts, texture.runner_alone) == (frozenset({2}), False)


# ---- sounding_secondaries: the secondaries a render would have to voice (the render refuses any before S3a) ------

def check_a_held_secondary_between_the_runner_and_the_principal_sounds() -> None:
    """A secondary seated H (held) sounds: it is the one part `sounding_secondaries` names -- never the runner or the
    principal, whatever they seat."""
    inner = SeatRole(part=1, role="H", klass="secondary", material="held", cause=_SWAP, target=_TARGET)
    texture = SpanTexture(runner_above=True, seats=(_runner(0), inner, _peer(2)), principal_family="spun_dialogue",
                          strike_rule=_PEER_STRIKE)
    assert texture.sounding_secondaries == frozenset({1})


@pytest.mark.parametrize("seats, why", [
    ((_runner(0), _peer(1)), "an N=2 texture seats no secondary"),
    ((_runner(0), _peer(1), _tacet(2, klass="secondary", cause=_SWAP)), "a T secondary rests"),
    ((_runner(0), _tacet(1), _tacet(2, klass="secondary")), "a solo rests its secondary with its principal"),
], ids=["n2", "tacet_secondary", "n3_solo"])
def check_no_secondary_sounds_where_none_is_seated_or_every_one_rests(seats: tuple[SeatRole, ...], why: str) -> None:
    """Must-reject half: a T secondary is no sounding one, and a texture seating none names none."""
    texture = SpanTexture(runner_above=True, seats=seats, principal_family="spun_dialogue", strike_rule=_PEER_STRIKE)
    assert texture.sounding_secondaries == frozenset(), why


def check_the_retired_dropped_after_render_material_is_refused() -> None:
    """Must-reject: `dropped_after_render` left the material set at S1.4 B1 (no seat is rendered and dropped)."""
    with pytest.raises(AssertionError, match="material outside"):
        SeatRole(part=0, role="T", klass="principal", material="dropped_after_render", cause="solo", target=_TARGET)


@pytest.mark.parametrize("role, material", [("T", "peer"), ("C", "rest")])
def check_a_tacet_seat_rests_and_only_a_tacet_seat_does(role: str, material: str) -> None:
    """Must-reject both halves of T iff `rest`: a T seat with a sounding material, and `rest` on a C seat."""
    with pytest.raises(AssertionError, match="a tacet seat rests and only a tacet seat does"):
        SeatRole(part=1, role=role, klass="principal", material=material, cause="solo", target=_TARGET)


def check_a_tacet_principal_outside_a_solo_is_refused() -> None:
    """Must-reject: a T principal is a D.solo's -- under the plain `spin` cause it is no solo (S4.4, hard)."""
    with pytest.raises(AssertionError, match="rests under cause 'spin', which is no solo"):
        SpanTexture(runner_above=True, seats=(_runner(0), _tacet(1, cause="spin")), principal_family="spun_dialogue",
                    strike_rule=_PEER_STRIKE)


def check_an_n3_tacet_principal_beside_a_sounding_secondary_is_refused() -> None:
    """Must-reject: a D.solo span keeps its runner ALONE at every N -- a T principal beside a sounding (held)
    secondary is no solo."""
    secondary = SeatRole(part=2, role="H", klass="secondary", material="held", cause="solo", target=_TARGET)
    with pytest.raises(AssertionError, match="a non-runner sounds beside the T principal v1"):
        SpanTexture(runner_above=True, seats=(_runner(0), _tacet(1), secondary), principal_family="spun_dialogue",
                    strike_rule=_PEER_STRIKE)


def check_a_tacet_pedal_principal_is_refused() -> None:
    """Must-reject: a pedal span's principal holds the pedal bar by bar, so a solo never rests it -- refused at
    the plan, where the render would have rendered the pedal and then refused the note in its T voice."""
    with pytest.raises(AssertionError, match="a pedal span's principal holds its pedal bar by bar"):
        seated_texture(runner=0, principal=1, runner_above=True, family="pedal", cause="solo", principal_tacet=True,
                       holder_by_bar=("walk",), phrase_index=0, drawn_at_bar=1, **_TARGETS)


def check_seats_out_of_voice_order_are_refused() -> None:
    with pytest.raises(AssertionError, match=re.escape("seats [1, 0] are not distinct parts in order")):
        SpanTexture(runner_above=False, seats=(_runner(1), _peer(0)), principal_family="spun_dialogue",
                    strike_rule=_PEER_STRIKE)


def check_a_duplicate_voice_is_refused() -> None:
    with pytest.raises(AssertionError, match=re.escape("seats [0, 0] are not distinct parts in order")):
        SpanTexture(runner_above=True, seats=(_runner(0), _peer(0)), principal_family="spun_dialogue",
                    strike_rule=_PEER_STRIKE)


def check_two_runners_are_refused() -> None:
    with pytest.raises(AssertionError, match=re.escape(
            "exactly one runner and one principal, got ['runner', 'runner', 'principal']")):
        SpanTexture(runner_above=True, seats=(_runner(0), _runner(1), _peer(2)), principal_family="spun_dialogue",
                    strike_rule=_PEER_STRIKE)


def check_no_principal_is_refused() -> None:
    inner = SeatRole(part=1, role="C", klass="secondary", material="peer", cause=_SWAP, target=_TARGET)
    with pytest.raises(AssertionError, match=re.escape(
            "exactly one runner and one principal, got ['runner', 'secondary']")):
        SpanTexture(runner_above=True, seats=(_runner(0), inner), principal_family="spun_dialogue",
                    strike_rule=_PEER_STRIKE)


def check_a_runner_seat_with_the_companion_role_is_refused() -> None:
    """The runner CLASS with the role C: a companion cannot run the figure."""
    runner = SeatRole(part=0, role="C", klass="runner", material="figure", cause=_SWAP, target=_TARGET)
    with pytest.raises(AssertionError, match=re.escape(
            f"the runner seat {runner} must run the figure: role 'R', material 'figure'")):
        SpanTexture(runner_above=True, seats=(runner, _peer(1)), principal_family="spun_dialogue",
                    strike_rule=_PEER_STRIKE)


def check_a_runner_seat_with_the_peer_material_is_refused() -> None:
    """The runner CLASS and role R, but the peer's material: the runner's material is the figure."""
    runner = SeatRole(part=0, role="R", klass="runner", material="peer", cause=_SWAP, target=_TARGET)
    with pytest.raises(AssertionError, match=re.escape(
            f"the runner seat {runner} must run the figure: role 'R', material 'figure'")):
        SpanTexture(runner_above=True, seats=(runner, _peer(1)), principal_family="spun_dialogue",
                    strike_rule=_PEER_STRIKE)


def check_a_family_with_no_principal_row_is_refused_by_name() -> None:
    with pytest.raises(AssertionError, match="family 'spun_arpeggio' has no principal row"):
        SpanTexture(runner_above=True, seats=(_runner(0), _peer(1)), principal_family="spun_arpeggio",
                    strike_rule=_PEER_STRIKE)


def check_a_strike_rule_not_the_familys_is_refused() -> None:
    """The dialogue's peer strikes on the runner's strong onsets, not on the held support's beats."""
    with pytest.raises(AssertionError, match=re.escape(
            f"family 'spun_dialogue' runs strike rule '{_PEER_STRIKE}', not '{_HELD_STRIKE}'")):
        SpanTexture(runner_above=True, seats=(_runner(0), _peer(1)), principal_family="spun_dialogue",
                    strike_rule=_HELD_STRIKE)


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
