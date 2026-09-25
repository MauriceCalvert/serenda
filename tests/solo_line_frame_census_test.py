"""The PLAN CENSUS of the passage engine's frame (`docs/Tier3_Design/violin_prelude.md` S11.10 step 4, S11.11), for
every genre on the engine (the harness, `tests/solo_line_frame_fixtures.py`: each number below is the genre's
expectation file's).

Every combination draw -- a mode, its metre, its timing and the head's length -- placed in each gate key of its mode
(the violin's: six draws in B, G, B-flat and B minor, fourteen placements). Every count is EXACT, over every walk the
placed plan admits, through the walk chain's own `step`:

  * every placement takes the candidate the file states, and its pins are the genre's PEDAL-availability table (the
    violin's: candidate #1 everywhere, S11.4's table);
  * the walks number what the design measured (the violin's: S11.11, 505,924 over the gate), and each section's root
    paths are its counts for the registered pieces (S11.12);
  * every walk draws with the named anchors: a pin passage's bar 1 is I, the approach's bar 1 is V, the bar before
    the cadence is V, region 0 closes V -> I, a section stating an `anchor` opens on it and one stating `lands` ends
    on it (G10) -- each read per section from the slice's rules (the cello's departures M1, M3 and M4 all open on
    V), never one role hard-coded -- and a late frame's home passage walks into the departure -- over every walk
    exactly, and on the walks `draw_walk` draws for every seed of the genre's sweep (must reject: a walk opening a
    section off its `anchor`, and one ending M1 on V where it lands on I);
  * (a) every bar has an admitted root on a live walk -- which the search implies for a placed frame;
  * (b) every free rank has a pitch at every bar of every walk.

Each assertion ships the input it must reject (E007), built from a genre's own values and run under every genre
declaring it: fixture (a), a minor home passage every bar of which admits a root but under which no walk exists;
fixture (b), a home pin on the compass floor with its walker above, fed to the walk without condition (2) -- it walks,
and no walk leaves the other rank a pitch; the minor-late draw, which the placement refuses; and `lands`, LOAD-BEARING
(G10): the declared placement's section, its `lands` doctored to `none`, ends on another numeral on some walks, and,
stated, on its numeral on every walk.
"""
from __future__ import annotations

import functools
import random
from dataclasses import replace

import pytest

from common.domain import FrameDraw, FramePlan, FrameWalkView, Passage
from common.domain_frame_rules import FrameRules
from common.note_event import midi_name
from composition_model.solo_line_frame import placed_frame
from composition_model.solo_line_frame_keys import coordinates, placement, section_anchors, walk_guards
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_frame_view import frame_view, section_spans
from composition_model.solo_line_frame_walk import frame_admits, ranks_hold, walker_holds
from composition_model.solo_line_walk import backward, draw_walk, start_state
from composition_model.solo_line_walk_anchors import NUMERALS, admitted_roots, bar_keys, natural_scale, token
from composition_model.solo_line_walk_rules import bar_rules
from tests.solo_line_frame_fixtures import (GENRES, PassageGenre, Registered, combination_draw, combination_of,
                                            declaring, drawn_combination, each_genre, each_placement, forward,
                                            gate_placements, grammar, key_at, midi_of, names, place, placement_of,
                                            plan_rules, ranks_clean, section_paths, walks)
from theory.harmony_scale import parse_key


@functools.lru_cache(maxsize=None)
def _gate(genre: PassageGenre) -> tuple[tuple[str, FrameDraw, FramePlan], ...]:
    return tuple(gate_placements(genre))


@functools.lru_cache(maxsize=None)
def _census(genre: PassageGenre, index: int) -> tuple:
    key, draw, plan = _gate(genre)[index]
    rules, beta = plan_rules(genre, plan)
    return key, draw, plan, rules, beta, forward(genre, rules, beta)


def _span(plan: FramePlan, role: str) -> tuple[int, int]:
    phase = next(p for p in plan.walk.phases if p.name == role)
    return phase.first_bar, phase.last_bar


def _numerals(plan: FramePlan, first: int, path: tuple[int, ...]) -> tuple[str, ...]:
    return tuple(token(root=root, key=parse_key(key_at(plan, first + i))) for i, root in enumerate(path))


def _landing(plan: FramePlan) -> dict[int, str]:
    """Bar -> the numeral a section's `lands` fixes on its last bar (G10)."""
    spans = section_spans(draw=plan.draw, rules=load_frame_rules(slice_name=plan.draw.slice_name))
    return {last: s.lands for s, _first, last in spans if s.lands is not None}


def _anchoring(plan: FramePlan) -> dict[int, str]:
    """Bar -> the numeral a section's `anchor` fixes on its first bar, every section the rules anchor."""
    spans = section_spans(draw=plan.draw, rules=load_frame_rules(slice_name=plan.draw.slice_name))
    return {first: s.anchor for s, first, _last in spans if s.anchor is not None}


def _off(fixed: dict[int, str], degrees: list[int] | tuple[int, ...]) -> list[int]:
    """The bars of `fixed` a walk (1-based degrees, index 0 is bar 1) does not take the numeral of."""
    return [bar for bar, numeral in sorted(fixed.items()) if degrees[bar - 1] != NUMERALS.index(numeral) + 1]


@pytest.mark.parametrize("genre", each_genre())
def check_the_gate_is_fourteen_placements_of_six_draws(genre: PassageGenre) -> None:
    """The gate is the file's placements, in its order, drawing each combination the file states once, at its bars
    (the violin's: fourteen placements of six draws)."""
    gate, expected = _gate(genre), genre.expected
    assert [(key, drawn_combination(draw)) for key, draw, _plan in gate] == list(expected.placements)
    assert len({draw for _k, draw, _p in gate}) == len(expected.combinations)
    assert all(plan.walk.bars == expected.combinations[drawn_combination(draw)] for _k, draw, plan in gate)


@pytest.mark.parametrize("genre, index", each_placement())
def check_every_placement_takes_candidate_one_and_matches_the_pedal_table(genre: PassageGenre, index: int) -> None:
    key, draw, plan, *_ = _census(genre, index)
    counts = genre.expected.placements[(key, drawn_combination(draw))]
    assert (plan.candidate, plan.skipped) == (counts.candidate, counts.skipped), (
        f"{key} {draw.timing}: candidate #{plan.candidate}")
    assert tuple(midi_name(p) for p in (plan.tonic, plan.dominant, plan.apex)) == genre.expected.coordinates[key]
    pins = {p.role: (midi_name(p.pin), p.pin_kind, p.side, " ".join(midi_name(w) for w in p.walker))
            for p in plan.passages if p.figure == "pin"}
    assert pins == {role: row for (k, role), row in genre.expected.pins.items()
                    if k == key and role in dict(draw.roles)}, f"{key} {draw.timing}: {pins}"


@pytest.mark.parametrize("genre, index", each_placement())
def check_the_walks_number_what_the_design_measured(genre: PassageGenre, index: int) -> None:
    key, draw, _plan, _rules, _beta, counts = _census(genre, index)
    assert walks(counts) == genre.expected.placements[(key, drawn_combination(draw))].walks


@pytest.mark.parametrize("genre", each_genre())
def check_the_gate_walks_total(genre: PassageGenre) -> None:
    assert sum(walks(_census(genre, i)[5]) for i in range(len(genre.expected.placements))) == (
        genre.expected.gate_walks)


@pytest.mark.parametrize("genre, index", each_placement())
def check_every_walk_draws_with_the_named_anchors(genre: PassageGenre, index: int) -> None:
    """Exactly, over every walk: each anchored bar holds one root, the region's own degree."""
    key, draw, plan, rules, beta, counts = _census(genre, index)
    cadence = next(a.first_bar for a in plan.walk.arch if a.name == "close")
    fixed = {bar: "I" for p in plan.passages if p.figure == "pin" for bar in (p.first_bar,)}
    fixed.update({_span(plan, "approach")[0]: "V", cadence - 1: "V", cadence: "I"})
    fixed.update(_anchoring(plan) | _landing(plan))
    for bar, numeral in fixed.items():
        roots = {state[0] for state in counts[bar - 1]}
        assert {token(root=r, key=parse_key(key_at(plan, bar))) for r in roots} == {numeral}, (
            f"{key} {draw.timing}: bar {bar} takes {roots}, not {numeral}")
    closing = plan.walk.regions[0].last_bar
    assert counts[closing - 1] and all(state[1] for state in counts[closing - 1]), "region 0 closes V -> I"


@pytest.mark.parametrize("genre, index", each_placement())
def check_census_a_every_bar_has_an_admitted_root_on_a_live_walk(genre: PassageGenre, index: int) -> None:
    key, draw, _plan, rules, _beta, counts = _census(genre, index)
    assert all(counts) and all({s[0] for s in counts[bar]} <= set(rules[bar].roots) for bar in range(len(rules))), (
        f"{key} {draw.timing}: census (a) -- a bar has no admitted root on a live walk")


@pytest.mark.parametrize("genre, index", each_placement())
def check_every_drawn_walk_keeps_the_anchors(genre: PassageGenre, index: int) -> None:
    """The walks `draw_walk` itself draws for every seed of the genre's sweep, under the plan's own conditioning."""
    key, draw, plan, *_ = _census(genre, index)
    first_region = range(1, plan.walk.regions[0].last_bar + 1)
    anchoring, landing = _anchoring(plan), _landing(plan)
    for seed in genre.expected.seeds:
        degrees = draw_walk(plan=plan.walk, grammar=grammar(genre), rng=random.Random(seed),
                            admits=plan.walk.admits, guarded=plan.walk.guarded, unheld=plan.walk.unheld)
        assert all(degrees[p.first_bar - 1] == 1 for p in plan.passages if p.figure == "pin")
        assert degrees[_span(plan, "approach")[0] - 1] == 5 and degrees[_span(plan, "summit")[0] - 1] == 5
        assert not _off(anchoring, degrees), f"{key} seed {seed}: bars {_off(anchoring, degrees)} off their anchors"
        assert any(degrees[b - 1] == 5 and degrees[b] == 1 for b in first_region[:-1]), (
            f"{key} {draw.timing} seed {seed}: region 0 does not close V -> I: {degrees}")
        assert not _off(landing, degrees), f"{key} seed {seed}: bars {_off(landing, degrees)} off lands"


@pytest.mark.parametrize("genre", each_genre())
def check_a_walk_off_its_sections_lands_is_refused(genre: PassageGenre) -> None:
    """Must reject: a walk ending M1 on V where M1 lands on I (the landing doctored onto the genre's first gate
    placement); the same walk ending it on I passes."""
    plan = _gate(genre)[0][2]
    last = _span(plan, "M1")[1]
    degrees = [1] * plan.walk.bars
    degrees[last - 1] = 5
    assert _off({last: "I"}, degrees) == [last]
    degrees[last - 1] = 1
    assert _off({last: "I"}, degrees) == []


@pytest.mark.parametrize("genre", each_genre())
def check_a_walk_off_its_sections_anchor_is_refused(genre: PassageGenre) -> None:
    """Must reject: on the genre's first gate placement, a walk taking every anchored bar's degree passes, and the
    same walk moved off any ONE section's anchor -- each of the cello's M1, M3 and M4 among them -- is refused at
    exactly that bar."""
    plan = _gate(genre)[0][2]
    anchoring = _anchoring(plan)
    assert {role for role in ("M1", "M3", "M4") if role in dict(plan.draw.roles)} <= {
        s.role for s, first, _last in section_spans(draw=plan.draw, rules=load_frame_rules(
            slice_name=plan.draw.slice_name)) if first in anchoring}, "every departure the draw keeps is anchored"
    on = [1] * plan.walk.bars
    for bar, numeral in anchoring.items():
        on[bar - 1] = NUMERALS.index(numeral) + 1
    assert anchoring and _off(anchoring, on) == []
    for bar in anchoring:
        off = list(on)
        off[bar - 1] = on[bar - 1] % len(NUMERALS) + 1
        assert _off(anchoring, off) == [bar]


@pytest.mark.parametrize("genre, index", each_placement())
def check_census_b_every_free_rank_has_a_pitch_on_every_walk(genre: PassageGenre, index: int) -> None:
    key, draw, plan, rules, beta, counts = _census(genre, index)
    assert walks(forward(genre, rules, beta, clean=ranks_clean(plan))) == walks(counts), f"{key} {draw.timing}"


def _each_registered() -> list[object]:
    return [pytest.param(genre, registered, id=f"{genre.stem}-registered{i}") for genre in GENRES
            for i, registered in enumerate(genre.expected.registered)]


@pytest.mark.parametrize("genre, registered", _each_registered())
def check_the_registered_pieces_section_root_paths(genre: PassageGenre, registered: Registered) -> None:
    expected = genre.expected
    index = next(i for i, (k, d, _p) in enumerate(_gate(genre))
                 if (k, drawn_combination(d)) == (registered.key, registered.combination))
    key, draw, plan, rules, beta, counts = _census(genre, index)
    for role, _bars in draw.roles:
        first, last = _span(plan, role)
        paths = {_numerals(plan, first, p) for p in section_paths(genre, rules, beta, counts, first, last)}
        count = registered.paths.get(role)
        assert len(paths) == (count if count is not None else 1), f"{registered.key} {role}: {len(paths)} paths"
        assert role not in expected.one_path or paths == {expected.one_path[role] * (last - first + 1)}, (
            f"{role}: {paths}")
        assert role != "M2" or paths == expected.m2_paths, f"{registered.key} M2: {paths}"
        assert role != "home" or paths == {expected.home_paths[key]}, f"{registered.key} home: {paths}"


@pytest.mark.parametrize("genre", each_genre())
def check_the_late_seam_walks_ii_into_v_of_x_in_g(genre: PassageGenre) -> None:
    """In the genre's late-seam key and timing, home -> M1 walks the stated numeral pairs on every walk (the violin's:
    G late, II -> V of X, A minor -> A major, S11.2's joints)."""
    probe = genre.expected.probes["late_seam"]
    seams = [i for i, (k, d, _p) in enumerate(_gate(genre)) if (k, d.timing) == (probe["key"], probe["timing"])]
    assert seams, f"the gate places no {probe['key']} {probe['timing']} frame, so the late seam tests nothing"
    for index in seams:
        _key, _draw, plan, rules, beta, counts = _census(genre, index)
        seam = _span(plan, "M1")[0]
        pairs = {_numerals(plan, seam - 1, p) for p in section_paths(genre, rules, beta, counts, seam - 1, seam)}
        assert pairs == {names(pair) for pair in probe["pairs"]}, pairs


def _fixture_a(genre: PassageGenre) -> tuple:
    """S11.10 step 4 fixture (a), from the genre's `must_reject.fixture_a`: the `late` draw turned to the key's mode,
    its home and M2 passages `bars` long, the home passage set by hand (pin, kind, walker side, walker) beside the M2
    the `early` draw places at that length -- the violin's: B minor, an 8-bar home passage on a stopped F#4 pin with
    its walker B5 down to B4, as the design's fixture took it."""
    spec = genre.expected.must_reject["fixture_a"]
    key, length = spec["key"], spec["bars"]
    early = combination_draw(genre, combination_of(spec["early"]))
    m2 = next(p for p in place(genre, draw=replace(early, roles=tuple((r, length if r == "M2" else b)
                                                                      for r, b in early.roles)),
                               home_key=key).passages if p.role == "M2")
    late = combination_draw(genre, combination_of(spec["late"]))
    draw = replace(late, mode=parse_key(key)[1],
                   roles=tuple((r, length if r in ("home", "M2") else b) for r, b in late.roles))
    rules = load_frame_rules(slice_name=genre.slice)
    spans = section_spans(draw=draw, rules=rules)
    view = frame_view(draw=draw, rules=rules, home_key=key, spans=spans)
    walk_keys, regions = bar_keys(plan=view)
    keys = tuple(view.regions[r].key for r in regions)
    tonic, dominant, apex = coordinates(home_key=key, apex_above=rules.apex_above, dominant_rule=rules.dominant,
                                        open_strings=genre.open_strings, compass=genre.compass)
    pin, kind, side, walker = spec["home"]
    passages = [Passage(role=s.role, figure="fall", first_bar=a, last_bar=b, pin=None, pin_kind=None, side=None,
                        walker=(), bass={"tonic": tonic, "dominant": dominant}.get(s.bass))
                for s, a, b in spans if s.passage == "fall"]
    home = next((a, b) for s, a, b in spans if s.role == "home")
    passages.append(Passage(role="home", figure="pin", first_bar=home[0], last_bar=home[1], bass=None,
                            pin=midi_of(pin), pin_kind=kind, side=side,
                            walker=tuple(midi_of(w) for w in names(walker))))
    passages.append(replace(m2, first_bar=next(a for s, a, _b in spans if s.role == "M2"),
                            last_bar=next(b for s, _a, b in spans if s.role == "M2")))
    anchors = section_anchors(spans=spans)
    admits = frame_admits(keys=keys, passages=tuple(passages), anchors=anchors, floor=genre.compass[0], apex=apex,
                          rules=rules.passages)
    guards = walk_guards(spans=spans, passages=tuple(passages), pedal_holds=rules.pedal_holds)
    return view, admits, admitted_roots(plan=view, keys=walk_keys, regions=regions, admits=admits), guards


@pytest.mark.parametrize("genre", declaring("fixture_a"))
def check_fixture_a_every_bar_admits_a_root_but_no_walk_exists(genre: PassageGenre) -> None:
    spec = genre.expected.must_reject["fixture_a"]
    view, admits, roots, (guarded, unheld) = _fixture_a(genre)
    assert all(roots), f"fixture (a) must reach the walk: bars {[i + 1 for i, r in enumerate(roots) if not r]} empty"
    key = parse_key(spec["key"])
    assert spec["roots"], "fixture (a) names the bars whose admitted numerals it holds"
    for bar, numerals in spec["roots"].items():
        assert {token(root=r, key=key) for r in roots[bar - 1]} == set(names(numerals)), f"bar {bar}"
    rules = bar_rules(plan=view, admits=admits, guarded=guarded, unheld=unheld)
    beta = backward(rules=rules, grammar=grammar(genre))
    assert start_state(rules=rules) not in beta[0]
    assert not all(forward(genre, rules, beta)), "census (a) must reject fixture (a): no bar reaches a live walk"


def _fixture_b(genre: PassageGenre, walker: tuple[int, ...]) -> tuple[FramePlan, dict, dict]:
    """The genre's `must_reject.fixture_b` placement (the violin's: G late), its home pin moved onto the compass floor
    (open; the violin's G3), `walker` above it; the admits with and without condition (2) at the home bars."""
    key, combination = placement_of(genre.expected.must_reject["fixture_b"]["placement"])
    plan = place(genre, draw=combination_draw(genre, combination), home_key=key)
    first, last = _span(plan, "home")
    floor_pin = replace(next(p for p in plan.passages if p.role == "home"), pin=genre.compass[0], pin_kind="open",
                        side="above", walker=walker)
    doctored = replace(plan, passages=tuple(floor_pin if p.role == "home" else p for p in plan.passages))
    keys = tuple(key_at(plan, bar) for bar in range(1, plan.walk.bars + 1))
    anchors = {p.first_bar: "I" for p in doctored.passages if p.figure == "pin"} | {_span(plan, "M1")[0]: "V"}
    with_two = frame_admits(keys=keys, passages=doctored.passages, anchors=anchors, floor=genre.compass[0],
                            apex=plan.apex, rules=load_frame_rules(slice_name=genre.slice).passages)
    without = dict(with_two)
    scale = natural_scale(parse_key(key))
    for bar in range(first, last + 1):
        roots = {scale[0]} if bar == first else set(scale)
        without[bar] = frozenset(r for r in roots if walker_holds(key=key, root=r, passage=floor_pin, bar=bar))
    return doctored, with_two, without


@pytest.mark.parametrize("genre", declaring("fixture_b"))
def check_fixture_b_walks_without_condition_two_and_no_walk_is_rank_clean(genre: PassageGenre) -> None:
    spec = genre.expected.must_reject["fixture_b"]
    key, _combination = placement_of(spec["placement"])
    plan, with_two, without = _fixture_b(genre, tuple(midi_of(w) for w in names(spec["walker"])))
    first, last = _span(plan, "home")
    assert all(not with_two[bar] for bar in range(first, last + 1)), "with (2) every home bar admits nothing"
    rules = bar_rules(plan=plan.walk, admits=without, guarded=plan.walk.guarded, unheld=plan.walk.unheld)
    beta = backward(rules=rules, grammar=grammar(genre))
    counts = forward(genre, rules, beta)
    assert walks(counts) == spec["walks"]
    assert walks(forward(genre, rules, beta, clean=ranks_clean(plan))) == 0, "census (b) must reject fixture (b)"
    home = next(p for p in plan.passages if p.role == "home")
    passage_rules = load_frame_rules(slice_name=genre.slice).passages
    assert not any(ranks_hold(key=key, root=s[0], passage=home, bar=first, floor=genre.compass[0], apex=plan.apex,
                              rules=passage_rules) for s in counts[first - 1]), (
        "every walk dies at the home bar 1: O's window is empty")


@pytest.mark.parametrize("genre", declaring("fixture_b"))
def check_fixture_b_chaz_walker_cannot_walk_even_without_condition_two(genre: PassageGenre) -> None:
    chaz = genre.expected.must_reject["fixture_b"]["chaz"]
    plan, _with_two, without = _fixture_b(genre, tuple(midi_of(w) for w in names(chaz)))
    rules = bar_rules(plan=plan.walk, admits=without, guarded=plan.walk.guarded, unheld=plan.walk.unheld)
    assert start_state(rules=rules) not in backward(rules=rules, grammar=grammar(genre))[0]


@pytest.mark.parametrize("genre", declaring("minor_late"))
def check_a_minor_late_draw_is_refused(genre: PassageGenre) -> None:
    spec = genre.expected.must_reject["minor_late"]
    minor_late = replace(combination_draw(genre, combination_of(spec["draw"])), mode=parse_key(spec["key"])[1])
    with pytest.raises(AssertionError, match="no pin passage lies in a minor region"):
        placed_frame(draw=minor_late, home_key=spec["key"], open_strings=genre.open_strings, compass=genre.compass,
                     walk_grammar=genre.walk_grammar)


# ------------------------------------------------------------------------------------------ `lands`, load-bearing
def _placed_under(genre: PassageGenre, rules: FrameRules, draw: FrameDraw, key: str) -> FrameWalkView:
    """`draw` placed in `key` under `rules` -- a doctored copy of the loaded rules -- through the placement's own
    functions (`placed_frame`'s steps, its memo and the committed file bypassed): the walk view, admits and guards."""
    spans = section_spans(draw=draw, rules=rules)
    view = frame_view(draw=draw, rules=rules, home_key=key, spans=spans)
    _parsed, regions = bar_keys(plan=view)
    keys = tuple(view.regions[r].key for r in regions)
    coords = coordinates(home_key=key, apex_above=rules.apex_above, dominant_rule=rules.dominant,
                         open_strings=genre.open_strings, compass=genre.compass)
    found = placement(view=view, spans=spans, rules=rules, keys=keys, coords=coords, compass=genre.compass,
                      open_strings=genre.open_strings, grammar=grammar(genre))
    guarded, unheld = walk_guards(spans=spans, passages=found.passages, pedal_holds=rules.pedal_holds)
    return replace(view, admits=found.admits, guarded=guarded, unheld=unheld)


def _ending_on(genre: PassageGenre, view: FrameWalkView, bar: int, numeral: str) -> tuple[int, int]:
    """(every walk of the placed `view`, the walks whose `bar` takes `numeral`), exactly."""
    rules = bar_rules(plan=view, admits=view.admits, guarded=view.guarded, unheld=view.unheld)
    beta = backward(rules=rules, grammar=grammar(genre))
    held = forward(genre, rules, beta, clean=lambda b, root: b != bar or token(
        root=root, key=rules[bar - 1].key) == numeral)
    return walks(forward(genre, rules, beta)), walks(held)


def lands_load(genre: PassageGenre, spec: dict) -> tuple[tuple[int, int], tuple[int, int], tuple[int, int]]:
    """The declared placement's section, its `lands` stated `none` -- (walks, those ending on `ends`) -- and stated as
    `lands` -- (walks, those ending on `lands`), (walks, those ending on `ends`)."""
    key, combination = placement_of(spec["placement"])
    draw = combination_draw(genre, combination)
    rules = load_frame_rules(slice_name=genre.slice)
    last = next(b for s, _a, b in section_spans(draw=draw, rules=rules) if s.role == spec["section"])

    def doctored(lands: str | None) -> FrameRules:
        return replace(rules, sections=tuple(replace(s, lands=lands) if s.role == spec["section"] else s
                                             for s in rules.sections))
    free = _placed_under(genre, doctored(None), draw, key)
    held = _placed_under(genre, doctored(spec["lands"]), draw, key)
    return (_ending_on(genre, free, last, spec["ends"]), _ending_on(genre, held, last, spec["lands"]),
            _ending_on(genre, held, last, spec["ends"]))


@pytest.mark.parametrize("genre", declaring("lands"))
def check_lands_is_load_bearing(genre: PassageGenre) -> None:
    """G10: `lands` fixes a section's LAST bar. Stated `none`, the declared section ends on `ends` on `walks` of its
    walks (the cello's: M1 on V, then the pin's I6/4); stated, every walk ends it on `lands` and none on `ends`."""
    spec = genre.expected.must_reject["lands"]
    (total, ending), (held, landing), (_held, still) = lands_load(genre, spec)
    assert 0 < ending == spec["walks"] < total, f"with lands none, {ending} of {total} walks end on {spec['ends']}"
    assert held == landing > 0 and still == 0, (
        f"with lands {spec['lands']}: {landing} of {held} walks land on it, {still} end on {spec['ends']}")
