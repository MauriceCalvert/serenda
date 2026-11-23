"""The global stereo, left-hand seat and balance rules (operator rulings 2026-09-16, render_mix.md section
5.3): every consort's pans, a keyboard's level seats, and a keyboard-accompanies-solo consort's mixes /
levels / ducks, are derived at load -- over the BODIES of the formation the consort binds (`PartSpec.body`,
the parts core's K9b), never its instruments.

Each fixture places its rows on a formation: a shipped one by name, or one built past the loader (`_formation`)
for a shape no shipped formation has -- four bodies, and bodies that share an instrument stem, which the old
by-instrument grouping merged. Must-reject fixtures: five or more bodies; two keyboards beside a solo instrument;
a registration chain; a derived seat below the mix floor; a registration naming itself; an authored level_db on a
keyboard's bass or upper hand (0.0 included); a consort of placeholders only; a non-bool placeholder. A body's parts
out of part order is the formation loader's refusal now (`common.formation_rules`, the must-reject below and in
tests/formation_load_test.py), not this rule's. The holds pin each rule's values and the shipped consorts the rules
were ruled from: flute_harpsichord (the ear's A/B), harpsichord4 (the seat on the real bass), violin_isolation
(centred), harp (its authored seat kept), organ_trio (three one-part bodies on one three-actuator organ: three pans, no keyboard; S6.1's
keyboard is two or more parts on a multi-actuator instrument, so one hand alone is a single-line player).
"""
import pytest

from common.constants_formation import (
    HOME_BAND_CENTRE, PART_BAND_OWN, PART_FUNCTION_FOUNDATION, PART_FUNCTION_LINE, STAVES_ONE,
)
from common.domain_formation import BodySpec, Formation, HomeSource, PartSpec, PresenceSpec
from common.formation_load import load_formation
from common.formation_rules import validate
from mix import consort_accompaniment, consort_keyboard_seat
from mix.balance_house import HouseBalance, load_house_balance
from mix.consort import build_consort, load_consort
from mix.consort_accompaniment import DerivedBalance, derive_balance
from mix.consort_descriptor import Consort
from mix.consort_stereo import consort_bodies, derive_pans
from humanisation.target_loader import load_target
from mix.instrument_mix import InstrumentMix, load_instrument_mix
from tests.formed_scoring import with_bodies_reversed

_Placed = tuple[Consort, Formation]


def _formation(*bodies: str) -> Formation:
    """A formation built PAST the loader: part i (named `p<i>`) on body `bodies[i]`, each body's order its parts
    in part order, the last part the foundation. Validated by the formation rules, so only the loader's file
    parse is skipped."""
    parts = tuple(PartSpec(name=f"p{i}", body=body, band=PART_BAND_OWN, label=f"p{i}",
                           function=PART_FUNCTION_FOUNDATION if i == len(bodies) - 1 else PART_FUNCTION_LINE,
                           home=HomeSource(kind=HOME_BAND_CENTRE, half_width=5))
                  for i, body in enumerate(bodies))
    specs = tuple(BodySpec(name=name, order=tuple(p.name for p in parts if p.body == name), hand_span=None,
                           staves=STAVES_ONE, staff_of=()) for name in dict.fromkeys(bodies))
    formation = Formation(name="probe", parts=parts, bodies=specs, home_groups=(),
                          eligible=tuple(p.name for p in parts), presence=PresenceSpec(tacet_causes=(),
                          silent_bar_share=None), fusion_max_bars=1, collision_max_beats=1)
    validate(f=formation, where="the probe formation")
    return formation


def _placed(formation: Formation | str, *rows: tuple) -> _Placed:
    """Rows of (instrument, mix, actuator or None, level_db or None[, extra voice keys]) bound to *formation*'s
    parts in order (a shipped formation by name, or a built one)."""
    shape: Formation = load_formation(formation) if isinstance(formation, str) else formation
    assert len(rows) == len(shape.parts), f"{shape.name} has {len(shape.parts)} parts, got {len(rows)} rows"
    voices: list[dict] = []
    for index, (instrument, mix, actuator, level_db, *extra) in enumerate(rows):
        voice: dict = {"index": index, "part": shape.parts[index].name, "instrument": instrument,
                       "profile": "harpsichord", "mix": mix}
        if level_db is not None:
            voice["level_db"] = level_db
        if actuator is not None:
            voice["actuator"] = actuator
        voice.update(*extra)
        voices.append(voice)
    return build_consort(data={"formation": shape.name, "voices": voices}, name="probe"), shape


def _keyboard(count: int, instrument: str = "harpsichord") -> _Placed:
    formation: str = {2: "keyboard_2", 3: "keyboard_3_rh", 4: "keyboard_4_rh"}[count]
    return _placed(formation, *[(instrument, instrument, None, None)] * count)


def _pans(placed: _Placed) -> tuple[float, ...]:
    return derive_pans(*placed)


def _balance(placed: _Placed) -> DerivedBalance:
    return derive_balance(placed[0], consort_bodies(*placed))


# The ear-tuned house dB values these rules APPLY (data/humanisation/balance.yaml). Read, never
# pinned: restating an ear-tuned number in a test only breaks when the ear changes.
_SEAT: float = load_house_balance().keyboard_bass_seat_db
_ACCOMP_LEVELS: tuple[float, ...] = (
    0.0,
    load_house_balance().accompanying_keyboard_db,
    load_house_balance().accompanying_keyboard_db + _SEAT,
)


# --- S1: one body --------------------------------------------------------------------------------------


def check_a_keyboard_duet_spreads_treble_right_bass_left() -> None:
    assert _pans(_keyboard(2)) == (0.35, -0.35)


def check_a_three_voice_keyboard_centres_its_middle_voice() -> None:
    assert _pans(_keyboard(3)) == (0.35, 0.0, -0.35)


def check_a_four_voice_keyboard_spaces_its_inner_voices_evenly_by_seat() -> None:
    pans: tuple[float, ...] = _pans(_keyboard(4))
    assert pans[0] == 0.35 and pans[3] == pytest.approx(-0.35)
    assert pans[1] == pytest.approx(0.35 - 0.7 / 3) and pans[2] == pytest.approx(-0.35 + 0.7 / 3)


def check_a_keyboard_spreads_by_its_bodys_order_not_the_part_index() -> None:
    """FALSIFIABLE: read bottom to top, the body's order puts part 1 first (right) and part 0 last (left)."""
    consort, formation = _keyboard(2)
    assert derive_pans(consort, with_bodies_reversed(formation)) == (-0.35, 0.35)


def check_a_single_actuator_body_stays_centred() -> None:
    assert _pans(_placed("one_player_2", ("violin", "violin", None, 0.0), ("violin", "violin", None, 0.0))) == (
        0.0, 0.0)


def check_the_harp_declares_one_actuator_so_its_consort_stays_centred() -> None:
    assert load_consort("harp", voice_count=2)[1].pans == (0.0, 0.0)


# --- S2, S3, S4: several bodies ----------------------------------------------------------------------------


def check_two_bodies_put_the_first_left_and_the_second_right() -> None:
    assert _pans(_placed("duo_2", ("flute_concert", "flute_concert", None, 0.0),
                         ("cello", "cello", None, 0.0))) == (-0.5, 0.5)


def check_a_keyboards_hands_share_its_position_beside_another_body() -> None:
    assert _pans(_placed("obbligato_1", ("flute_concert", "flute_concert", None, 0.0),
                         ("harpsichord", "harpsichord", "right_hand", None),
                         ("harpsichord", "harpsichord", "left_hand", None))) == (-0.5, 0.5, 0.5)


def check_three_bodies_seat_the_foundations_body_centre() -> None:
    assert _pans(_placed("trio_3", ("flute_concert", "flute_concert", None, 0.0),
                         ("recorder_bass", "recorder_bass", None, 0.0),
                         ("bassoon", "bassoon", None, 0.0))) == (-0.5, 0.5, 0.0)


def check_four_bodies_alternate_sides_outside_in() -> None:
    """S4 (R4): every adjacent pair on opposite sides, the outer pair widest -- in formation order, never by
    instrument (the two flutes are two bodies, each its own position)."""
    placed: _Placed = _placed(_formation("a", "b", "c", "d"), ("flute_concert", "flute_concert", None, 0.0),
                              ("flute_concert", "flute_concert", None, 0.0),
                              ("recorder_bass", "recorder_bass", None, 0.0), ("bassoon", "bassoon", None, 0.0))
    assert _pans(placed) == (-0.6, 0.6, -0.2, 0.2)


def check_four_bodies_place_a_body_once_whatever_its_part_count() -> None:
    """A keyboard body beside three single-line bodies is still ONE of four positions: its hands share it."""
    placed: _Placed = _placed(_formation("k", "k", "b", "c", "d"),
                              ("harpsichord", "harpsichord", "right_hand", None),
                              ("harpsichord", "harpsichord", "left_hand", None),
                              ("flute_concert", "flute_concert", None, 0.0), ("oboe", "oboe", None, 0.0),
                              ("bassoon", "bassoon", None, 0.0))
    assert _pans(placed) == (-0.6, -0.6, 0.6, -0.2, 0.2)


def check_refuses_five_bodies() -> None:
    placed: _Placed = _placed(_formation("a", "b", "c", "d", "e"), ("flute_concert", "flute_concert", None, 0.0),
                              ("oboe", "oboe", None, 0.0), ("recorder_alto", "recorder_alto", None, 0.0),
                              ("recorder_bass", "recorder_bass", None, 0.0), ("bassoon", "bassoon", None, 0.0))
    with pytest.raises(AssertionError, match="no stereo rule is defined yet for five or more bodies"):
        _pans(placed)


# --- the body is the formation's, never the instrument ----------------------------------------------------


def check_two_players_on_one_instrument_are_two_bodies_and_two_pans() -> None:
    """FALSIFIABLE: grouped by instrument the two flutes would be one body, both centred."""
    placed: _Placed = _placed("duo_2", ("flute_concert", "flute_concert", None, 0.0),
                              ("flute_concert", "flute_concert", None, 0.0))
    assert consort_bodies(*placed) == ((0,), (1,))
    assert _pans(placed) == (-0.5, 0.5)


def check_bodies_sharing_a_stem_past_the_loader_keep_one_position_each() -> None:
    """FALSIFIABLE: three players, the first two on one stem. Grouped by instrument they were two bodies (the
    flutes left, the bassoon right); by the formation's bodies they are three, the foundation's centre."""
    placed: _Placed = _placed(_formation("player_1", "player_2", "player_3"),
                              ("flute_concert", "flute_concert", None, 0.0),
                              ("flute_concert", "flute_concert", None, 0.0), ("bassoon", "bassoon", None, 0.0))
    assert consort_bodies(*placed) == ((0,), (1,), (2,))
    assert _pans(placed) == (-0.5, 0.5, 0.0)


def check_one_player_on_one_instrument_is_one_body() -> None:
    placed: _Placed = _placed("one_player_2", ("flute_concert", "flute_concert", None, 0.0),
                              ("flute_concert", "flute_concert", None, 0.0))
    assert consort_bodies(*placed) == ((0, 1),)
    assert _pans(placed) == (0.0, 0.0)


def check_a_body_split_in_part_order_is_the_formation_loaders_refusal() -> None:
    """The adjacency the stereo rule once re-checked is the formation's contiguity (`common.formation_rules`)."""
    with pytest.raises(AssertionError, match="contiguous"):
        _formation("a", "b", "a")


# --- placeholders: the rules count sounding bodies only ---------------------------------------------------


_PLACEHOLDER: dict = {"placeholder": True}


def check_a_placeholder_places_no_body_and_sits_centre() -> None:
    placed: _Placed = _placed("duo_2", ("violin", "violin", None, None), ("cello", "cello", None, None, _PLACEHOLDER))
    assert consort_bodies(*placed) == ((0,),)
    assert _pans(placed) == (0.0, 0.0)


def check_a_keyboard_beside_a_placeholder_still_spreads_as_one_body() -> None:
    placed: _Placed = _placed("keyboard_3_rh", *[("harpsichord", "harpsichord", None, None)] * 2,
                              ("harpsichord", "harpsichord", None, None, _PLACEHOLDER))
    assert _pans(placed) == (0.35, -0.35, 0.0)
    assert _balance(placed).levels == (0.0, _SEAT, 0.0)


def check_a_placeholder_between_two_players_leaves_both_sounding() -> None:
    placed: _Placed = _placed(_formation("a", "b", "c"), ("violin", "violin", None, None),
                              ("cello", "cello", None, None, _PLACEHOLDER), ("violin", "violin", None, None))
    assert consort_bodies(*placed) == ((0,), (2,))
    assert _pans(placed) == (-0.5, 0.0, 0.5)


def check_violin_solo_centres_its_violin_and_keeps_its_levels_and_ducks() -> None:
    mix = load_consort("violin_isolation", voice_count=2)[1]
    assert mix.pans == (0.0, 0.0)
    assert mix.levels == (0.0, 0.0) and mix.ducks == (True, True)


def check_refuses_a_consort_of_placeholders_only() -> None:
    placed: _Placed = _placed("duo_2", ("violin", "violin", None, None, _PLACEHOLDER),
                              ("cello", "cello", None, None, _PLACEHOLDER))
    with pytest.raises(AssertionError, match="every voice is a placeholder"):
        consort_bodies(*placed)


def check_refuses_a_placeholder_that_is_not_a_bool() -> None:
    with pytest.raises(AssertionError, match="placeholder must be true or false"):
        _placed("solo_1", ("violin", "violin", None, None, {"placeholder": "yes"}))


# --- K: the left-hand seat ---------------------------------------------------------------------------------
#
# The seat and the accompaniment step are ear-tuned DATA (data/humanisation/balance.yaml), so these
# fixtures read them rather than pin the numbers -- a test that restates an ear-tuned dB value only
# breaks when the ear changes, which is not a defect. What stays falsifiable is the SHAPE: which voice
# takes the seat, that the others sit at unity, that the harp is not a keyboard, and that an authored
# level_db on a hand is refused. NOTE: while `keyboard_bass_seat_db` is 0.0 (its value since
# 2026-09-18) "the seat lands on the last of the body's order" is not falsifiable here -- every seat is
# unity. `check_the_seat_lands_on_the_last_of_the_bodys_order` pins it against an explicit non-zero value
# so the rule keeps a falsifier whatever the house data says.


def check_a_keyboard_duet_seats_its_left_hand_under() -> None:
    assert _balance(_keyboard(2)).levels == (0.0, _SEAT)


def check_a_keyboard_seats_only_its_lowest_voice() -> None:
    assert _balance(_keyboard(3)).levels == (0.0, 0.0, _SEAT)
    assert _balance(_keyboard(4, instrument="organ")).levels == (0.0, 0.0, 0.0, _SEAT)


def check_the_seat_lands_on_the_last_of_the_bodys_order(monkeypatch: pytest.MonkeyPatch) -> None:
    """The rule's shape, against an explicit non-zero seat so it stays falsifiable whatever the house data
    holds: only the LAST part of the body's order is seated -- read bottom to top, that is part 0 -- never a
    position in the file."""
    house = HouseBalance(duck_depth_db=3.0, keyboard_bass_seat_db=-4.5,
                         accompanying_keyboard_db=-6.0)
    monkeypatch.setattr(consort_keyboard_seat, "load_house_balance", lambda: house)
    assert _balance(_keyboard(4)).levels == (0.0, 0.0, 0.0, -4.5)
    consort, formation = _keyboard(2)
    assert derive_balance(consort, consort_bodies(consort, with_bodies_reversed(formation))).levels == (-4.5, 0.0)


def check_harpsichord4_seats_the_real_bass_and_keeps_its_spread() -> None:
    mix = load_consort("harpsichord", voice_count=4, layout="four_fixed")[1]
    assert mix.levels == (0.0, 0.0, 0.0, _SEAT)
    assert mix.pans[0] == 0.35 and mix.pans[3] == pytest.approx(-0.35)


def check_the_harp_is_no_keyboard_so_its_authored_seat_stands() -> None:
    assert load_consort("harp", voice_count=2)[1].levels == (0.0, -3.0)


def check_a_single_actuator_body_keeps_every_authored_seat() -> None:
    assert _balance(_placed("one_player_2", ("violin", "violin", None, None),
                            ("violin", "violin", None, -2.0))).levels == (0.0, -2.0)


def check_refuses_a_level_db_authored_on_a_keyboards_bass() -> None:
    placed: _Placed = _placed("keyboard_2", ("harpsichord", "harpsichord", None, None),
                              ("harpsichord", "harpsichord", None, -3.0))
    with pytest.raises(AssertionError, match="global left-hand rule"):
        _balance(placed)


def check_refuses_a_level_db_authored_on_a_keyboards_upper_hand_even_at_unity() -> None:
    placed: _Placed = _placed("keyboard_2", ("organ", "organ", None, 0.0), ("organ", "organ", None, None))
    with pytest.raises(AssertionError, match="global left-hand rule"):
        _balance(placed)


# --- balance: a keyboard accompanying solo instruments -------------------------------------------------


def _flute_and_hands(instrument: str = "harpsichord") -> _Placed:
    return _placed("obbligato_1", ("flute_concert", "flute_concert", None, None),
                   (instrument, instrument, "right_hand", None),
                   (instrument, instrument, "left_hand", None))


def check_an_accompanying_harpsichord_plays_its_lute_stop_six_under_and_the_solo_never_ducks() -> None:
    balance: DerivedBalance = _balance(_flute_and_hands())
    assert [m.name for m in balance.mixes] == ["flute_concert", "harpsichord_lute", "harpsichord_lute"]
    assert balance.levels == _ACCOMP_LEVELS
    assert balance.ducks == (False, True, True)


def check_a_keyboard_declaring_no_registration_keeps_its_mix_but_still_sits_under() -> None:
    balance: DerivedBalance = _balance(_flute_and_hands(instrument="organ"))
    assert [m.name for m in balance.mixes] == ["flute_concert", "organ", "organ"]
    assert balance.levels == _ACCOMP_LEVELS


def check_a_lone_keyboard_keeps_its_mix_seats_and_duck() -> None:
    balance: DerivedBalance = _balance(_placed("keyboard_2", ("harpsichord", "harpsichord", None, None),
                                               ("harpsichord", "harpsichord", None, None)))
    assert [m.name for m in balance.mixes] == ["harpsichord", "harpsichord"]
    assert balance.levels == (0.0, _SEAT) and balance.ducks == (True, True)


def check_solo_instruments_alone_keep_their_duck() -> None:
    balance: DerivedBalance = _balance(_placed("duo_2", ("flute_concert", "flute_concert", None, 0.0),
                                               ("cello", "cello", None, 0.0)))
    assert balance.ducks == (True, True) and balance.levels == (0.0, 0.0)


def check_refuses_two_keyboards_beside_a_solo_instrument() -> None:
    """Two keyboards' hands (a harpsichord's and an organ's) beside a flute: the rule names no accompanist."""
    placed: _Placed = _placed(_formation("s", "k1", "k1", "k2", "k2"),
                              ("flute_concert", "flute_concert", None, 0.0),
                              ("harpsichord", "harpsichord", "right_hand", None),
                              ("harpsichord", "harpsichord", "left_hand", None),
                              ("organ", "organ", "right_hand", None), ("organ", "organ", "left_hand", None))
    with pytest.raises(AssertionError, match="binds 2 keyboards"):
        _balance(placed)


def check_two_keyboards_alone_each_keep_their_mix_seats_and_duck() -> None:
    """Operator 2026-10-03 (two harpsichords): with no solo body nobody accompanies -- each keyboard keeps its
    mix, its hands' seats and its duck, as a lone keyboard does; the two bodies sit apart, hands together."""
    placed: _Placed = _placed(_formation("k1", "k1", "k2", "k2"),
                              ("harpsichord", "harpsichord", "right_hand", None),
                              ("harpsichord", "harpsichord", "left_hand", None),
                              ("harpsichord", "harpsichord", "right_hand", None),
                              ("harpsichord", "harpsichord", "left_hand", None))
    balance: DerivedBalance = _balance(placed)
    assert [m.name for m in balance.mixes] == ["harpsichord"] * 4
    assert balance.levels == (0.0, _SEAT, 0.0, _SEAT) and balance.ducks == (True,) * 4
    assert _pans(placed) == (-0.5, -0.5, 0.5, 0.5)


def check_one_part_on_a_keyboard_instrument_is_a_single_line_player() -> None:
    """S6.1: a keyboard is two or more actuators AND two or more parts. One hand alone on its own body is a
    single-line player: two such bodies beside each other are two players, never two keyboards."""
    balance: DerivedBalance = _balance(_placed("duo_2", ("harpsichord", "harpsichord", "right_hand", 0.0),
                                               ("organ", "organ", "left_hand", 0.0)))
    assert balance.ducks == (True, False) and balance.levels == (0.0, 0.0)


def check_the_organ_trio_is_three_players_on_one_organ() -> None:
    """Stage O: manual I, manual II and the pedal of one three-actuator organ are three bodies, none a keyboard --
    three pans (manual I left, manual II right, the pedal centre), every voice at its seat with fixed registration."""
    binding, mix = load_consort("organ", voice_count=3, layout="trio")
    assert binding.formation.name == "organ_trio" and mix.pans == (-0.5, 0.5, 0.0)
    assert mix.levels == (0.0, 0.0, 0.0) and mix.ducks == (False, False, False)


def check_refuses_a_seat_the_step_pushes_below_the_mix_floor(monkeypatch: pytest.MonkeyPatch) -> None:
    # An accompanying keyboard is a two-hand body (S6.1), whose seats are derived, never authored: house numbers
    # each inside their own bound, the bass seat and the accompaniment step together, land under the mix floor.
    house = HouseBalance(duck_depth_db=load_house_balance().duck_depth_db, keyboard_bass_seat_db=-20.0,
                         accompanying_keyboard_db=-20.0)
    monkeypatch.setattr(consort_keyboard_seat, "load_house_balance", lambda: house)
    monkeypatch.setattr(consort_accompaniment, "load_house_balance", lambda: house)
    accompanied: _Placed = _placed("obbligato_1", ("flute_concert", "flute_concert", None, None),
                                   ("harpsichord", "harpsichord", "right_hand", None),
                                   ("harpsichord", "harpsichord", "left_hand", None))
    with pytest.raises(AssertionError, match="below the mix floor"):
        _balance(accompanied)


def check_refuses_a_registration_chain(monkeypatch: pytest.MonkeyPatch) -> None:
    chained: dict[str, InstrumentMix] = {
        "harpsichord": InstrumentMix(name="harpsichord", target=load_target("vcsl"),
                                     accompanying_registration="harpsichord_lute"),
        "harpsichord_lute": InstrumentMix(name="harpsichord_lute", target=load_target("vcsl"),
                                          accompanying_registration="harpsichord"),
        "flute_concert": load_instrument_mix("flute_concert")}
    monkeypatch.setattr(consort_accompaniment, "load_instrument_mix", chained.__getitem__)
    with pytest.raises(AssertionError, match="never a chain"):
        _balance(_flute_and_hands())


def check_refuses_a_registration_naming_its_own_mix() -> None:
    with pytest.raises(AssertionError, match="must name ANOTHER mix stem"):
        InstrumentMix(name="harpsichord", target=load_target("vcsl"), accompanying_registration="harpsichord")


# --- the shipped consort the rules were ruled from ---------------------------------------------------------


def check_flute_harpsichord_derives_the_ears_ab_choice() -> None:
    mix = load_consort("flute_harpsichord", voice_count=3)[1]
    assert [m.name for m in mix.mixes] == ["flute_concert", "harpsichord_lute", "harpsichord_lute"]
    assert mix.levels == _ACCOMP_LEVELS
    assert mix.ducks == (False, True, True)
    assert mix.pans == (-0.5, 0.5, 0.5)
