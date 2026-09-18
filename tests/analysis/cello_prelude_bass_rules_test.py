"""The bass anchors' rules are Bach's: his own anchors keep every one, and his free bar lines all carry weight.

`docs/Tier3_Design/cello_prelude.md` S8.13 draws one bass anchor per bar under rules read off both major
models: every anchor inside the family's band; a pedal block of an open-string class on that string; the
close on the tonic's lowest seat; a free anchor on a member of its chord, never repeating its neighbour;
every line weighed by the member it reaches, or as an entry into a fixed anchor, at a size the family
moved. This test re-reads Bach's own anchors (`census.yaml`
`bass_anchors.bars`, [MEAS] on the notes, [HAND] on the roots) and holds them to those rules. The seventh
is the one member the chain cannot yet take (the grid carries triads, S8.12): Bach's free sevenths are
counted apart, and must be exactly the model file's. If a rule were invented rather than read, Bach's own
bass would fail it.
"""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from composition_model.solo_line_bass import line_weight
from composition_model.solo_line_bass_grammar import load_bass_grammar
from composition_model.solo_line_plan import model_files, model_labels, model_metre, model_plan
from composition_model.solo_line_plan_parts import midi
from planner.key_journey_resolver import resolve_journey
from theory.harmony_scale import parse_key
from tests.solo_line_fixtures import MODELS

_CENSUS = Path(__file__).resolve().parents[2] / "data" / "mined" / "cello_preludes" / "census.yaml"
_TRIAD = ("root", "third", "fifth")
_PITCH_CLASSES = 12


def _bach(bwv: str) -> tuple[object, list[tuple[int, int, str, str]]]:
    """The model in its OWN key and Bach's anchor of every bar: (bar, MIDI, member, context)."""
    model = next(m for m in model_files(slice_name=MODELS) if m["identity"]["bwv"] == bwv)
    home = model["identity"]["home_key"].split()[0]
    plan = model_plan(model=model, home_key=home, key_path=resolve_journey(home, model_labels(model=model)),
                      metre=model_metre(model=model))
    census = yaml.safe_load(_CENSUS.read_text(encoding="utf-8"))
    anchors = []
    for token in census["preludes"][f"BWV {bwv}"]["bass_anchors"]["bars"].split():
        bar, rest = token.split(":")
        pitch, member, context = rest.split("/")
        anchors.append((int(bar), midi(pitch, token), member, context))
    assert [a[0] for a in anchors] == list(range(1, plan.bars + 1)), "one anchor per bar"
    return plan, anchors


@pytest.mark.parametrize("bwv", ["1007", "1009"])
def check_bachs_free_anchors_are_chord_members(bwv: str) -> None:
    """Every free anchor is a triad member of its chord, or one of the sevenths the model file counts."""
    plan, anchors = _bach(bwv)
    free = [member for _bar, _m, member, context in anchors if context == "free"]
    assert all(member in _TRIAD + ("seventh",) for member in free), f"BWV {bwv}: a free anchor off its chord"
    assert free.count("seventh") == plan.bass.member("seventh"), f"BWV {bwv}: the sevenths are not the model's"


@pytest.mark.parametrize("bwv", ["1007", "1009"])
def check_bachs_lines_all_carry_weight(bwv: str) -> None:
    """Every line into a free anchor weighs something for the member it reaches, and every line entering a
    fixed anchor (a pedal's first bar, the close's, a root chain's bar) weighs something as an entry."""
    plan, anchors = _bach(bwv)
    grammar = load_bass_grammar(slice_name=MODELS)
    close = next(a.first_bar for a in plan.arch if a.name == "close")
    rooted = {b for d in plan.devices if d.bass == "root" for b in range(d.first_bar, d.last_bar + 1)}
    starts = {p.first_bar for p in plan.pedals}
    for (bar, here, _m, _ctx), (_b, there, member, context) in zip(anchors, anchors[1:]):
        entering = (context == "pedal" and bar + 1 in starts) or (context == "close" and bar + 1 == close) or (
            context == "device" and bar + 1 in rooted)
        if context == "free" and member != "seventh":
            reaching: str | None = member
        elif entering:
            reaching = None
        else:
            continue
        assert line_weight(grammar=grammar, leap=there - here, reaching=reaching) > 0, (
            f"BWV {bwv} bars {bar}-{bar + 1}: Bach moves {there - here:+d} into a {reaching or 'fixed'} anchor, "
            f"which the chain gives no weight")


@pytest.mark.parametrize("bwv", ["1007", "1009"])
def check_bachs_anchors_sit_in_the_band_and_his_blocks_on_their_strings(bwv: str) -> None:
    plan, anchors = _bach(bwv)
    grammar = load_bass_grammar(slice_name=MODELS)
    close = next(a.first_bar for a in plan.arch if a.name == "close")
    low, high = grammar.band
    assert all(low <= m <= high for bar, m, _member, _ctx in anchors if bar < close), f"BWV {bwv}: an anchor off the band"
    opens = {o % _PITCH_CLASSES: o for o in grammar.open_strings}
    for pedal in plan.pedals:
        if pedal.block and pedal.model_midi % _PITCH_CLASSES in opens:
            assert pedal.model_midi == opens[pedal.model_midi % _PITCH_CLASSES], (
                f"BWV {bwv}: the block at bars {pedal.first_bar}-{pedal.last_bar} is off its open string")


@pytest.mark.parametrize("bwv", ["1007", "1009"])
def check_bachs_close_stands_on_the_tonics_lowest_seat(bwv: str) -> None:
    plan, anchors = _bach(bwv)
    grammar = load_bass_grammar(slice_name=MODELS)
    tonic = parse_key(plan.home_key)[0]
    seat = next(m for m in range(grammar.band[0], grammar.band[1] + 1) if m % _PITCH_CLASSES == tonic)
    assert anchors[-1][1] == seat, f"BWV {bwv}: the final bass {anchors[-1][1]} is not the tonic's lowest seat {seat}"
