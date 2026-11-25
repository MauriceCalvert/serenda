"""The frame DRAW and its trace (`docs/Tier3_Design/violin_prelude.md` S11.6, S11.12), for every genre on the passage
engine -- and the HARNESS that runs them (`tests/solo_line_frame_fixtures.py`, `cello_prelude_passage.md` S7.10).

A draw is key-free and memoized: one seed and mode give one frame, every time. It draws only what its mode's
pools offer (the violin's minor never leaves early), its sections are the rules' in the Q11 order with their bars, and
its one trace line states everything a pre-registration reads -- the metre, the timing and the head's length -- so the
genre's seed sweep is swept into the trace here. The placement's own plan states its walk conditioning: the guard
covers every fall bar but each passage's first, and only the sections the rules mark `applied` may carry applied
dominants. The MIDDLE (`cello_prelude_passage.md` S5.4 G11) is drawn AFTER the head: 200 seeds of each mode draw the
metre, timing and head of a fresh salted stream drawing only those three, and the middle as its next draw (the
append law; a stream drawing the middle before the head refuses), and a draw sounds every section but the optional
ones its middle drops -- a genre stating no pool (the violin) every section its timing admits, as before; a middle
no option names, or a draw's middle off its roles, refuses.

The harness holds itself: the combinations DERIVED from each genre's pools equal its expectation file's (a pool the
file does not state refuses); every passage genre pairs with exactly one expectation file (a missing or a stray file
refuses); a file off its shape refuses; and every declared must-reject kind has a genre declaring it (a kind no genre
declares refuses).
"""
from __future__ import annotations

import copy
import random
import typing
from collections.abc import Callable
from dataclasses import replace
from functools import partial

import pytest
import yaml

from common.domain import FrameDraw, FrameWalkView, WalkPlan
from common.domain_frame_rules import FrameRules
from composition_model.solo_line_frame import _FRAME_RNG_SALT, drawn_frame, frame_draw
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_frame_trace import draw_line, placed_lines
from tests.solo_line_frame_fixtures import (EXPECTATIONS, GENRES, Combination, PassageGenre, combination_draw,
                                            combinations, declared, derived_combinations, each_genre,
                                            expectation_path, expected_from, names, paired, place, placement_of)


def _first(genre: PassageGenre) -> Combination:
    return next(iter(genre.expected.combinations))


@pytest.mark.parametrize("genre", each_genre())
def check_a_draw_is_memoized_and_key_free(genre: PassageGenre) -> None:
    seed, mode = genre.expected.seeds[0], _first(genre).mode
    first = drawn_frame(slice_name=genre.slice, seed=seed, mode=mode)
    assert drawn_frame(slice_name=genre.slice, seed=seed, mode=mode) is first
    assert frame_draw(slice_name=genre.slice, seed=seed, mode=mode, metre=first.metre, timing=first.timing,
                      head=first.head, middle=first.middle, lengths=first.lengths) == replace(first, figures=())


def _each_mode() -> list[object]:
    return [pytest.param(genre, mode, id=f"{genre.stem}-{mode}") for genre in GENRES
            for mode in dict.fromkeys(c.mode for c in genre.expected.combinations)]


@pytest.mark.parametrize("genre, mode", _each_mode())
def check_the_sweep_draws_only_the_pools_and_states_them_in_the_trace(genre: PassageGenre, mode: str) -> None:
    offered = {(c.metre, c.timing, c.head, c.middle) for c in genre.expected.combinations if c.mode == mode}
    lines = []
    for seed in genre.expected.seeds:
        draw = drawn_frame(slice_name=genre.slice, seed=seed, mode=mode)
        line = draw_line(draw=draw)
        assert (draw.metre, draw.timing, draw.head, draw.middle) in offered
        metre = f"{draw.metre[0]}/{draw.metre[1]}"
        assert f"seed {seed} {mode}, {metre}, timing {draw.timing}, head {draw.head};" in line and (
            f"; {draw.bars} bars" in line) and all(f"{name} {bars}" in line for name, bars in draw.lengths)
        lines.append(line)
    assert len(set(lines)) == len(lines)


def _each_length() -> list[object]:
    """Each (metre, timing, head, middle) once, drawn in the first combination that takes it; its id
    `<stem>-<timing>-<head>-<bars>`, the metre added where the genre draws more than one (two metres can share a
    timing, a head and a length), and the middle where a mode of the genre draws more than one."""
    params: list[object] = []
    for genre in GENRES:
        first: dict[tuple, tuple[Combination, int]] = {}
        for combination, bars in genre.expected.combinations.items():
            first.setdefault((combination.metre, combination.timing, combination.head, combination.middle),
                             (combination, bars))
        metres = len(genre.expected.rules.metres)
        middles = max(len(pool) for pool in genre.expected.rules.middle.values())
        params += [pytest.param(genre, c, bars, id=f"{genre.stem}-{c.timing}-{c.head}-{bars}" + (
            "" if metres == 1 else f"-{c.metre[0]}{c.metre[1]}") + (
            "" if middles == 1 else "-" + ("+".join(c.middle) or "none"))) for c, bars in first.values()]
    return params


@pytest.mark.parametrize("genre, combination, bars", _each_length())
def check_the_sections_are_the_q11_order_with_their_bars(genre: PassageGenre, combination: Combination,
                                                         bars: int) -> None:
    expected = genre.expected.rules
    draw = combination_draw(genre, combination)
    optional = {role for option in expected.middle[combination.mode] for role in option}
    assert [role for role, _b in draw.roles] == [
        r for r in expected.order if (combination.timing == "late" or r not in expected.late)
        and (r not in optional or r in combination.middle)]
    lengths = dict(draw.roles)
    assert (lengths["head"], lengths["return"]) == (combination.head, combination.head)
    assert {role: lengths[role] for role in expected.lengths if role in lengths} == {
        role: bars for role, bars in expected.lengths.items() if role not in optional or role in combination.middle}
    assert draw.bars == bars


@pytest.mark.parametrize("genre", each_genre())
def check_a_malformed_draw_refuses(genre: PassageGenre) -> None:
    draw = combination_draw(genre, _first(genre))
    with pytest.raises(AssertionError, match="mode is one of"):
        replace(draw, mode="dorian")
    with pytest.raises(AssertionError, match="names each section once"):
        replace(draw, roles=draw.roles + (draw.roles[0],))
    with pytest.raises(AssertionError, match="middle is a tuple of the sections it keeps"):
        replace(draw, middle=list(draw.middle))
    with pytest.raises(AssertionError, match="middle is a tuple of the sections it keeps"):
        replace(draw, middle=("nowhere",))
    with pytest.raises(AssertionError, match="is not an option of the"):
        frame_draw(slice_name=genre.slice, seed=draw.seed, mode=draw.mode, metre=draw.metre, timing=draw.timing,
                   head=draw.head, middle=("nowhere",))
    with pytest.raises(AssertionError, match="a frame is drawn in a mode among"):
        drawn_frame(slice_name=genre.slice, seed=genre.expected.seeds[0], mode="dorian")


@pytest.mark.parametrize("genre", each_genre())
def check_the_plan_states_its_walk_conditioning(genre: PassageGenre) -> None:
    probe = genre.expected.probes["conditioning"]
    key, combination = placement_of(probe["placement"])
    draw: FrameDraw = combination_draw(genre, combination)
    plan = place(genre, draw=draw, home_key=key)
    spans = {p.name: (p.first_bar, p.last_bar) for p in plan.walk.phases}
    falls = [p for p in plan.passages if p.figure == "fall"]
    assert [p.role for p in falls] == list(probe["falls"])
    assert plan.walk.guarded == frozenset(b for p in falls for b in range(p.first_bar + 1, p.last_bar + 1))
    applied = {b for role in genre.expected.rules.applied for b in range(spans[role][0], spans[role][1] + 1)}
    assert plan.walk.plain == frozenset(range(1, plan.walk.bars + 1)) - applied
    assert set(plan.walk.admits) == {b for p in plan.passages for b in range(p.first_bar, p.last_bar + 1)}
    degree, opens, closes = probe["block"]
    block = plan.walk.pedals[plan.walk.block]
    assert (block.degree, block.first_bar, block.last_bar) == (degree, spans[opens][0], spans[closes][0])
    regions = [names(region) for region in probe["regions"]]
    assert [r.degree for r in plan.walk.regions] == [d for d, _k in regions]
    assert [r.key for r in plan.walk.regions] == [k for _d, k in regions]


@pytest.mark.parametrize("genre", each_genre())
def check_the_placement_lines_state_the_plan(genre: PassageGenre) -> None:
    probe = genre.expected.probes["placement_lines"]
    key, combination = placement_of(probe["placement"])
    lines = placed_lines(plan=place(genre, draw=combination_draw(genre, combination), home_key=key))
    for index, text in probe["ends"].items():
        assert lines[index].endswith(text), lines[index]
    for index, text in probe["equals"].items():
        assert lines[index] == text, lines[index]
    for index, text in probe["contains"].items():
        assert text in lines[index], lines[index]


def check_the_frame_walk_view_carries_every_walk_plan_field_with_its_type() -> None:
    """The walk reads a frame through `FrameWalkView`, so it must satisfy `WalkPlan` field for field."""
    fields = typing.get_type_hints(FrameWalkView)
    members = [name for name, value in vars(WalkPlan).items() if isinstance(value, property)]
    assert len(members) == 10, f"WalkPlan names {members}; the walk chain reads ten fields"
    for name in members:
        assert name in fields, f"FrameWalkView has no {name}, so it does not satisfy WalkPlan"
        assert typing.get_type_hints(getattr(WalkPlan, name).fget)["return"] == fields[name], name


# ------------------------------------------------------------------------------------------ the harness itself
def _agree(genre: PassageGenre, derived: tuple[Combination, ...]) -> None:
    stated = tuple(genre.expected.combinations)
    assert derived == stated, (
        f"{genre.stem}: the pools draw {derived}, the expectation file states {stated} -- a pool change changes what "
        f"the census covers: measure every new combination, and state it")


@pytest.mark.parametrize("genre", each_genre())
def check_the_combinations_derived_from_the_pools_equal_the_expectation_files(genre: PassageGenre) -> None:
    _agree(genre, combinations(genre))


@pytest.mark.parametrize("genre", each_genre())
def check_a_pool_the_expectation_file_does_not_state_refuses(genre: PassageGenre) -> None:
    """A head length added to the pools, and a combination the file states dropped: each must refuse."""
    rules = load_frame_rules(slice_name=genre.slice)
    grown = derived_combinations(timings=rules.timings, metres=rules.metres,
                                 heads={metre: heads + (max(heads) + 1,) for metre, heads in rules.heads.items()},
                                 middles=rules.middles)
    with pytest.raises(AssertionError, match="a pool change"):
        _agree(genre, grown)
    with pytest.raises(AssertionError, match="a pool change"):
        _agree(genre, combinations(genre)[:-1])


def check_every_passage_genre_pairs_with_its_one_expectation_file() -> None:
    assert GENRES and all(expectation_path(genre.slice).is_file() for genre in GENRES)
    paired(slices=[genre.slice for genre in GENRES], files={p.stem for p in EXPECTATIONS.glob("*.yaml")})


def check_a_missing_or_a_stray_expectation_file_refuses() -> None:
    with pytest.raises(AssertionError, match="write the missing, delete the stray"):
        paired(slices=["passage_slice"], files={"passage_slice", "stray_slice"})
    with pytest.raises(AssertionError, match="write the missing, delete the stray"):
        paired(slices=["passage_slice", "missing_slice"], files={"passage_slice"})
    with pytest.raises(AssertionError, match="each genre on its own slice"):
        paired(slices=["passage_slice", "passage_slice"], files={"passage_slice"})


def _doc(genre: PassageGenre) -> dict:
    return yaml.safe_load(expectation_path(genre.slice).read_text(encoding="utf-8"))


@pytest.mark.parametrize("genre", each_genre())
def check_an_expectation_file_off_its_shape_refuses(genre: PassageGenre) -> None:
    """A table left out, a stray table, a probe or a row missing a key, a kind the harness does not know, and a
    declared kind's spec with a stray key: each refuses, naming what to fix."""
    assert expected_from(doc=_doc(genre), where="fixture") == genre.expected
    silent = _doc(genre)
    del silent["summits"]
    stray = _doc(genre) | {"tolerance": 1}
    probe = _doc(genre)
    del probe["late_seam"]["pairs"]
    row = _doc(genre)
    del next(iter(row["placements"].values()))["walks"]
    kind = _doc(genre)
    kind["must_reject"]["hunch"] = {}
    spec = _doc(genre)
    first_kind = next(iter(spec["must_reject"]))
    spec["must_reject"][first_kind] = copy.deepcopy(spec["must_reject"][first_kind]) | {"weight": 2}
    for doc, match in ((silent, r"missing \['summits'\]"), (stray, r"stray \['tolerance'\]"),
                       (probe, "late_seam states exactly"), (row, "placements.* states exactly"),
                       (kind, "is none of them"), (spec, f"must_reject.{first_kind} states exactly")):
        with pytest.raises(AssertionError, match=match):
            expected_from(doc=doc, where="fixture")


def check_every_must_reject_kind_is_declared_by_some_passage_genre() -> None:
    declared(genres=GENRES)


def check_a_kind_no_genre_declares_refuses() -> None:
    bare = tuple(replace(genre, expected=replace(genre.expected, must_reject={})) for genre in GENRES)
    with pytest.raises(AssertionError, match="the engine would lose them"):
        declared(genres=bare)


# ------------------------------------------------------------------------------------------ the middle draw (G11)
_APPEND_SEEDS = range(200)        # the append law's seeds, per mode
Drawn = tuple[tuple[int, int], str, int, tuple[str, ...]]     # a draw's (metre, timing, head, middle)


def _appended(rules: FrameRules, *, seed: int, mode: str) -> Drawn:
    """The law's REFERENCE, independent of `drawn_frame`: a fresh salted stream drawing exactly the three draws the
    frame took before G11 -- metre, timing, head -- and then the middle, as the stream's next draw."""
    rng = random.Random(seed + _FRAME_RNG_SALT)
    metre = rng.choice(rules.metres)
    timing = rng.choice(rules.timings[mode])
    head = rng.choice(rules.heads[metre])
    return metre, timing, head, rng.choice(rules.middles[mode])


def _inserted(rules: FrameRules, *, seed: int, mode: str) -> Drawn:
    """The draw the law forbids: the middle INSERTED before the head."""
    rng = random.Random(seed + _FRAME_RNG_SALT)
    metre = rng.choice(rules.metres)
    timing = rng.choice(rules.timings[mode])
    middle = rng.choice(rules.middles[mode])
    return metre, timing, rng.choice(rules.heads[metre]), middle


def _drawn(genre: PassageGenre, *, seed: int, mode: str) -> Drawn:
    """What `drawn_frame` draws for this seed and mode."""
    draw = drawn_frame(slice_name=genre.slice, seed=seed, mode=mode)
    return draw.metre, draw.timing, draw.head, draw.middle


def _append_law(rules: FrameRules, *, mode: str, draws: Callable[..., Drawn]) -> None:
    """Every append-law seed of `mode` `draws` (called `draws(seed=, mode=)`) what the reference stream draws."""
    off = [seed for seed in _APPEND_SEEDS if draws(seed=seed, mode=mode) != _appended(rules, seed=seed, mode=mode)]
    assert not off, (
        f"{rules.slice_name}: {len(off)} of {len(_APPEND_SEEDS)} {mode} seeds (seed {off[0]} first) break the "
        f"append law: the frame's salted stream draws metre -> timing -> head -> middle -- append a draw after "
        f"these, never insert one")


@pytest.mark.parametrize("genre", each_genre())
def check_the_middle_is_drawn_after_the_head(genre: PassageGenre) -> None:
    """THE APPEND LAW (G11): the middle is drawn from the frame's salted stream AFTER the head, so no seed's metre,
    timing or head moves -- 200 seeds of each mode draw the metre, timing and head a fresh salted stream drawing only
    those three draws (the frame before G11), and the middle as that stream's next draw. The reference never asks
    `drawn_frame`, so a draw inserted before the head fails it whatever the pools' sizes (a `choice` over one option
    and over two consumes the stream alike, so no toggled pool can show it)."""
    rules = load_frame_rules(slice_name=genre.slice)
    for mode in sorted(rules.timings):
        _append_law(rules, mode=mode, draws=partial(_drawn, genre))


@pytest.mark.parametrize("genre", each_genre())
def check_a_middle_drawn_before_the_head_breaks_the_append_law(genre: PassageGenre) -> None:
    """Must reject: a stream drawing the middle before the head, in each mode, on the genre's committed pools (the
    violin's one empty option among them) -- the law's check can see the insertion it forbids."""
    rules = load_frame_rules(slice_name=genre.slice)
    for mode in sorted(rules.timings):
        with pytest.raises(AssertionError, match="break the append law"):
            _append_law(rules, mode=mode, draws=partial(_inserted, rules))


@pytest.mark.parametrize("genre", each_genre())
def check_a_draw_sounds_every_section_but_the_optional_ones_its_middle_drops(genre: PassageGenre) -> None:
    """Every combination's roles are the sections its timing admits, less the optional ones -- the roles the mode's
    middle pool names -- its middle does not keep; and a genre whose pool is one empty option (the violin: no middle
    pool stated) sounds every section its timing admits in every combination, as before G11."""
    rules = load_frame_rules(slice_name=genre.slice)
    for c in combinations(genre):
        draw = frame_draw(slice_name=genre.slice, seed=genre.expected.seeds[0], mode=c.mode, metre=c.metre,
                          timing=c.timing, head=c.head, middle=c.middle)
        optional = {role for option in rules.middles[c.mode] for role in option}
        admitted = [s.role for s in rules.sections if c.timing in s.timings]
        assert [role for role, _bars in draw.roles] == [r for r in admitted if r not in optional or r in c.middle]
        assert optional or [role for role, _bars in draw.roles] == admitted
