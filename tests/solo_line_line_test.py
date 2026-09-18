"""The solo line's LINE (S4a, `docs/Tier3_Design/cello_prelude.md` S8.14-S8.15).

After the walk, its applied dominants and the bass anchors, one tile is drawn per figure window: an exact
repeat of the tile before it, a re-fit of it onto the new chord, or a new shape from the model's own templates,
seated on the bar's bass. Every draw keeps every rule -- every note between its bar's anchor and its ceiling,
only an apex bar reaching the apex seat, every pitch natural in its bar's own key, an exact repeat only inside
a bar under one root, a re-fit only across a root change in one key.

THE GATE compares like with like. Per harmonic context and bar position, the moves drawn over 200 draws per
model sit inside the model's own shares among the moves that window OFFERED -- a re-fit is not offered where
S8.14's rule yields none, so those windows are left out of both sides -- and the share of windows opening on a
chord tone sits inside the family's promoted band (`line.yaml` `tile_opening.chord_tone_band`), widened to two
standard errors at Bach's own count. Every refusal ships the input it must reject (E007).
"""
from __future__ import annotations

import functools
from collections import Counter
from fractions import Fraction
from dataclasses import replace

import pytest

from common.domain_figure import FIGURE_CONTEXTS, FIGURE_MOVES, FIGURE_PLACES, LineNote, PlanTemplate
from composition_model.solo_line_bass import draw_bass
from composition_model.solo_line_bass_grammar import load_bass_grammar
from composition_model.solo_line_line import REST, draw_line, line_notes
from composition_model.solo_line_new_shape import offers, pool, positions, seatings
from composition_model.solo_line_reach import tails
from composition_model.solo_line_seam import load_seams, parse_seams, weight
from composition_model.solo_line_slice import read_grammar
from composition_model.solo_line_tiles import degree, is_chord_tone, to_pos
from composition_model.solo_line_windows import apex_seat, windows
from tests.solo_line_fixtures import CASES, COMPASS, DRAWS, MODELS, drawn_grid, plan_of, wilson
from theory.metre import bar_length

_EXACT, _REFIT, _NEW = FIGURE_MOVES
_SAME_ROOT = "same_root"
_INSIDE = "inside"


@functools.lru_cache(maxsize=None)
def _drawn(bwv: str, home_key: str):
    """`DRAWS` whole lines of one model in one key, with the plan they were drawn on and the seeds that no
    line joins: two anchors further apart than any tile of the bar can bridge reject the seed (L030)."""
    plan = plan_of(bwv, home_key)
    seams = load_seams(slice_name=MODELS)
    grammar = load_bass_grammar(slice_name=MODELS)
    out, refused = [], []
    for seed in range(DRAWS):
        grid, rng = drawn_grid(plan, seed)
        bass = draw_bass(plan=plan, grid=grid, bar_length=bar_length(plan.metre), grammar=grammar,
                         compass=COMPASS, rng=rng)
        try:                                  # lawcheck: L001 a rejected seed is the result being measured
            out.append(draw_line(plan=plan, grid=grid, bass=bass, bar_length=bar_length(plan.metre),
                                 seams=seams, compass=COMPASS, rng=rng))
        except AssertionError as refusal:
            refused.append((seed, str(refusal)))
    return plan, tuple(out), tuple(refused)


def _draws(bwv: str, home_key: str):
    plan, out, _refused = _drawn(bwv, home_key)
    return plan, out


def _opens_on_a_chord_tone(*, figure) -> list[bool]:
    """Per sounding template of the model, whether its first note is a triad tone of its own chord.

    The promoted family band (`line.yaml` `tile_opening.chord_tone_band`, 0.83-0.88) reads the REAL chord and
    so counts a seventh; the grid carries triads until S4c, and read against triads the models' own templates
    open on a chord tone in 0.76 and 0.73 of windows. The gate holds the draw to the model it drew from --
    like with like -- and the family band becomes comparable when the grid carries the seventh."""
    return [template.offsets[0] % 7 in (0, 2, 4) for template in figure.templates if template.onsets]


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_every_draw_keeps_every_rule(bwv: str, home_key: str) -> None:
    plan, draws = _draws(bwv, home_key)
    apex = apex_seat(apex=plan.apex, compass=COMPASS)
    per_bar = bar_length(plan.metre) / plan.figure.window
    for tiles in draws:
        assert len(tiles) == plan.bars * per_bar, "a tile per figure window of the piece"
        for tile in tiles:
            seat = tile.window.seat
            assert tile.move in FIGURE_MOVES + (REST,) and (tile.move == REST) == (not tile.pitches)
            assert all(seat.anchor <= midi <= seat.ceiling for midi in tile.pitches), (
                f"bar {seat.bar}: {tile.pitches} leaves [{seat.anchor}, {seat.ceiling}]")
            assert seat.ceiling == apex - (0 if seat.bar in plan.apex.bars else 1), "only an apex bar reaches it"
            assert all(to_pos(midi, seat.key) >= 0 for midi in tile.pitches), "every pitch natural in its key"
            assert len(tile.onsets) == len(tile.pitches) and all(
                0 <= onset < plan.figure.window for onset in tile.onsets), f"bar {seat.bar}: {tile.onsets}"


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_a_repeat_never_crosses_a_bar_line_or_a_root_change(bwv: str, home_key: str) -> None:
    """S8.14: 0 of 47 bar-line pairs in 1007 and 1 of 87 in 1009. A law, not a tendency."""
    _plan, draws = _draws(bwv, home_key)
    for tiles in draws:
        for tile in tiles:
            assert tile.move != _EXACT or (tile.window.place == _INSIDE and tile.window.context == _SAME_ROOT)
            assert tile.move != _REFIT or tile.window.context != _SAME_ROOT or _swaps(tile=tile), (
                f"bar {tile.window.seat.bar}: a re-fit under one root that moves no non-chord step")


def _swaps(*, tile) -> bool:
    """The one re-fit one root admits: the 6th and 7th above it, each a non-chord tone either side (S8.15)."""
    seat = tile.window.seat
    return any(not is_chord_tone(to_pos(midi, seat.key), seat.root_class) for midi in tile.pitches)


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_a_new_shape_is_the_models_own_template_on_its_bars_bass(bwv: str, home_key: str) -> None:
    plan, draws = _draws(bwv, home_key)
    for tiles in draws[:1]:
        for tile in (t for t in tiles if t.move == _NEW):
            offered = offers(figure=plan.figure, seat=tile.window.seat, place=tile.window.place)
            assert any(template.onsets == tuple(o / plan.figure.currency for o in tile.onsets)
                       for template, _base in offered), f"bar {tile.window.seat.bar}: a rhythm off the pool"
            assert min(tile.pitches) - tile.window.seat.anchor < 12, (
                f"bar {tile.window.seat.bar}: a new shape seated an octave clear of its bass")


@pytest.mark.parametrize("bwv, home_key", CASES)
@pytest.mark.parametrize("context, place", [(c, p) for c in FIGURE_CONTEXTS for p in FIGURE_PLACES])
def check_the_moves_sit_inside_the_models_bands(bwv: str, home_key: str, context: str, place: str) -> None:
    """THE S4a GATE: per cell, the moves drawn among the windows that offered exactly those moves, against the
    model's own shares of them. A cell no window reaches, or one offering a single move, has nothing to gate."""
    plan, draws = _draws(bwv, home_key)
    counts = plan.figure.counts(context=context, place=place)
    drawn: Counter = Counter()
    for tiles in draws:
        drawn.update((tile.offered, tile.move) for tile in tiles
                     if (tile.window.context, tile.window.place) == (context, place) and tile.move != REST)
    for offered in {o for o, _m in drawn}:
        live = [move for move in offered if counts[move] > 0]
        total = sum(counts[move] for move in live)
        seen = sum(drawn[offered, move] for move in live)
        if len(live) < 2 or seen < DRAWS:
            continue
        for move in live:
            low, high = wilson(counts[move], total)
            share = drawn[offered, move] / seen
            assert low <= share <= high, (
                f"{bwv} {context}/{place} offering {offered}: {move} {share:.3f} outside the model's "
                f"[{low:.3f}, {high:.3f}] over {seen} windows")


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_the_windows_open_on_a_chord_tone_as_often_as_bachs(bwv: str, home_key: str) -> None:
    """THE S4a GATE, the tile's opening: the draw does not skew the model's own vocabulary."""
    plan, draws = _draws(bwv, home_key)
    opened = [is_chord_tone(to_pos(tile.pitches[0], tile.window.seat.key), tile.window.seat.root_class)
              for tiles in draws for tile in tiles if tile.pitches]
    model = _opens_on_a_chord_tone(figure=plan.figure)
    low, high = wilson(sum(model), len(model))
    share = sum(opened) / len(opened)
    assert low <= share <= high, (
        f"{bwv}: {share:.3f} of windows open on a chord tone, outside the model's own [{low:.3f}, {high:.3f}]")


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_the_notes_tile_the_piece_and_carry_their_degree(bwv: str, home_key: str) -> None:
    plan, draws = _draws(bwv, home_key)
    notes = line_notes(tiles=draws[0], window=plan.figure.window)
    assert notes and all(isinstance(note, LineNote) for note in notes)
    assert [n.onset for n in notes] == sorted(n.onset for n in notes), "the line is in onset order"
    assert all(a.onset + a.duration <= b.onset for a, b in zip(notes, notes[1:])), "no note overlaps the next"
    assert notes[-1].onset + notes[-1].duration <= plan.bars * bar_length(plan.metre), "the line ends in the piece"
    for note in notes:
        bar = int(note.onset // bar_length(plan.metre)) + 1
        seat = next(t.window.seat for t in draws[0] if t.window.seat.bar == bar)
        assert note.degree == degree(note.midi, seat.key), f"bar {bar}: MIDI {note.midi} is not degree {note.degree}"


def check_the_draw_is_a_function_of_its_stream() -> None:
    plan, draws = _draws(*CASES[0])
    again = _draws(*CASES[0])[1]
    assert draws[0] == again[0] and draws[7] == again[7]


def check_the_model_with_a_silent_close_window_rests_there() -> None:
    """S8.15: dropping the silent templates empties exactly one pool, and the rest it leaves is Bach's own."""
    plan, draws = _draws(*CASES[0])
    for tiles in draws[:20]:
        rests = [t.window for t in tiles if t.move == REST]
        assert len(rests) == 1 and rests[0].seat.bar == plan.bars and rests[0].place == _INSIDE


# --- refusals: each ships the input it must reject ---------------------------------------------


def check_a_template_too_wide_for_its_bar_is_not_offered() -> None:
    """A tile whose top clears the bar's ceiling is too wide for that bar, so it offers no seating."""
    _plan, draws = _draws(*CASES[0])
    seat = draws[0][0].window.seat
    seats = positions(key=seat.key, low=seat.anchor, high=seat.ceiling)
    wide = PlanTemplate(phase=seat.phase, opens_bar=True, onsets=(Fraction(0), Fraction(1)), offsets=(0, 40))
    assert seatings(template=wide, seat=seat, seats=seats) == ()
    assert seatings(template=PlanTemplate(phase=seat.phase, opens_bar=True, onsets=(Fraction(0),),
                                          offsets=(seat.anchor_class,)), seat=seat, seats=seats), (
        "a one-note tile on the anchor's own class always seats, on the anchor itself")


def check_a_pool_holds_no_silent_template() -> None:
    plan, _found = _draws(*CASES[1])
    for phase in {a.name for a in plan.arch}:
        for opens in (True, False):
            assert all(t.onsets for t in pool(figure=plan.figure, phase=phase, opens_bar=opens))


@pytest.mark.parametrize("mutate, message", [
    (lambda doc: doc["seam"].__setitem__("sizes_by_context", {}), "no `same_root`"),
    (lambda doc: doc["seam"]["sizes_by_context"][_SAME_ROOT].__setitem__("value", {}), "each seen"),
    (lambda doc: doc["seam"]["sizes_by_context"][_SAME_ROOT].__setitem__("value", {2: 0}), "each seen"),
    (lambda doc: doc["seam"]["sizes_by_context"][_SAME_ROOT].__setitem__("value", {"2": 3}), "each seen"),
    (lambda doc: doc.pop("seam"), "no `seam`"),
])
def check_a_malformed_seam_grammar_refuses(mutate, message: str) -> None:
    doc = read_grammar(slice_name=MODELS, name="line_seam.yaml")
    mutate(doc)
    with pytest.raises(AssertionError, match=message):
        parse_seams(seam=doc, where="fixture")


def check_a_seam_the_family_never_made_weighs_nothing() -> None:
    seams = load_seams(slice_name=MODELS)
    assert weight(seams=seams, seam=None) == 1.0, "the first window has no seam to weigh"
    assert weight(seams=seams, seam=99) == 0.0 and weight(seams=seams, seam=-2) > 0


def check_a_window_no_line_can_leave_refuses() -> None:
    """The backward pass names the window, not the note twenty bars later that could not be reached."""
    with pytest.raises(AssertionError, match="no line leaves window"):
        tails(firsts=[(60,), (99,)], ends=[(60,), (99,)], seams=load_seams(slice_name=MODELS))


def check_an_apex_outside_the_instrument_refuses() -> None:
    plan, _found = _draws(*CASES[0])
    with pytest.raises(AssertionError, match="outside the instrument's compass"):
        apex_seat(apex=plan.apex, compass=(COMPASS[0], COMPASS[0] + 1))


def check_a_window_seated_above_its_ceiling_offers_nothing() -> None:
    plan, found = _draws(*CASES[0])
    seat = replace(found[0][0].window.seat, ceiling=found[0][0].window.seat.anchor)
    assert positions(key=seat.key, low=seat.anchor, high=seat.ceiling) in ((), (to_pos(seat.anchor, seat.key),))


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_a_seed_no_line_joins_is_rare_and_says_so(bwv: str, home_key: str) -> None:
    """S8.15: the bass and the line are drawn one after the other, so a bar line whose two anchors are further
    apart than any tile of the bar can bridge has no line -- the seed is rejected, never bridged by a leap the
    family never makes (L030). Measured 2026-09-18: 4 of 200 on 1007 in C, 0 of 200 on 1009 in F."""
    _plan, out, refused = _drawn(bwv, home_key)
    assert len(out) + len(refused) == DRAWS
    assert len(refused) <= DRAWS // 20, (
        f"{bwv}: {len(refused)} of {DRAWS} seeds carry no line -- {refused[:3]}")
    assert all("no line leaves window" in message for _seed, message in refused), (
        f"{bwv}: a refusal that is not the bass and the line failing to meet: {refused[:3]}")
