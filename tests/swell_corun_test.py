"""planner.swell_corun: the swell's placement, the comma's precedence, the direction and the trace clause (stage A3b,
design S2.1, S2.3, S2.4).

MUST REJECT (design S5): a pedal or solo block as carrier; the probe gate on the co-run path (C_17's 3/16 head); a
one-bar panel realised; a realised swell under a preset with no cause; a non-co-run member realised; an unrealised
swell's legacy placement moved (D_7); a 2-bar panel ending on an authentic phrase close realised (F_2, Eb_5); a 5-bar
one refused on its close (C_9). And the direction rule (S2.3, n4): the runner holds strictly under 2 semitones.
"""
from composition_model.device_schedule_geometry import recipes
from common.domain_break_plan import (SWELL_WHY_BREATH, SWELL_WHY_CARRIER, SWELL_WHY_MEMBER, SWELL_WHY_PRESET,
                                      SWELL_WHY_REALISED, SWELL_WHY_SHORT, SwellOutcome)
from common.domain_corun import CoRunMaterial
from planner.break_plan import PlannedEvent, swell_block
from planner.phrase_plan import Phrase
from planner.swell_corun import (corun_carriers, corun_direction, panel_outcome, place_swell, realise_swell,
                                 swell_clause)
from planner.swell_corun_grammar import SwellMember

_CO_RUN = SwellMember(work="BWV 863", mechanism="co_run", bar_classes=tuple("FBBF"), relation=-1, sign=1,
                      shape="line")
_ORNAMENT = SwellMember(work="BWV 899", mechanism="ornament", bar_classes=(), relation=0, sign=0, shape="")
_CAUSES = frozenset({"swell"})
# A body whose block nearest the crest (b20) is a pedal, then a solo; the trade further off carries a second voice.
_BLOCKS = [(1, 8, "D.sequence.down"), (9, 6, "D.trade"), (15, 3, "D.modulate"), (18, 2, "D.trade"),
           (20, 3, "D.pedal"), (23, 3, "D.solo"), (26, 6, "D.sequence.up")]
_SWELL = PlannedEvent(kind="swell", bar=20, run=4)


def _place(**over):
    fields = dict(blocks=_BLOCKS, swell=_SWELL, total_bars=40, member=_CO_RUN, causes=_CAUSES,
                  carriers=corun_carriers(recipes()), probe_diminishes=True)
    fields.update(over)
    return place_swell(**fields)


def check_the_carriers_sound_a_second_voice() -> None:
    carriers = corun_carriers(recipes())
    assert "D.pedal" not in carriers and "D.solo" not in carriers
    assert {"D.trade", "D.modulate", "D.sequence.down", "D.imitate"} <= carriers


def check_a_pedal_or_solo_block_never_carries_the_co_run() -> None:
    assert swell_block(blocks=_BLOCKS, crest_bar=20, total_bars=40) == 4, "the fixture's nearest block is the pedal"
    block, why = _place()
    assert why == SWELL_WHY_REALISED and _BLOCKS[block][2] not in ("D.pedal", "D.solo")
    assert _place(blocks=[(14, 6, "D.sequence.down"), (20, 3, "D.pedal"), (23, 3, "D.solo")],
                  total_bars=40) == (0, SWELL_WHY_REALISED)


def check_no_carrier_is_traced() -> None:
    assert _place(blocks=[(1, 24, "D.sequence.down"), (25, 3, "D.pedal"), (28, 3, "D.solo")],
                  swell=PlannedEvent(kind="swell", bar=26, run=4)) == (None, SWELL_WHY_CARRIER)


def check_the_probe_gate_never_binds_the_co_run_path() -> None:
    assert _place(probe_diminishes=False) == _place(probe_diminishes=True)
    assert _place(probe_diminishes=False)[0] is not None


def check_the_legacy_placement_is_unchanged_and_unrealised() -> None:
    legacy = swell_block(blocks=_BLOCKS, crest_bar=20, total_bars=40)
    assert _place(causes=frozenset()) == (legacy, SWELL_WHY_PRESET), "a preset with no cause (D_7) keeps its block"
    assert _place(member=_ORNAMENT) == (legacy, SWELL_WHY_MEMBER)
    assert _place(causes=frozenset(), probe_diminishes=False) == (None, SWELL_WHY_PRESET)
    for why in (SWELL_WHY_PRESET, SWELL_WHY_MEMBER):
        assert not panel_outcome(why=why, member="BWV 863", blocks=_BLOCKS, climax=legacy).realised


def check_a_one_bar_panel_is_never_realised() -> None:
    out = panel_outcome(why=SWELL_WHY_REALISED, member="BWV 860", blocks=[(1, 9, "D.trade"), (10, 1, "D.modulate")],
                        climax=1)
    assert out == SwellOutcome(realised=False, panel=(10, 1), member="BWV 860", why=SWELL_WHY_SHORT)
    assert panel_outcome(why=SWELL_WHY_REALISED, member="BWV 860", blocks=_BLOCKS, climax=1,
                         classes=tuple("CCCF")).panel == (9, 6)


def check_a_panel_too_short_for_the_members_classes_realises_nothing() -> None:
    """Cure 2 (the compression rule, `swell_corun_pace`): BWV 821's B B F C over a two-bar panel would sample B C and
    lose its only F -- MUST REJECT a silent stretch: the swell is placed and inert, traced `pace_unfit`; over three
    bars (006) it fits, B F C."""
    two = [(1, 9, "D.trade"), (10, 2, "D.modulate")]
    out = panel_outcome(why=SWELL_WHY_REALISED, member="BWV 821", blocks=two, climax=1, classes=tuple("BBFC"))
    assert out == SwellOutcome(realised=False, panel=(10, 2), member="BWV 821", why="pace_unfit")
    three = [(1, 9, "D.trade"), (10, 3, "D.modulate")]
    assert panel_outcome(why=SWELL_WHY_REALISED, member="BWV 821", blocks=three, climax=1,
                         classes=tuple("BBFC")).realised
    with_ = SwellMember(work="BWV 821", mechanism="co_run", bar_classes=tuple("BBFC"), relation=1, sign=1,
                        shape="line")
    assert "cannot hold the member's classes in order" in swell_clause(
        swell=_SWELL, outcome=out, member=with_, voice=None, material=None)


def _realised(first: int, bars: int) -> SwellOutcome:
    return SwellOutcome(realised=True, panel=(first, bars), member="BWV 860", why=SWELL_WHY_REALISED)


def check_a_two_bar_panel_on_an_authentic_close_yields_to_the_comma() -> None:
    f_2 = [Phrase(start_bar=8, bars=8, key="F", close_name="authentic", close=(5, 1))]
    out = realise_swell(outcome=_realised(14, 2), phrases=f_2)
    assert out == SwellOutcome(realised=False, panel=(14, 2), member="BWV 860", why=SWELL_WHY_BREATH)
    half = [Phrase(start_bar=8, bars=8, key="F", close_name="half_applied", close=(2, 5))]
    assert realise_swell(outcome=_realised(14, 2), phrases=half).realised, "a half close keeps no comma"
    off = [Phrase(start_bar=8, bars=7, key="F", close_name="authentic", close=(5, 1))]
    assert realise_swell(outcome=_realised(14, 2), phrases=off).realised, "a close off the panel's last bar"


def check_a_five_bar_panel_is_not_refused_on_its_close() -> None:
    c_9 = [Phrase(start_bar=6, bars=10, key="C", close_name="authentic_leading", close=(7, 1))]
    assert realise_swell(outcome=_realised(11, 5), phrases=c_9).realised


def check_the_direction_rule() -> None:
    assert corun_direction(member=_CO_RUN, seat_first=50, seat_last=57) == -1, "Eb_7: against a +7 runner"
    assert corun_direction(member=_CO_RUN, seat_first=50, seat_last=51) == 1, "C_24: the runner holds, 863's sign"
    with_ = SwellMember(work="BWV 821", mechanism="co_run", bar_classes=tuple("BBFC"), relation=1, sign=1,
                        shape="line")
    assert corun_direction(member=with_, seat_first=50, seat_last=52) == 1, "006: +2 is travel, not a hold"
    assert corun_direction(member=with_, seat_first=58, seat_last=50) == -1, "C_9: with a falling runner"


def check_the_clause_names_every_outcome() -> None:
    material = CoRunMaterial(member="BWV 821", pace=tuple("BFC"), direction=1, shape="line")
    with_ = SwellMember(work="BWV 821", mechanism="co_run", bar_classes=tuple("BBFC"), relation=1, sign=1,
                        shape="line")
    real = SwellOutcome(realised=True, panel=(20, 3), member="BWV 821", why=SWELL_WHY_REALISED)
    assert swell_clause(swell=_SWELL, outcome=real, member=with_, voice=1, material=material) == (
        "swell@b20 x4 (co-run b20-22: v1, BWV 821's B F C, rising)")
    comma = SwellOutcome(realised=False, panel=(14, 2), member="BWV 860", why=SWELL_WHY_BREATH)
    assert swell_clause(swell=_SWELL, outcome=comma, member=with_, voice=None, material=None).endswith(
        "(unrealised: the comma at b15 keeps its breath)")
    trills = SwellOutcome(realised=False, panel=None, member="BWV 899", why=SWELL_WHY_MEMBER)
    assert "the member's swell is an ornament" in swell_clause(
        swell=_SWELL, outcome=trills, member=_ORNAMENT, voice=None, material=None)
