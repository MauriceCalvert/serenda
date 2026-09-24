"""The PLAN CENSUS of the passage engine's frame (`docs/Tier3_Design/violin_prelude.md` S11.10 step 4, S11.11).

Every combination draw -- a mode, its timing and the head's length, six in all -- placed in each gate key
of its mode: B, G, B-flat and B minor, fourteen placements. Every count is EXACT, over every walk the
placed plan admits, through the walk chain's own `step` (`tests/solo_line_frame_fixtures.py`):

  * every placement takes candidate #1 and its pins are S11.4's PEDAL-availability table;
  * the walks number what S11.11 measured, 505,924 over the gate, and each section's root paths are its
    counts for the four registered pieces (S11.12);
  * every walk draws with the named anchors: a pin passage's bar 1 is I, the approach's bar 1 is V, the bar
    before the cadence is V, region 0 closes V -> I, and a late frame's home passage walks into the
    departure -- over every walk exactly, and on the walks `draw_walk` draws for seeds 1000-1039;
  * (a) every bar has an admitted root on a live walk -- which the search implies for a placed frame;
  * (b) every free rank has a pitch at every bar of every walk.

Each assertion ships the input it must reject (E007): fixture (a), a minor home passage every bar of which
admits a root but under which no walk exists; fixture (b), a home pin on the compass floor with its walker
above, fed to the walk without condition (2) -- it walks, and no walk leaves the other rank a pitch; and the
minor-late draw, which the placement refuses.
"""
from __future__ import annotations

import functools
import random
from dataclasses import replace

import pytest

from common.domain import FrameDraw, FramePlan, Passage
from common.note_event import midi_name
from composition_model.solo_line_frame import placed_frame
from composition_model.solo_line_frame_keys import coordinates
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_frame_view import frame_view, section_spans
from composition_model.solo_line_frame_walk import frame_admits, guarded_bars, ranks_hold, walker_holds
from composition_model.solo_line_walk import backward, draw_walk, start_state
from composition_model.solo_line_walk_anchors import admitted_roots, bar_keys, natural_scale, token
from composition_model.solo_line_walk_rules import bar_rules
from tests.solo_line_frame_fixtures import (COMPASS, OPEN_STRINGS, SEEDS, SLICE, WALK_GRAMMAR, combination_draw,
                                            forward, gate_placements, grammar, key_at, place, plan_rules,
                                            ranks_clean, section_paths, walks)
from theory.harmony_scale import parse_key

# S11.4's PEDAL availability, the first candidate everywhere: (pin, kind, walker side, walker).
_PINS = {("B", "home"): ("B4", "stopped", "below", "F#4 E4 D#4 C#4 B3"),
         ("B", "M2"): ("C#5", "stopped", "below", "A#4 G#4 F#4 F4 D#4"),     # F4 is E#4, internally sharp-spelt
         ("G", "home"): ("D4", "open", "above", "B4 A4 G4 F#4 E4"),
         ("G", "M2"): ("A4", "open", "below", "F#4 E4 D4 C#4 B3"),
         ("Bb", "home"): ("A#4", "stopped", "below", "F4 D#4 D4 C4 A#3"),
         ("Bb", "M2"): ("C5", "stopped", "below", "A4 G4 F4 E4 D4"),
         ("Bm", "M2"): ("A4", "open", "below", "F#4 E4 D4 C#4 B3")}
# T, D and the apex (S11.5's table): D#6, B5, D6 and D6.
_COORDS = {"B": ("B3", "F#4", "D#6"), "G": ("G3", "D4", "B5"), "Bb": ("A#3", "F4", "D6"), "Bm": ("B3", "F#4", "D6")}
# S11.11: walks per placement, by key and timing (either head length).
_WALKS = {("B", "early"): 31020, ("B", "late"): 38544, ("G", "early"): 31020, ("G", "late"): 24090,
          ("Bb", "early"): 31020, ("Bb", "late"): 38544, ("Bm", "early"): 58724}
_GATE_WALKS = 505924
_BARS = {("early", 1): 22, ("early", 2): 24, ("late", 1): 27, ("late", 2): 29}
# S11.11's root paths per section, for the four registered pieces (S11.12's rows).
_PATHS = {("B", "early", 1): {"statement": 61, "M1": 11, "M2": 2, "approach": 11, "arrival": 3},
          ("G", "late", 2): {"statement": 73, "home": 1, "M1": 6, "M2": 2, "approach": 11, "arrival": 3},
          ("Bb", "late", 1): {"statement": 73, "home": 1, "M1": 11, "M2": 2, "approach": 11, "arrival": 3},
          ("Bm", "early", 2): {"statement": 71, "M1": 11, "M2": 2, "approach": 14, "arrival": 4}}
_HOME_PATH = {"G": ("I", "V", "I", "V", "II"), "Bb": ("I", "II", "I", "V", "I")}
_M2_PATHS = {("I", "V", "I", "V", "II"), ("I", "II", "I", "V", "II")}
_ONE_PATH = {"head": ("I",), "summit": ("V",), "return": ("I",), "final": ("I",)}


@functools.lru_cache(maxsize=None)
def _gate() -> tuple[tuple[str, FrameDraw, FramePlan], ...]:
    return tuple(gate_placements())


@functools.lru_cache(maxsize=None)
def _census(index: int) -> tuple:
    key, draw, plan = _gate()[index]
    rules, beta = plan_rules(plan)
    return key, draw, plan, rules, beta, forward(rules, beta)


def _span(plan: FramePlan, role: str) -> tuple[int, int]:
    phase = next(p for p in plan.walk.phases if p.name == role)
    return phase.first_bar, phase.last_bar


def _numerals(plan: FramePlan, first: int, path: tuple[int, ...]) -> tuple[str, ...]:
    return tuple(token(root=root, key=parse_key(key_at(plan, first + i))) for i, root in enumerate(path))


def check_the_gate_is_fourteen_placements_of_six_draws() -> None:
    gate = _gate()
    assert len(gate) == 14 and len({draw for _k, draw, _p in gate}) == 6
    assert all(plan.walk.bars == _BARS[(draw.timing, draw.head)] for _k, draw, plan in gate)


@pytest.mark.parametrize("index", range(14))
def check_every_placement_takes_candidate_one_and_matches_the_pedal_table(index: int) -> None:
    key, draw, plan, *_ = _census(index)
    assert (plan.candidate, plan.skipped) == (1, 0), f"{key} {draw.timing}: candidate #{plan.candidate}"
    assert tuple(midi_name(p) for p in (plan.tonic, plan.dominant, plan.apex)) == _COORDS[key]
    pins = {p.role: (midi_name(p.pin), p.pin_kind, p.side, " ".join(midi_name(w) for w in p.walker))
            for p in plan.passages if p.figure == "pin"}
    assert pins == {role: _PINS[(key, role)] for role in ("home", "M2") if (key, role) in _PINS
                    and role in dict(draw.roles)}, f"{key} {draw.timing}: {pins}"


@pytest.mark.parametrize("index", range(14))
def check_the_walks_number_what_the_design_measured(index: int) -> None:
    key, draw, _plan, _rules, _beta, counts = _census(index)
    assert walks(counts) == _WALKS[(key, draw.timing)]


def check_the_gate_walks_total() -> None:
    assert sum(walks(_census(i)[5]) for i in range(14)) == _GATE_WALKS


@pytest.mark.parametrize("index", range(14))
def check_every_walk_draws_with_the_named_anchors(index: int) -> None:
    """Exactly, over every walk: each anchored bar holds one root, the region's own degree."""
    key, draw, plan, rules, beta, counts = _census(index)
    cadence = next(a.first_bar for a in plan.walk.arch if a.name == "close")
    fixed = {bar: "I" for p in plan.passages if p.figure == "pin" for bar in (p.first_bar,)}
    fixed.update({_span(plan, "approach")[0]: "V", cadence - 1: "V", cadence: "I", _span(plan, "M1")[0]: "V"})
    for bar, numeral in fixed.items():
        roots = {state[0] for state in counts[bar - 1]}
        assert {token(root=r, key=parse_key(key_at(plan, bar))) for r in roots} == {numeral}, (
            f"{key} {draw.timing}: bar {bar} takes {roots}, not {numeral}")
    closing = plan.walk.regions[0].last_bar
    assert counts[closing - 1] and all(state[1] for state in counts[closing - 1]), "region 0 closes V -> I"


@pytest.mark.parametrize("index", range(14))
def check_census_a_every_bar_has_an_admitted_root_on_a_live_walk(index: int) -> None:
    key, draw, _plan, rules, _beta, counts = _census(index)
    assert all(counts) and all({s[0] for s in counts[bar]} <= set(rules[bar].roots) for bar in range(len(rules))), (
        f"{key} {draw.timing}: census (a) -- a bar has no admitted root on a live walk")


@pytest.mark.parametrize("index", range(14))
def check_every_drawn_walk_keeps_the_anchors(index: int) -> None:
    """The walks `draw_walk` itself draws for seeds 1000-1039, under the plan's own conditioning."""
    key, draw, plan, *_ = _census(index)
    first_region = range(1, plan.walk.regions[0].last_bar + 1)
    for seed in SEEDS:
        degrees = draw_walk(plan=plan.walk, grammar=grammar(), rng=random.Random(seed), admits=plan.walk.admits,
                            guarded=plan.walk.guarded)
        assert all(degrees[p.first_bar - 1] == 1 for p in plan.passages if p.figure == "pin")
        assert degrees[_span(plan, "approach")[0] - 1] == 5 and degrees[_span(plan, "summit")[0] - 1] == 5
        assert degrees[_span(plan, "M1")[0] - 1] == 5, f"{key} seed {seed}: the departure opens on V of X"
        assert any(degrees[b - 1] == 5 and degrees[b] == 1 for b in first_region[:-1]), (
            f"{key} {draw.timing} seed {seed}: region 0 does not close V -> I: {degrees}")


@pytest.mark.parametrize("index", range(14))
def check_census_b_every_free_rank_has_a_pitch_on_every_walk(index: int) -> None:
    key, draw, plan, rules, beta, counts = _census(index)
    assert walks(forward(rules, beta, clean=ranks_clean(plan))) == walks(counts), f"{key} {draw.timing}"


@pytest.mark.parametrize("registered", sorted(_PATHS))
def check_the_registered_pieces_section_root_paths(registered: tuple[str, str, int]) -> None:
    index = next(i for i, (k, d, _p) in enumerate(_gate()) if (k, d.timing, d.head) == registered)
    key, draw, plan, rules, beta, counts = _census(index)
    for role, _bars in draw.roles:
        first, last = _span(plan, role)
        paths = {_numerals(plan, first, p) for p in section_paths(rules, beta, counts, first, last)}
        expected = _PATHS[registered].get(role)
        assert len(paths) == (expected if expected is not None else 1), f"{registered} {role}: {len(paths)} paths"
        assert role not in _ONE_PATH or paths == {_ONE_PATH[role] * (last - first + 1)}, f"{role}: {paths}"
        assert role != "M2" or paths == _M2_PATHS, f"{registered} M2: {paths}"
        assert role != "home" or paths == {_HOME_PATH[key]}, f"{registered} home: {paths}"


def check_the_late_seam_walks_ii_into_v_of_x_in_g() -> None:
    """G late's home -> M1 is II -> V of X on every walk (A minor -> A major, S11.2's joints)."""
    for index in (i for i, (k, d, _p) in enumerate(_gate()) if (k, d.timing) == ("G", "late")):
        _key, _draw, plan, rules, beta, counts = _census(index)
        seam = _span(plan, "M1")[0]
        pairs = {_numerals(plan, seam - 1, p) for p in section_paths(rules, beta, counts, seam - 1, seam)}
        assert pairs == {("II", "V")}, pairs


def _fixture_a() -> tuple:
    """S11.10 step 4 fixture (a): B minor, late, an 8-bar home passage on a stopped F#4 pin with its walker B5
    down to B4 -- beside the M2 an 8-bar early B-minor frame places, as the design's fixture took it."""
    early = combination_draw("minor", "early", 1)
    m2 = next(p for p in place(draw=replace(early, roles=tuple((r, 8 if r == "M2" else b) for r, b in early.roles)),
                               home_key="Bm").passages if p.role == "M2")
    major = combination_draw("major", "late", 1)
    draw = replace(major, mode="minor", roles=tuple((r, 8 if r in ("home", "M2") else b) for r, b in major.roles))
    rules = load_frame_rules(slice_name=SLICE)
    spans = section_spans(draw=draw, rules=rules)
    view = frame_view(draw=draw, rules=rules, home_key="Bm", spans=spans)
    walk_keys, regions = bar_keys(plan=view)
    keys = tuple(view.regions[r].key for r in regions)
    tonic, dominant, apex = coordinates(home_key="Bm", apex_above=rules.apex_above, open_strings=OPEN_STRINGS,
                                        compass=COMPASS)
    scale = [p for p in range(128) if p % 12 in natural_scale(parse_key("Bm"))]
    passages = [Passage(role=s.role, figure="fall", first_bar=a, last_bar=b, pin=None, pin_kind=None, side=None,
                        walker=(), bass={"tonic": tonic, "dominant": dominant}.get(s.bass))
                for s, a, b in spans if s.passage == "fall"]
    home = next((a, b) for s, a, b in spans if s.role == "home")
    passages.append(Passage(role="home", figure="pin", first_bar=home[0], last_bar=home[1], bass=None, pin=66,
                            pin_kind="stopped", side="above", walker=tuple(scale[scale.index(83) - k] for k in range(8))))
    passages.append(replace(m2, first_bar=next(a for s, a, _b in spans if s.role == "M2"),
                            last_bar=next(b for s, _a, b in spans if s.role == "M2")))
    anchors = {a: s.anchor for s, a, _b in spans if s.anchor is not None}
    admits = frame_admits(keys=keys, passages=tuple(passages), anchors=anchors, floor=COMPASS[0], apex=apex)
    return view, admits, admitted_roots(plan=view, keys=walk_keys, regions=regions, admits=admits), passages


def check_fixture_a_every_bar_admits_a_root_but_no_walk_exists() -> None:
    view, admits, roots, passages = _fixture_a()
    assert all(roots), f"fixture (a) must reach the walk: bars {[i + 1 for i, r in enumerate(roots) if not r]} empty"
    bm = parse_key("Bm")
    assert {token(root=r, key=bm) for r in roots[7]} == {"III", "VII"}
    assert {token(root=r, key=bm) for r in roots[8]} == {"II", "IV", "VI"}
    rules = bar_rules(plan=view, admits=admits, guarded=guarded_bars(passages=tuple(passages)))
    beta = backward(rules=rules, grammar=grammar())
    assert start_state(rules=rules) not in beta[0]
    assert not all(forward(rules, beta)), "census (a) must reject fixture (a): no bar reaches a live walk"


def _fixture_b(walker: tuple[int, ...]) -> tuple[FramePlan, dict, dict]:
    """G late, the home pin on the compass floor (open G3), `walker` above it; the admits with and without
    condition (2) at the home bars."""
    plan = place(draw=combination_draw("major", "late", 1), home_key="G")
    first, last = _span(plan, "home")
    floor_pin = replace(next(p for p in plan.passages if p.role == "home"), pin=COMPASS[0], pin_kind="open",
                        side="above", walker=walker)
    doctored = replace(plan, passages=tuple(floor_pin if p.role == "home" else p for p in plan.passages))
    keys = tuple(key_at(plan, bar) for bar in range(1, plan.walk.bars + 1))
    anchors = {p.first_bar: "I" for p in doctored.passages if p.figure == "pin"} | {_span(plan, "M1")[0]: "V"}
    with_two = frame_admits(keys=keys, passages=doctored.passages, anchors=anchors, floor=COMPASS[0], apex=plan.apex)
    without = dict(with_two)
    for bar in range(first, last + 1):
        roots = {natural_scale(parse_key("G"))[0]} if bar == first else set(natural_scale(parse_key("G")))
        without[bar] = frozenset(r for r in roots if walker_holds(key="G", root=r, passage=floor_pin, bar=bar))
    return doctored, with_two, without


def check_fixture_b_walks_without_condition_two_and_no_walk_is_rank_clean() -> None:
    plan, with_two, without = _fixture_b((71, 69, 67, 66, 64))           # B4 A4 G4 F#4 E4
    first, last = _span(plan, "home")
    assert all(not with_two[bar] for bar in range(first, last + 1)), "with (2) every home bar admits nothing"
    rules = bar_rules(plan=plan.walk, admits=without, guarded=plan.walk.guarded)
    beta = backward(rules=rules, grammar=grammar())
    counts = forward(rules, beta)
    assert walks(counts) == 24090
    assert walks(forward(rules, beta, clean=ranks_clean(plan))) == 0, "census (b) must reject fixture (b)"
    home = next(p for p in plan.passages if p.role == "home")
    assert not any(ranks_hold(key="G", root=s[0], passage=home, bar=first, floor=COMPASS[0], apex=plan.apex)
                   for s in counts[first - 1]), "every walk dies at the home bar 1: O's window [55, 54] is empty"


def check_fixture_b_chaz_walker_cannot_walk_even_without_condition_two() -> None:
    plan, _with_two, without = _fixture_b((67, 66, 64, 62, 60))          # G4 F#4 E4 D4 C4
    rules = bar_rules(plan=plan.walk, admits=without, guarded=plan.walk.guarded)
    assert start_state(rules=rules) not in backward(rules=rules, grammar=grammar())[0]


def check_a_minor_late_draw_is_refused() -> None:
    minor_late = replace(combination_draw("major", "late", 1), mode="minor")
    with pytest.raises(AssertionError, match="no pin passage lies in a minor region"):
        placed_frame(draw=minor_late, home_key="Bm", open_strings=OPEN_STRINGS, compass=COMPASS,
                     walk_grammar=WALK_GRAMMAR)
