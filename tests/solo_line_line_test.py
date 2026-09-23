"""The solo line's CELL layer (S4d, `docs/Tier3_Design/cello_prelude.md` sections 11-12, ruling R8).

SUPERSEDED AS THE FORM'S SURFACE by S4e (S21): the Form now WEAVES its surface -- the two strands placed
at their own slots, the harmony filling the rest (`tests/solo_line_weave_test.py`) -- and no longer draws
a cell and reads the strands off whatever it touched. These checks are kept because the cell grammar is
still promoted and still measured, and because S21.5 makes the family's shapes the GATE the woven surface
will be judged against; they exercise the cell modules directly, not the Form's output.

A cell per notated beat: an exact repeat of the cell before it, a re-fit of it -- that shape restated on
this chord -- or a NEW SHAPE from the FAMILY's pooled vocabulary, realised into pitches by the family's
own habits. Every draw keeps every rule: every note between its bar's two ANCHORS -- the bass it stands
on and the ROOF it reaches (S3e, section 13) -- every pitch natural in its bar's key, every bar sounding
BOTH of its anchors, and an exact repeat only inside a bar under one root.

THE GATE compares like with like. The realised cells must be the family's shapes and nothing else; the
realisation must obey the shape it drew, interval for interval; the moves drawn must sit inside the
HABIT the piece drew (its own prelude's counts, never the family mean -- the measurement says the exact
repeat is a habit of a piece, 0.02 / 0.06 / 0.26 across the three); and the share of notes that are
chord tones, per slot, must sit inside the family's own band. Every refusal ships the input it rejects.
"""
from __future__ import annotations

import functools
import random
from collections import Counter

import pytest

from common.domain_figure import FIGURE_CONTEXTS, FIGURE_MOVES, FIGURE_PLACES, LineNote
from composition_model.solo_line_bass import draw_bass
from composition_model.solo_line_bass_grammar import load_bass_grammar
from composition_model.solo_line_top import draw_top
from composition_model.solo_line_top_grammar import load_top_grammar
from composition_model.solo_line_cell_chain import backward
from composition_model.solo_line_close import final_sonority
from composition_model.solo_line_cell_grammar import draw_habit, load_cell_grammar
from composition_model.solo_line_cell_offer import offer
from composition_model.solo_line_cell_realise import realise
from composition_model.solo_line_cell_weights import BOTH, NEITHER, shape_matrices
from composition_model.solo_line_line import REST, draw_line, line_notes
from composition_model.solo_line_seam import load_seams
from composition_model.solo_line_shape import Shape, parse_shape
from composition_model.solo_line_tiles import degree, profile, to_pos
from composition_model.solo_line_clock import clock
from composition_model.solo_line_windows import apex_seat, grounds
from tests.solo_line_fixtures import CASES, COMPASS, DRAWS, MODELS, drawn_grid, plan_of, wilson
from theory.metre import bar_length, beat_length

_EXACT, _REFIT, _NEW = FIGURE_MOVES
_SAME_ROOT = FIGURE_CONTEXTS[0]
_INSIDE = FIGURE_PLACES[1]
_HABIT_DRAWS = 40          # the move-share gate runs every habit against every model, so it draws fewer


@functools.lru_cache(maxsize=None)
def _drawn(bwv: str, home_key: str, habit_name: str, draws: int):
    """`draws` lines of one model in one key on one figure habit, with the plan they were drawn on and
    the seeds that no line joins (two anchors further apart than any cell can bridge, L030).

    A line covers every bar of the piece but its LAST, exactly as the Form composes it: the final bar is
    the stated final sonority (S6a), not a drawn figure, and the chain ends by reaching for that chord's
    lowest note. The gate draws it the same way or it would not be comparing like with like."""
    plan = plan_of(bwv, home_key)
    seams, grammar = load_seams(slice_name=MODELS), load_cell_grammar(slice_name=MODELS)
    bass_grammar, top_grammar = load_bass_grammar(slice_name=MODELS), load_top_grammar(slice_name=MODELS)
    habit = next(h for h in grammar.habits if h.name == habit_name)
    out, refused = [], []
    for seed in range(draws):
        grid, rng = drawn_grid(plan, seed)
        bass = draw_bass(plan=plan, grid=grid, bar_length=bar_length(plan.metre), grammar=bass_grammar,
                         compass=COMPASS, rng=rng)
        close = final_sonority(plan=plan, grid=grid, anchor=bass[-1],
                               bar_length=bar_length(plan.metre))
        try:                                  # lawcheck: L001 a rejected seed is the result being measured
            drawn = clock(grounds=grounds(plan=plan, grid=grid, bass=bass[:-1],
                                          bar_length=bar_length(plan.metre)),
                          plan=plan, bass=bass[:-1],
                          per_bar=plan.figure.windows_per_bar(bar_length(plan.metre)), rng=rng)
            top = draw_top(plan=plan, grid=grid, bass=bass[:-1], bar_length=bar_length(plan.metre),
                           grammar=top_grammar, compass=COMPASS,
                           apex_midi=apex_seat(apex=plan.apex, grid=grid,
                                               bar_length=bar_length(plan.metre),
                                               band=top_grammar.band, compass=COMPASS), rng=rng)
            out.append(draw_line(plan=plan, grid=grid, bass=bass[:-1], top=top,
                                 bar_length=bar_length(plan.metre),
                                 cell=beat_length(plan.metre), seams=seams, grammar=grammar,
                                 habit=habit, drawn=drawn, rng=rng, onto=close[0].midi))
        except AssertionError as refusal:
            refused.append((seed, str(refusal)))
    return plan, tuple(out), tuple(refused)


def _tiles(draws) -> tuple:
    """The lines alone, where a check does not need the roofs they were drawn under."""
    return tuple(tiles for _top, tiles in draws)


def _habits() -> tuple[str, ...]:
    return tuple(h.name for h in load_cell_grammar(slice_name=MODELS).habits)


def _draws(bwv: str, home_key: str):
    """The lines drawn, and a REFUSAL where there are none.

    A gate handed an EMPTY draw set measures nothing and passes for it. Five of this file's checks did
    exactly that on the 1009 model, whose every seed is now refused: `for tiles in draws` never ran, so
    they were green over a population of zero. Three more read `draws[0]` or divided by its size and
    died of a ZeroDivisionError or an IndexError, which ships none of the input it rejects. A false
    green and a bare traceback are the same defect twice, so the population is asserted ONCE where it
    is built and every check that reads it inherits the refusal (#0492)."""
    plan, out, refused = _drawn(bwv, home_key, _habits()[0], DRAWS)
    assert out, (
        f"{bwv} in {home_key}: the cell path drew 0 of {DRAWS} seeds, so every check reading them "
        f"measures nothing -- {refused[0][1]}")
    return plan, out


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_every_draw_keeps_every_rule(bwv: str, home_key: str) -> None:
    plan, draws = _draws(bwv, home_key)
    per_bar = bar_length(plan.metre) / beat_length(plan.metre)
    for tiles in draws:
        # The apex is the piece's highest roof: every other window is held strictly below it.
        apex = max(tile.window.seat.roof for tile in tiles)
        assert len(tiles) == (plan.bars - 1) * per_bar, (
            "a cell per notated beat of every bar the line is DRAWN for -- the last bar is the stated "
            "final sonority (S6a), not a drawn figure")
        for tile in tiles:
            seat = tile.window.seat
            assert tile.move in FIGURE_MOVES + (REST,) and (tile.move == REST) == (not tile.pitches)
            assert all(seat.anchor <= midi <= seat.ceiling for midi in tile.pitches), (
                f"bar {seat.bar}: {tile.pitches} leaves [{seat.anchor}, {seat.ceiling}]")
            assert seat.bar not in plan.apex.bars or seat.roof == apex, "an apex bar's roof is the apex"
            assert all(to_pos(midi, seat.key) >= 0 for midi in tile.pitches), "every pitch natural in its key"
            assert len(tile.onsets) == len(tile.pitches) and all(
                0 <= onset < beat_length(plan.metre) for onset in tile.onsets), f"bar {seat.bar}: {tile.onsets}"


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_every_bar_sounds_the_bass_it_stands_on(bwv: str, home_key: str) -> None:
    """The anchor is the bar's plan (S3d), so the chain refuses a bar that never sounds it."""
    plan, draws = _draws(bwv, home_key)
    for tiles in draws:
        lowest: dict[int, list[int]] = {}
        for tile in (t for t in tiles if t.pitches):
            lowest.setdefault(tile.window.seat.bar, []).append(min(tile.pitches))
        assert len(lowest) == plan.bars - 1, (
            "every DRAWN bar sounds; the last bar is the stated final sonority, not a drawn figure")
        for bar, found in lowest.items():
            seat = next(t.window.seat for t in tiles if t.window.seat.bar == bar)
            assert min(found) == seat.anchor, f"bar {bar}: the line never sounds its anchor {seat.anchor}"


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_every_figure_window_reaches_the_roof_it_is_drawn_under(bwv: str, home_key: str) -> None:
    """THE S3e GATE, at S19's grain (sections 13, 19). The roof is the WINDOW's plan exactly as the bass is
    the bar's, so the chain refuses a window that never reaches it -- and that is the whole difference
    between a strand and a bound. Bounded by a constant apex, the composed top leapt 0.634 of the time
    against BWV 1007's 0.341 and moved four semitones at the median against his one: it was never aimed at
    anything. Aimed once a BAR it was aimed at a quarter of the rate its strand moves."""
    plan, draws = _draws(bwv, home_key)
    per_bar = plan.figure.windows_per_bar(bar_length(plan.metre))
    for tiles in draws:
        highest: dict[tuple[int, int], list[int]] = {}
        for tile in (t for t in tiles if t.pitches):
            highest.setdefault((tile.window.seat.bar, tile.window.figure), []).append(max(tile.pitches))
        assert len(highest) == (plan.bars - 1) * per_bar, (
            "every DRAWN window sounds; the last bar is the stated final sonority, which IS its own roof")
        for (bar, figure), found in highest.items():
            seat = next(t.window.seat for t in tiles
                        if (t.window.seat.bar, t.window.figure) == (bar, figure))
            assert max(found) == seat.ceiling, (
                f"bar {bar} window {figure}: the line never reaches its roof {seat.ceiling}")


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_a_repeat_never_crosses_a_bar_line_or_a_root_change(bwv: str, home_key: str) -> None:
    """Section 11.3, re-measured at this grain: 0 of 32 bar-line pairs, 0 of 25 over a held bass, 1 of
    133 where the bass moves -- and that one is a transposed restatement. A law, not a tendency."""
    _plan, draws = _draws(bwv, home_key)
    for tiles in draws:
        for tile in tiles:
            assert tile.move != _EXACT or (tile.window.place == _INSIDE
                                           and tile.window.context == _SAME_ROOT)
        # The law is about the OUTPUT, not the move label: the figure mine classes a pair an exact
        # repeat when the two cells share an exact id, so a re-fit or a new shape that realises the
        # cell before it note for note breaks the same law. Measured before the bar was built: 44 of
        # 25,800 pairs did exactly that (section 12.1).
        for before, tile in zip(tiles, tiles[1:]):
            assert not before.pitches or before.pitches != tile.pitches or (
                tile.window.place == _INSIDE and tile.window.context == _SAME_ROOT), (
                f"bar {tile.window.seat.bar}: a cell repeated note for note across a bar line or a "
                f"root change, drawn as {tile.move}")


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_every_cell_is_a_family_shape_realised_by_the_grammar(bwv: str, home_key: str) -> None:
    """RULING R8, as a check: a cell's shape is one the FAMILY wrote in that phase and bar position, and
    its notes obey that shape interval for interval. Nothing is copied -- the pitches are the grammar's."""
    _plan, draws = _draws(bwv, home_key)
    grammar = load_cell_grammar(slice_name=MODELS)
    for tiles in draws[:2]:
        for index, tile in enumerate(t for t in tiles if t.pitches):
            assert profile(tile.pitches) == tile.shape.profile, (
                f"bar {tile.window.seat.bar}: {tile.pitches} does not walk its shape {tile.shape.profile}")
            assert len(tile.pitches) == tile.shape.slots, "a cell sounds its shape's own notes"
        everywhere = {shape for pool in grammar.vocabulary.values() for shape, _count in pool}
        for tile in (t for t in tiles if t.pitches):
            assert tile.shape in everywhere, (
                f"bar {tile.window.seat.bar}: a cell whose shape the family never wrote -- R8 says every "
                f"shape is the family's, and only its PITCHES are this piece's")
        for index, tile in enumerate(tiles):
            # A fresh NEW SHAPE comes from THIS window's own pool. Two cells may restate an earlier
            # shape instead: a re-fit takes the cell before it and a return takes the cell TWO back, and
            # either may cross a bar line or a phase boundary, where the pools differ.
            earlier = {t.shape for t in tiles[max(0, index - 2):index]}
            assert tile.move != _NEW or tile.shape in earlier or tile.shape in [
                shape for shape, _count in grammar.pool(phase=tile.window.seat.phase,
                                                        place=tile.window.place)], (
                f"bar {tile.window.seat.bar}: a new shape off the family's own pool for its window")
        for before, tile in zip(tiles, tiles[1:]):
            assert tile.move not in (_EXACT, _REFIT) or tile.shape == before.shape, (
                f"bar {tile.window.seat.bar}: a {tile.move} that does not restate the cell before it")


@pytest.mark.parametrize("bwv, home_key", CASES)
@pytest.mark.parametrize("habit_name", _habits())
@pytest.mark.parametrize("context, place", [(c, p) for c in FIGURE_CONTEXTS for p in FIGURE_PLACES])
def check_the_moves_sit_inside_the_drawn_habits_bands(bwv: str, home_key: str, habit_name: str,
                                                      context: str, place: str) -> None:
    """THE S4d GATE: per cell, the moves drawn among the windows that offered exactly those moves,
    against the HABIT the piece drew. A cell no window reaches, or one offering a single move, has
    nothing to gate."""
    _plan, draws, _refused = _drawn(bwv, home_key, habit_name, _HABIT_DRAWS)
    habit = next(h for h in load_cell_grammar(slice_name=MODELS).habits if h.name == habit_name)
    counts = habit.moves[(context, place)]
    drawn: Counter = Counter()
    for tiles in draws:
        drawn.update((tile.offered, tile.move) for tile in tiles
                     if (tile.window.context, tile.window.place) == (context, place) and tile.move != REST)
    for offered in {o for o, _m in drawn}:
        live = [move for move in offered if counts[move] > 0]
        total = sum(counts[move] for move in live)
        seen = sum(drawn[offered, move] for move in live)
        if len(live) < 2 or seen < _HABIT_DRAWS:
            continue
        for move in live:
            low, high = wilson(counts[move], total)
            share = drawn[offered, move] / seen
            assert low <= share <= high, (
                f"{bwv} on {habit_name} {context}/{place} offering {offered}: {move} {share:.3f} outside "
                f"its habit's [{low:.3f}, {high:.3f}] over {seen} windows")


def _positions(tile) -> tuple[int, list[int]]:
    """A cell's notes as diatonic steps above its own chord root, and that root's own position."""
    seat = tile.window.seat
    root = to_pos(seat.anchor, seat.key) - seat.anchor_class
    return root, [(to_pos(midi, seat.key) - root) % 7 for midi in tile.pitches]  # lawcheck: L028 degree wrap


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_a_leap_lands_where_the_family_lands(bwv: str, home_key: str) -> None:
    """THE S4d GATE, the realisation. A LEAP is the one interval the draw really chooses -- a step token
    moves exactly one diatonic step in its own direction, so where it lands is settled by where it left
    -- and what the family does with a leap is land it on a chord tone: 0.83 down, 0.72 up. The realised
    share must sit inside that band, or the line is wandering where Bach is stating a broken chord."""
    _plan, draws = _draws(bwv, home_key)
    mined = load_cell_grammar(slice_name=MODELS).tables
    seen: Counter = Counter()
    tones: Counter = Counter()
    for tiles in draws:
        for tile in (t for t in tiles if t.pitches):
            _root, steps = _positions(tile)
            for token, step in zip(tile.shape.profile, steps[1:]):
                seen[token] += 1
                tones[token] += step in (0, 2, 4)
    for token in (-2, 2):
        share = tones[token] / seen[token]
        landed, intervals = mined.arrival_counts(token)
        low, high = wilson(landed, intervals)
        assert low <= share <= high, (
            f"{bwv}: a {token:+d} leap lands on a chord tone {share:.3f} of the time, outside the "
            f"family's [{low:.3f}, {high:.3f}] read off {intervals} of its own intervals")


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_a_cell_opens_where_the_family_opens(bwv: str, home_key: str) -> None:
    """THE S4d GATE, the opening: the diatonic step a cell's first note takes above its chord root,
    against the family's own table, on EVERY one of its seven steps.

    Read over the cells that do NOT sound the bar's anchor, and that split is the point rather than a
    convenience. Every bar must sound the anchor it stands on (S3d) and an anchor is a chord tone, so
    the cells carrying it are pulled toward the root by the PLAN and not by the figure -- measured, they
    open on it 0.42 of the time against the family's 0.27. Gating the two together would read that pull
    as a fault in the opening table; gating them apart tests both facts, and the second is asserted
    straight after."""
    _plan, draws = _draws(bwv, home_key)
    tables = load_cell_grammar(slice_name=MODELS).tables
    free: Counter = Counter()
    held: Counter = Counter()
    for tiles in draws:
        for tile in (t for t in tiles if t.pitches):
            _root, steps = _positions(tile)
            (held if tile.sounded != NEITHER else free)[steps[0]] += 1
    read = tables.slots[0][0]                  # the family's own count of cells, so the band is Bach's
    total = sum(free.values())
    for step in range(7):
        share = free[step] / total
        low, high = wilson(round(tables.opening[step] * read), read)
        assert low <= share <= high, (
            f"{bwv}: a cell that does not sound the anchor opens {step} steps above its root "
            f"{share:.3f} of the time, outside the family's [{low:.3f}, {high:.3f}]")
    assert held[0] / sum(held.values()) > tables.opening[0], (
        f"{bwv}: the cells that sound the bar's anchor do not open on the root more often than the "
        f"family does, so the anchor is being sounded by chance rather than by the plan")


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_the_notes_tile_the_piece_and_carry_their_degree(bwv: str, home_key: str) -> None:
    plan, draws = _draws(bwv, home_key)
    notes = line_notes(tiles=draws[0], window=beat_length(plan.metre))
    assert notes and all(isinstance(note, LineNote) for note in notes)
    assert [n.onset for n in notes] == sorted(n.onset for n in notes), "the line is in onset order"
    assert all(a.onset + a.duration <= b.onset for a, b in zip(notes, notes[1:])), "no note overlaps the next"
    assert notes[-1].onset + notes[-1].duration <= plan.bars * bar_length(plan.metre), "the line ends in the piece"
    for note in notes:
        bar = int(note.onset // bar_length(plan.metre)) + 1
        seat = next(t.window.seat for t in draws[0] if t.window.seat.bar == bar)
        assert note.degree == degree(note.midi, seat.key), f"bar {bar}: MIDI {note.midi} is not degree {note.degree}"


def check_the_draw_is_a_function_of_its_stream() -> None:
    _plan, draws = _draws(*CASES[0])
    again = _draws(*CASES[0])[1]
    assert draws[0] == again[0] and draws[7] == again[7]


def check_two_seeds_do_not_write_the_same_cells() -> None:
    """R8's point: the vocabulary is shapes, so two pieces on one model and key differ note for note."""
    _plan, draws = _draws(*CASES[0])
    first = tuple(t.pitches for t in draws[0])
    assert not any(tuple(t.pitches for t in other) == first for other in draws[1:6])


def check_a_habit_is_drawn_per_piece_and_holds() -> None:
    """The figure habit is one draw per composition, stable in its seed (section 12)."""
    grammar = load_cell_grammar(slice_name=MODELS)
    assert {draw_habit(grammar=grammar, seed=s).name for s in range(40)} == set(_habits()), (
        "every promoted habit must be reachable by some seed")
    assert all(draw_habit(grammar=grammar, seed=s).name == draw_habit(grammar=grammar, seed=s).name
               for s in range(10))


# --- refusals: each ships the input it must reject ---------------------------------------------


@pytest.mark.parametrize("bad, message", [("0.1.2.3", "onsets"), ("0.1.2.3|+2 +2", "intervals"),
                                          ("0.1.2.3|+2 +2 +9", "outside"), ("|+2", "onset")])
def check_a_shape_token_that_will_not_parse_refuses(bad: str, message: str) -> None:
    assert parse_shape("0.1.2.3|+2 +2 -2", "fixture").profile == (2, 2, -2)
    with pytest.raises(AssertionError, match=message):
        parse_shape(bad, "fixture")


def check_a_shape_no_register_admits_weighs_nothing() -> None:
    """A cell whose contour cannot fit between the bar's anchor and its ceiling offers no realisation."""
    tables = load_cell_grammar(slice_name=MODELS).tables
    wide = parse_shape("0.1|+2", "fixture")
    assert sum(m.sum() for m in shape_matrices(tables, wide, 8, 0)) == pytest.approx(1.0), (
        "a shape that fits is normalised to one, over all four masks")
    assert sum(m.sum() for m in shape_matrices(tables, wide, 0, 0)) == 0.0, (
        "a bar of one seat admits no leap at all")


def check_a_realisation_must_walk_its_own_shape() -> None:
    """The realiser is asked for a cell between two seats; every note it writes obeys the shape."""
    grammar = load_cell_grammar(slice_name=MODELS)
    found = realise(tables=grammar.tables, shape=parse_shape("0.1.2.3|-1 -1 -1", "fixture"), height=8,
                    root_offset=0, first=6, last=3, mask=NEITHER, rng=random.Random(0))
    assert found == (6, 5, 4, 3), f"a falling scale of three steps from 6 must land on 3, got {found}"


def check_a_chain_with_no_window_refuses() -> None:
    """The backward pass names what it cannot do rather than returning an empty line."""
    _plan, draws = _draws(*CASES[0])
    grammar, seams = load_cell_grammar(slice_name=MODELS), load_seams(slice_name=MODELS)
    found = tuple(offer(window=t.window, grammar=grammar) for t in draws[0][:2])
    onto = found[0].seats[0]
    assert len(backward(offers=found, seams=seams, onto=onto)) == 2, "two real windows join"
    with pytest.raises(AssertionError, match="at least one window"):
        backward(offers=(), seams=seams, onto=onto)


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_a_seed_no_line_joins_is_rare_and_says_so(bwv: str, home_key: str) -> None:
    """The bass and the line are drawn one after the other, so a bar line whose two anchors are further
    apart than any cell of the bar can bridge has no line -- the seed is rejected, never bridged by a
    leap the family never makes (L030)."""
    _plan, out, refused = _drawn(bwv, home_key, _habits()[0], DRAWS)
    assert len(out) + len(refused) == DRAWS
    assert len(refused) <= DRAWS // 20, (
        f"{bwv}: {len(refused)} of {DRAWS} seeds carry no line -- {refused[:3]}")
