"""The solo line's bass anchors (S3d, `docs/Tier3_Design/cello_prelude.md` S8.13).

After the walk and its applied dominants, one anchor is drawn per bar on the grid they build: a pedal run on
one pitch (an open-string block on its string), the FINAL BAR on the tonic's lowest seat, a root chain on its
roots, every other bar on a member of its own chord -- all inside the family's band, never the same pitch
across a segment boundary, each line weighed by the member it reaches. Every draw keeps every rule (Bach's
own anchors keep them too: tests/analysis/cello_prelude_bass_rules_test.py). THE GATE compares like with
like at Bach's own bars (`census.yaml` `bass_anchors`): over 200 draws per model, the members of the free
anchors, the classes of the lines into them and the classes of the lines entering the fixed anchors sit
inside Bach's per-model shares widened to two standard errors at his counts -- his sevenths, which the triad
grid cannot carry, and the lines reaching them left out of both sides. Every refusal ships the input it must
reject (E007).
"""
from __future__ import annotations

import functools
import random
from collections import Counter
from dataclasses import replace
from pathlib import Path

import pytest
import yaml

from common.domain import BassAnchor, ModelPlan, PlanBass, PlanDevice
from composition_model.solo_line_bass import bar_chord, draw_bass, draw_pitches
from composition_model.solo_line_bass_grammar import BassGrammar, load_bass_grammar, model_bass, parse_bass_grammar
from composition_model.solo_line_bass_rules import Segment, segments
from composition_model.solo_line_plan import walk_grid
from composition_model.solo_line_quality import applied_dominants, load_applied
from composition_model.solo_line_slice import read_grammar
from composition_model.solo_line_walk import draw_walk
from composition_model.solo_line_walk_grammar import load_walk_grammar
from tests.solo_line_fixtures import CASES, DRAWS, MODELS, drawn_grid, plan_of, wilson
from theory.harmony_scale import parse_key
from theory.metre import bar_length

_CENSUS = Path(__file__).resolve().parents[1] / "data" / "mined" / "cello_preludes" / "census.yaml"
_PITCH_CLASSES = 12
_TRIAD = ("root", "third", "fifth")
_MOVES = ("step_down", "step_up", "leap_down", "leap_up")


@functools.lru_cache(maxsize=None)
def _draws(bwv: str, home_key: str) -> tuple[ModelPlan, BassGrammar, tuple]:
    plan = plan_of(bwv, home_key)
    grammar = load_bass_grammar(slice_name=MODELS)
    out = []
    for seed in range(DRAWS):
        grid, rng = drawn_grid(plan, seed)
        out.append((grid, draw_bass(plan=plan, grid=grid, bar_length=bar_length(plan.metre), grammar=grammar,
                                    compass=grammar.band, rng=rng)))
    return plan, grammar, tuple(out)


@functools.lru_cache(maxsize=None)
def _bach(bwv: str) -> dict:
    """Bach's bass for one model: per bar his member and context, and his counts at those bars."""
    block = yaml.safe_load(_CENSUS.read_text(encoding="utf-8"))["preludes"][f"BWV {bwv}"]["bass_anchors"]
    bars = {int(token.split(":")[0]): tuple(token.split(":")[1].split("/")[1:]) for token in block["bars"].split()}
    return {"bars": bars, "into_free": block["into_free"], "into_fixed": block["into_fixed"]}


def _close(plan: ModelPlan) -> int:
    """The arch's close PHASE's first bar. It is not the close SEGMENT: only the piece's final bar takes
    the fixed final bass (S17.5), and the phase's other bars are owned like any others."""
    return next(a.first_bar for a in plan.arch if a.name == "close")


def _run(plan: ModelPlan, bar: int) -> int | None:
    return next((i for i, p in enumerate(plan.pedals) if p.first_bar <= bar <= p.last_bar), None)


def _free(bwv: str) -> list[int]:
    """Bach's free bars whose anchor is no seventh: the bars both sides of the gate are counted at."""
    return sorted(b for b, (member, context) in _bach(bwv)["bars"].items() if context == "free" and member != "seventh")


def _entries(plan: ModelPlan) -> list[int]:
    """The bars a line ENTERS a fixed anchor at: a pedal run's first bar, the close's, a root chain's bars."""
    rooted = {b for d in plan.devices if d.bass == "root" for b in range(d.first_bar, d.last_bar + 1)}
    starts = {p.first_bar for p in plan.pedals if 1 < p.first_bar < _close(plan)}   # no line enters bar 1
    return sorted(starts | {_close(plan)} | {b for b in rooted if _run(plan, b) is None and b < _close(plan)})


def _move(grammar: BassGrammar, leap: int) -> str:
    return ("step" if abs(leap) <= max(grammar.steps) else "leap") + ("_up" if leap > 0 else "_down")


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_every_draw_keeps_every_rule(bwv: str, home_key: str) -> None:
    plan, grammar, draws = _draws(bwv, home_key)
    close = _close(plan)
    tonic = parse_key(plan.home_key)[0]
    seat = next(m for m in range(grammar.band[0], grammar.band[1] + 1) if m % _PITCH_CLASSES == tonic)
    for _grid, anchors in draws:
        assert [a.bar for a in anchors] == list(range(1, plan.bars + 1))
        assert all(grammar.band[0] <= a.midi <= grammar.band[1] for a in anchors), "an anchor left the band"
        assert anchors[-1].midi == seat and anchors[-1].kind == "close", (
            "the piece's FINAL BAR is the final bass, the tonic on its lowest seat (3 of 3)")
        assert all(a.kind != "close" for a in anchors[:-1]), (
            "only the final bar is the close's: pinning the whole close PHASE to the final bass is what "
            "left a close with no dominant under any of its bars (S17.5)")
        for i, pedal in enumerate(plan.pedals):
            if pedal.first_bar >= plan.bars:
                continue
            run = anchors[pedal.first_bar - 1:pedal.last_bar]
            assert {a.midi for a in run} == {run[0].midi} and run[0].midi % _PITCH_CLASSES == pedal.pitch_class, (
                f"pedal {i} is not one anchor on its own pitch class")
            opens = [o for o in grammar.open_strings if o % _PITCH_CLASSES == pedal.pitch_class]
            assert not (pedal.block and opens) or run[0].midi in opens, f"block pedal {i} is off its open string"
        for here, there in zip(anchors, anchors[1:]):
            held = (here.kind == there.kind == "close") or (
                _run(plan, here.bar) is not None and _run(plan, here.bar) == _run(plan, there.bar))
            assert held or here.midi != there.midi, f"bars {here.bar}-{there.bar} repeat an anchor outside a pedal"
        for anchor in anchors:
            assert anchor.kind != "free" or plan.bass.member(anchor.member) > 0, (
                f"bar {anchor.bar}: a free anchor on a member the model's free bass never takes")
            assert anchor.kind != "root" or anchor.member == "root", f"bar {anchor.bar}: a root chain off its root"


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_the_free_members_sit_inside_bachs_bands(bwv: str, home_key: str) -> None:
    """THE S3d GATE, members, at Bach's free bars that are no seventh of his."""
    plan, _grammar, draws = _draws(bwv, home_key)
    free = _free(bwv)
    made = Counter(anchors[bar - 1].member for _g, anchors in draws for bar in free)
    bach = Counter(_bach(bwv)["bars"][bar][0] for bar in free)
    assert sum(made.values()) == len(free) * DRAWS and sum(bach.values()) == len(free)
    for member in _TRIAD:
        low, high = wilson(bach[member], len(free))
        share = made[member] / (len(free) * DRAWS)
        assert low <= share <= high, f"{bwv} {member}: {share:.3f} outside Bach's [{low:.3f}, {high:.3f}]"


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_the_lines_into_free_anchors_sit_inside_bachs_bands(bwv: str, home_key: str) -> None:
    """THE S3d GATE, the classes of the lines reaching Bach's free bars that are no seventh of his."""
    plan, grammar, draws = _draws(bwv, home_key)
    lines = [bar for bar in _free(bwv) if bar > 1]
    made = Counter(_move(grammar, anchors[bar - 1].midi - anchors[bar - 2].midi) for _g, anchors in draws for bar in lines)
    bach = {c: sum(_bach(bwv)["into_free"][m][c] for m in _TRIAD) for c in _MOVES}
    assert sum(bach.values()) == len(lines), "the gate's bars are not the ones Bach's counts were taken at"
    for kind in _MOVES:
        low, high = wilson(bach[kind], len(lines))
        share = made[kind] / (len(lines) * DRAWS)
        assert low <= share <= high, f"{bwv} into free {kind}: {share:.3f} outside Bach's [{low:.3f}, {high:.3f}]"


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_the_lines_into_fixed_anchors_sit_inside_bachs_bands(bwv: str, home_key: str) -> None:
    """THE S3d GATE, the classes of the lines entering a pedal, the close or a root chain's bar."""
    plan, grammar, draws = _draws(bwv, home_key)
    entries = _entries(plan)
    made = Counter(_move(grammar, anchors[bar - 1].midi - anchors[bar - 2].midi) for _g, anchors in draws
                   for bar in entries)
    bach = _bach(bwv)["into_fixed"]
    assert sum(bach.values()) == len(entries), "the gate's entries are not the ones Bach's counts were taken at"
    for kind in _MOVES:
        low, high = wilson(bach[kind], len(entries))
        share = made[kind] / (len(entries) * DRAWS)
        assert low <= share <= high, f"{bwv} into fixed {kind}: {share:.3f} outside Bach's [{low:.3f}, {high:.3f}]"


def check_the_segments_follow_the_architecture() -> None:
    """1009: the rooted chains at 9-13 and 71-76 stand on their roots where no pedal holds them, the
    dominant block is one segment from 45 to 61 on its open string, and the CLOSE is the final bar ALONE
    (S17.5) -- its phase runs 81-88, but the model's own tonic pedal holds 81-85 and bars 86-87 are free,
    which is what lets the harmony cadence instead of sitting on the tonic for eight bars."""
    plan, grammar, draws = _draws(*CASES[1])
    found = {(s.first_bar, s.last_bar): s for s in segments(plan=plan, chords=_chords(plan, draws[0][0]),
                                                            grammar=grammar)}
    assert [b for (b, _l), s in found.items() if s.kind == "root"] == [13, 71, 72, 73, 74, 75, 76]
    assert found[(88, 88)].kind == "close" and found[(45, 61)].kind == "pedal"
    assert found[(81, 85)].kind == "pedal", "the model's closing tonic pedal is 81-85, not the whole close"
    assert found[(86, 86)].kind == "free" and found[(87, 87)].kind == "free", (
        "a close-phase bar outside a pedal is a FREE bar, drawn on its own chord")
    dominant = plan.pedals[plan.block].pitch_class
    assert [m for m, _w, _member in found[(45, 61)].options] == [
        m for m in grammar.open_strings if m % _PITCH_CLASSES == dominant]


def _chords(plan: ModelPlan, grid) -> tuple:
    return tuple(bar_chord(grid=grid, onset=(bar - 1) * bar_length(plan.metre)) for bar in range(1, plan.bars + 1))


def check_the_draw_is_a_function_of_its_stream() -> None:
    plan = plan_of(*CASES[0])
    grammar = load_bass_grammar(slice_name=MODELS)
    runs = [draw_bass(plan=plan, grid=grid, bar_length=bar_length(plan.metre), grammar=grammar,
                      compass=grammar.band, rng=rng) for grid, rng in (drawn_grid(plan, 7), drawn_grid(plan, 7))]
    assert runs[0] == runs[1]


# --- refusals: each ships the input it must reject ---------------------------------------------


def _set(path: tuple, value: object):
    def mutate(bass: dict, style: dict) -> None:
        doc = style if path[0] == "parameters" else bass
        for key in path[:-1]:
            doc = doc[key]
        doc[path[-1]] = value
    return mutate


@pytest.mark.parametrize("mutate, message", [
    (_set(("register", "band", "value"), ["A3", "C2"]), "is empty"),
    (_set(("register", "band", "value"), ["C2"]), "lowest, highest"),
    (_set(("bar_lines", "steps", "value"), {1: 0, 2: 15}), "positive sizes"),
    (_set(("bar_lines", "steps", "value"), {1: 20, 3: 15}), "smaller than every leap"),
    (_set(("bar_lines", "into_free", "value"), {"root": {"step_down": 1, "step_up": 3, "leap_down": 14,
                                                         "leap_up": 19}}), "reaching each of"),
    (_set(("bar_lines", "into_fixed", "value"), {"step_down": 12, "step_up": 11, "leap_down": 10}), "must count each of"),
    (_set(("parameters", "open_strings", "value"), []), "no open string"),
    (_set(("register",), None), "must be dict"),
])
def check_a_malformed_bass_grammar_refuses(mutate, message: str) -> None:
    bass = read_grammar(slice_name=MODELS, name="walk_bass.yaml")
    style = read_grammar(slice_name=MODELS, name="style.yaml")
    mutate(bass, style)
    with pytest.raises(AssertionError, match=message):
        parse_bass_grammar(bass=bass, style=style, where="fixture")


@pytest.mark.parametrize("block, message", [
    ({"members": {"root": 5, "third": 8, "fifth": 4}}, "must count each of"),
    ({"members": {"root": -1, "third": 8, "fifth": 4, "seventh": 0}}, "in order, some of them"),
    ({"counts": {}}, "no `members`"),
])
def check_a_malformed_model_bass_refuses(block: dict, message: str) -> None:
    with pytest.raises(AssertionError, match=message):
        model_bass(model={"bass": block}, where="fixture")


@pytest.mark.parametrize("build, message", [
    (lambda: BassAnchor(bar=3, midi=43, member="non_chord", kind="free"), "must be a member of its chord"),
    (lambda: BassAnchor(bar=3, midi=43, member="third", kind="root"), "its chord's root"),
    (lambda: BassAnchor(bar=3, midi=43, member="root", kind="drawn"), "is not one of"),
    (lambda: PlanBass(members=(("third", 1), ("root", 1), ("fifth", 1), ("seventh", 0))), "in order"),
    (lambda: PlanDevice(kind="sequence", classes=("falling_fifth", "rising_step"), first_bar=1, last_bar=4,
                        positions=(1, 2, 3, 4), bass="root"), "only a chain names one"),
    (lambda: PlanDevice(kind="chain", classes=("falling_fifth",), first_bar=1, last_bar=4, positions=(1, 2, 3, 4),
                        bass="walking"), "only a chain names one"),
])
def check_the_plan_types_refuse_what_they_cannot_hold(build, message: str) -> None:
    with pytest.raises(AssertionError, match=message):
        build()


def check_a_band_outside_the_instrument_refuses() -> None:
    plan, grammar, draws = _draws(*CASES[0])
    with pytest.raises(AssertionError, match="leaves the instrument's compass"):
        draw_bass(plan=plan, grid=draws[0][0], bar_length=bar_length(plan.metre), grammar=grammar,
                  compass=(grammar.band[0] + 1, grammar.band[1]), rng=random.Random(0))


def check_a_pedal_covering_the_final_bar_refuses() -> None:
    """REJECT: 1007's static pedal at 32-34 stretched over the final bar 42. Which holds it -- the pedal's
    own pitch or the final tonic -- is undecided, so the plan is refused rather than silently resolved."""
    plan, grammar, draws = _draws(*CASES[0])
    stretched = replace(plan, pedals=plan.pedals[:6] + (replace(plan.pedals[6], last_bar=42),) + plan.pedals[7:])
    with pytest.raises(AssertionError, match="covers the final bar"):
        segments(plan=stretched, chords=_chords(plan, draws[0][0]), grammar=grammar)


def check_an_unrealisable_bass_refuses() -> None:
    """A pedal on G2 whose next segment offers only G2: no bass can move on without repeating it."""
    found = (Segment(first_bar=1, last_bar=1, kind="pedal", options=((43, 1.0, "root"),)),
             Segment(first_bar=2, last_bar=2, kind="close", options=((43, 1.0, "root"),)))
    with pytest.raises(AssertionError, match="no bass honours every fixed anchor"):
        draw_pitches(found=found, grammar=load_bass_grammar(slice_name=MODELS), rng=random.Random(0))
