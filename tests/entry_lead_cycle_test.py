"""`plan_entries` over the formation's LEAD CYCLE (docs/Tier3_Design/nvoice_parts.md S10.6 item 124; the parts
core's K10): the exposition states the formation's `eligible` parts once, in part order
(`common.imitative_parts.lead_cycle`), and the rotating entries cycle them.

Must-reject (E007): a scoring that carries no formation (the cycle has nowhere to come from), and a complex short
a line for the cycle -- a two-line pair (subject and CS1) on a three-part formation, where the exposition's third
entry would have no line to seat (an N=4 imitative waits for a 4-line library). Both refusals fire before the
development plan or the ledger is read, so the fixture's two-voice development stands in for them. The imitative
model refuses a lead cycle whose first pass disagrees with the brief's voice count (the exposition-length readers
stay on `brief.voice_count`), the entry fit refuses a formation-less scoring (the countersubject's side is
the formation's), and so do an entry's build and its registers, by the part rules' own message
(`common.imitative_parts`: the companion and the vertical order are the formation's).

The accept half: the fixture's keyboard_2 plan opens its exposition in part order, lead 0 then lead 1.
"""
from __future__ import annotations

import random
import re
from dataclasses import replace

import pytest

from composition_model.imitative import ImitativeModel
from planner import arc_planner, entry_planner
from planner.entry_planner_build import _build_entry
from planner.entry_planner_lines import _fit_and_assign
from planner.entry_planner_registers import _registers_for_entry
from planner.development_placer import plan_development
from planner.entry_planner_spans import _entry_bars, _recap_bar
from planner.exhibition_ledger import build_ledger
from planner.pile_waves import pile_waves
from tests.entry_plan_fixture import entry_args, planned
from tests.formal_planner_fixtures import make_brief, make_pair, make_scoring
from tests.formed_scoring import formed
from tests.genre_fixture import pile_entries_max


def _plan_entries(args: dict, **over) -> list:
    """`plan_entries` over the fixture's two-voice development and ledger (built as `imitative.build_spans` builds
    them), with *over* replacing arguments of the call itself."""
    pair = args["pair"]
    brief = make_brief(seed=42, voice_count=args["voice_count"], subject_length_bars=_entry_bars(pair))
    ledger = build_ledger(pair=pair, schedule=None, stretto=brief.stretto, pile_entries_max=pile_entries_max())
    development = plan_development(
        brief=brief, entry_bars=_entry_bars(pair), key_journey=args["key_journey"],
        dev_start=1 + args["voice_count"] * _entry_bars(pair),
        recap_bar=_recap_bar(cadences=args["cadences"], key_journey=args["key_journey"],
                             entry_bars=_entry_bars(pair)),
        ledger=ledger, waves=pile_waves(ledger=ledger, pair=pair, entry_bars=_entry_bars(pair)))
    entries, _ledger = entry_planner.plan_entries(development=development, ledger=ledger, **{**args, **over})
    return entries


def check_the_exposition_states_the_lead_cycle_in_part_order() -> None:
    exposition = [e for e in planned(entry_args()) if e.cause == "exposition"]
    assert [e.lead_voice for e in exposition] == [0, 1]
    assert [list(e.octaves) for e in exposition] == [[0], [1, 0]], (
        "the first entry sounds alone; the second seats its lead, then the lead's companion")


def check_a_scoring_without_a_formation_is_refused() -> None:
    args = entry_args()
    with pytest.raises(AssertionError, match="this scoring carries no formation"):
        _plan_entries(args, scoring=replace(args["scoring"], formation=None))


def check_a_complex_short_a_line_for_the_cycle_is_refused() -> None:
    """A two-line pair on a three-part formation: the lead cycles through three parts, the complex has two lines."""
    args = entry_args()
    three_parts = formed(args["scoring"], formation="keyboard_3_rh")
    with pytest.raises(AssertionError, match=r"cycles through 3 part\(s\) and the pair carries 2 line\(s\).*"
                                             r"or one free part beside a woven three-line complex"):
        _plan_entries(args, scoring=three_parts, voice_count=3)


@pytest.mark.parametrize("voice_count, formation", [(3, "keyboard_2"), (2, None)], ids=["short_cycle", "no_formation"])
def check_the_imitative_model_refuses_a_cycle_the_brief_does_not_count(voice_count: int, formation: str | None) -> None:
    """The exposition states the lead cycle once while its length readers read the brief's voice count: a
    two-part formation under a three-voice brief, and a scoring with no formation, are refused before the
    development is planned."""
    scoring = make_scoring() if formation is not None else replace(make_scoring(), formation=None)
    with pytest.raises(AssertionError, match="states the formation's lead cycle once"):
        ImitativeModel().build_spans(
            brief=make_brief(voice_count=voice_count), pair=make_pair(), scoring=scoring,
            arc=arc_planner.plan_arc(total_bars=20, curve_name="arch", scoring=make_scoring()),
            cadences=[], key_journey=[(1, "C")], total_bars=20, content_rng=random.Random(0), register_frame=None)


_NO_FORMATION: str = "this scoring carries no formation; score the piece from its formation binding"


def check_an_entry_build_on_a_scoring_without_a_formation_is_refused_by_name() -> None:
    """The entry's companion and its registers' vertical order are the formation's part rules
    (`common.imitative_parts`): a formation-less scoring is refused there by name, never by an AttributeError in the
    registers or the crossing counts downstream."""
    no_formation = replace(make_scoring(), formation=None)
    arc = arc_planner.plan_arc(total_bars=20, curve_name="arch", scoring=make_scoring())
    with pytest.raises(AssertionError, match=re.escape(_NO_FORMATION)):
        _build_entry(bar=9, local_key="C", lead_voice=0, treatment="statement", entry_bars=2, pair=make_pair(),
                     arc=arc, scoring=no_formation, total_bars=20)
    with pytest.raises(AssertionError, match=re.escape(_NO_FORMATION)):
        _registers_for_entry(voices=[0, 1], bar=9, arc=arc, scoring=no_formation, total_bars=20)


def check_an_entry_fit_on_a_scoring_without_a_formation_is_refused() -> None:
    with pytest.raises(AssertionError, match="anchors on the side the formation seats it"):
        _fit_and_assign(
            treatment="statement", pair=make_pair(), key="C", register={0: (60, 76), 1: (40, 55)},
            lead_voice=0, cs_voice=1, scoring=replace(make_scoring(), formation=None), bar=1)
