"""The frame's LENGTHS pool and its FIGURES OF OUR OWN (`docs/Tier3_Design/violin_prelude.md` S13.10).

Every genre on the passage engine runs each test; a genre whose slice pools no lengths and states no figure rules (the
cello) must draw none and keep its fixed figures. Each generator ships the inputs it must reject.
"""
from __future__ import annotations

from dataclasses import replace

import pytest

from common.domain_frame import PIN_KINDS
from common.domain_passage_rules import FALL_RANKS, PIN_RANKS, FigureRules
from composition_model.solo_line_figure_pool import _PROBE_FALL, fall_cycles, loops, pin_cycles
from composition_model.solo_line_frame import drawn_frame
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_frame_trace import draw_line, placed_lines
from tests.solo_line_frame_fixtures import PassageGenre, each_genre, place

_METRE, _PER_BEAT = (3, 4), 4      # a 3/4 bar of 16ths, the violin's metre
_BASS = FALL_RANKS[0]
_WALKER, _PIN = PIN_RANKS[0], PIN_RANKS[1]


def _slots(cycle) -> list[str]:
    return [rank for beat in cycle for rank in beat]


def _seeds(genre: PassageGenre) -> tuple[int, ...]:
    return tuple(genre.expected.seeds)


def check_every_fall_cycle_keeps_the_bass_clock_every_rank_and_no_restrike():
    for cls in ("free", "held_beat"):
        for cycle in fall_cycles(metre=_METRE, per_beat=_PER_BEAT, cls=cls):
            slots = _slots(cycle)
            assert [i for i, r in enumerate(slots) if r == _BASS] == [0], cycle
            assert set(slots) == set(FALL_RANKS) and all(a != b for a, b in zip(slots, slots[1:])), cycle
            assert cls != "held_beat" or len(set(cycle[1:])) == 1, cycle


def check_v1s_figures_are_members_and_a_restrike_is_not():
    rules = load_frame_rules(slice_name="violin_prelude")
    metre = rules.metres[0]
    assert rules.surface.fall[metre] in fall_cycles(metre=_METRE, per_beat=_PER_BEAT, cls="free")
    restrike = (("bass", "top", "top", "inner"), ("top", "upper", "inner", "upper"), ("top", "inner", "upper", "inner"))
    assert restrike not in fall_cycles(metre=_METRE, per_beat=_PER_BEAT, cls="free")
    for kind in PIN_KINDS:
        assert rules.surface.pins[kind][metre] in pin_cycles(metre=_METRE, per_beat=_PER_BEAT, places=(1, 3),
                                                             kind=kind), kind


def check_a_cycle_the_literal_repeat_gate_refuses_is_never_offered():
    """A 3-note cell tripled inside the bar (A 5469's statement, the first V2 compose) is a checker ERROR; the gate
    must flag it and the generator must not offer it, while V1's own figure passes."""
    tripled = (("bass", "top", "upper", "inner"), ("top", "upper", "inner", "top"), ("upper", "inner", "top", "upper"))
    assert loops(cycle=tripled, metre=_METRE, probe=_PROBE_FALL)
    assert tripled not in fall_cycles(metre=_METRE, per_beat=_PER_BEAT, cls="free")
    v1 = load_frame_rules(slice_name="violin_prelude").surface.fall[_METRE]
    assert not loops(cycle=v1, metre=_METRE, probe=_PROBE_FALL)


def check_every_pin_cycle_holds_its_places_and_a_stopped_pin_never_restates_one_beat():
    for places in ((1,), (2,), (3,), (1, 3)):
        for kind in PIN_KINDS:
            for cycle in pin_cycles(metre=_METRE, per_beat=_PER_BEAT, places=places, kind=kind):
                slots = _slots(cycle)
                assert slots[0] == _WALKER and set(slots) == set(PIN_RANKS), cycle
                assert all(tuple(i for i, r in enumerate(beat) if r == _PIN) == places for beat in cycle), cycle
                assert all(a != b for a, b in zip(slots, slots[1:])), cycle
                assert kind == PIN_KINDS[0] or len(set(cycle)) > 1, cycle


def check_the_surface_type_admits_every_generated_cycle():
    """The SurfaceRules invariants are the surface's own; every generated cycle must pass them, not only the rules
    the generator restates."""
    rules = load_frame_rules(slice_name="violin_prelude")
    metre = rules.metres[0]
    for cycle in fall_cycles(metre=_METRE, per_beat=_PER_BEAT, cls="held_beat"):
        replace(rules.surface, fall={metre: cycle})
    stopped = pin_cycles(metre=_METRE, per_beat=_PER_BEAT, places=(1,), kind=PIN_KINDS[1])
    for cycle in stopped:
        replace(rules.surface, pins={PIN_KINDS[0]: rules.surface.pins[PIN_KINDS[0]], PIN_KINDS[1]: {metre: cycle}})


def check_figure_rules_refuse_a_pin_on_the_walkers_slot_and_an_unknown_class():
    with pytest.raises(AssertionError):
        FigureRules(fall_classes=("free",), pin_places=((0, 2),))
    with pytest.raises(AssertionError):
        FigureRules(fall_classes=("chromatic",), pin_places=((1,),))
    with pytest.raises(AssertionError):
        pin_cycles(metre=_METRE, per_beat=_PER_BEAT, places=(0,), kind=PIN_KINDS[0])


@pytest.mark.parametrize("genre", each_genre())
def check_drawn_lengths_are_pool_options_and_set_the_sections_bars(genre: PassageGenre):
    rules = load_frame_rules(slice_name=genre.slice)
    by_role = {s.role: s for s in rules.sections}
    for seed in _seeds(genre):
        draw = drawn_frame(slice_name=genre.slice, seed=seed, mode="major")
        drawn = dict(draw.lengths)
        assert set(drawn) == set(rules.lengths) and all(drawn[n] in rules.lengths[n] for n in drawn)
        for role, bars in draw.roles:
            length = by_role[role].length
            assert length is None or bars == drawn.get(length, by_role[role].bars), (role, bars, drawn)
        assert all(f"{name} {bars}" in draw_line(draw=draw) for name, bars in draw.lengths)


@pytest.mark.parametrize("genre", each_genre())
def check_each_passage_section_draws_a_figure_or_none_where_the_slice_generates_none(genre: PassageGenre):
    rules = load_frame_rules(slice_name=genre.slice)
    passages = {s.role: s.passage for s in rules.sections if s.passage is not None}
    for seed in _seeds(genre):
        draw = drawn_frame(slice_name=genre.slice, seed=seed, mode="major")
        if rules.surface.figure_rules is None:
            assert draw.figures == (), "a slice stating no figure rules sounds its fixed figures"
            continue
        drawn = {(role, kind) for role, kind, _cycle in draw.figures}
        expected = {(role, "fall") for role, p in passages.items() if p == "fall" and role in dict(draw.roles)} | {
            (role, kind) for role, p in passages.items() if p == "pin" and role in dict(draw.roles)
            for kind in PIN_KINDS}
        assert drawn == expected, (seed, sorted(drawn), sorted(expected))


@pytest.mark.parametrize("genre", each_genre())
def check_seeds_draw_different_pieces(genre: PassageGenre):
    """The point of S13: across the sweep no two seeds draw the same frame, lengths and figures included."""
    rules = load_frame_rules(slice_name=genre.slice)
    if not rules.lengths and rules.surface.figure_rules is None:
        pytest.skip(f"{genre.slice} pools no lengths and generates no figures")
    draws = [drawn_frame(slice_name=genre.slice, seed=seed, mode="major") for seed in _seeds(genre)]
    shapes = {(d.roles, d.figures) for d in draws}
    assert len(shapes) == len(draws), f"{len(draws) - len(shapes)} seeds repeat another seed's frame"


@pytest.mark.parametrize("genre", each_genre())
def check_every_sweep_seed_places_in_every_gate_key(genre: PassageGenre):
    """A pooled length must leave a placeable frame: every seed of the sweep is placed in every gate key of its
    mode, and its placement lines state the figures it drew. A slice pooling nothing draws its base frames, which
    the gate placements already cover (`solo_line_frame_test`)."""
    rules = load_frame_rules(slice_name=genre.slice)
    if not rules.lengths and rules.surface.figure_rules is None:
        pytest.skip(f"{genre.slice} pools no lengths and generates no figures")
    for key in genre.expected.gate:
        mode = "minor" if key.endswith("m") else "major"
        for seed in _seeds(genre):
            plan = place(genre, draw=drawn_frame(slice_name=genre.slice, seed=seed, mode=mode), home_key=key)
            lines = placed_lines(plan=plan)
            assert bool(plan.draw.figures) == any(line.startswith("L1 Frame figures:") for line in lines)
