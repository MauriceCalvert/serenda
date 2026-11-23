"""The HALF-BAR HARMONIC CLOCK (prelude break plan step B3, prelude_break_plan.md S5.3).

Falsifiable both ways, at every link the clock crosses:

  * the METRE -- a duple bar has a half, a triple bar has none, and the brief narrows `half_bar`
    to `bar` on a triple metre;
  * the mined TABLES -- loaded, pooled by class and direction, refused when malformed;
  * the GRID PASS -- a plain figuration bar MUST split at its half; a bar whose root falls a fifth
    into the next, an authored whole-bar function, a pedal bar and the last bar MUST hold; the second
    chord is never the bar's own root nor the next downbeat's; a triple-metre grid is refused;
  * the CONTEXT (B3 refit (g)) -- an admitted draw stands where it fell and an excluded one maps in
    proportion; a seam's second chord is a pivot and a pivotless seam holds; a second chord never
    repeats the bar before's;
  * the FIGURE -- a whole-bar window MUST tile exactly as the bar did (every bar-clock piece rides
    that path), and a window renders only the statements that START inside it;
  * the REFIT (B3 refit (e)) -- a cell's strands are its own implied voices; a window opening inside a
    statement re-fits that statement's literal tail strand by strand, its pulse onto the chord, inward
    at a tie, never out of the compass;
  * the SECOND VOICES -- a held support strikes a window's start even on a weak beat; the moving peer
    always attacks it, reads nothing outside it, and ranks it a line onset onto the new chord, never
    by a tritone (B3 refit (f));
  * the DRAW GATE -- a cell holding one note across the half cannot re-seat there;
  * the TRACE -- a split bar names both chords.
"""
import random
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from brief.brief_resolver_genre import resolved_harmonic_rhythm
from common.domain import GestureCell, HarmonicGrid, HarmonicSlot
from device_schedule.device_schedule_plan_tree_block import _chord_token
from planner.half_bar_clock import (
    ClockContext, drawn_admitted, half_bar_clock, load_clock_table, move_class,
)
from planner.harmonic_planner_clock import apply_half_bar_clock, proto_root_pc, second_degree
from planner.harmonic_planner_proto import Proto
from realizer.spun_cell import spin_bar_figure
from realizer.spun_dialogue import _window_onsets
from realizer.spun_peer import peer_onsets_in_bar
from realizer.spun_refit import _strand_shift, cell_strands, refit_tail, spanning_statement
from realizer.spun_request import PeerWindow, SpunWindow, window_strikes
from realizer.spun_rosalia import spin_bar_descend
from theory.cell_attack import attacks_at as _attacks_at
from register.skeleton import key_pos_midi
from theory.grid_harmony import triad_pcs
from theory.metre import has_half_bar
from tests.spun_window_fixture import a_spun_window, rank_peer

_S: Fraction = Fraction(1, 16)
# BWV 855's two-half 16th cell and BWV 846's half-bar cell, from the promoted prelude pool.
_CELL_855: GestureCell = GestureCell(
    intervals=(3, 1, 1, -1, 1, -1, -1, -4, 5, 1, 1, -1, 1, -1, -1), durations=(_S,) * 16)
_CELL_846: GestureCell = GestureCell(
    intervals=(2, 3, -5, 2, 3), durations=(_S,) * 5 + (3 * _S,))
# BWV 846's cell on a relief bar: every value doubled, so one statement fills the bar.
_CELL_846_RELIEF: GestureCell = GestureCell(
    intervals=(2, 3, -5, 2, 3), durations=(2 * _S,) * 5 + (6 * _S,))
# BWV 884's alternation: the axis a third above a line that wanders by step.
_CELL_884: GestureCell = GestureCell(
    intervals=(2, -3, 3, -2, 2, -4, 4, -3, 3, -2, 2), durations=(_S,) * 12)
# BWV 539's cell holds its first note across the half bar of 4/4.
_CELL_539: GestureCell = GestureCell(
    intervals=(0, -1, 1), durations=(Fraction(5, 8), Fraction(1, 8), Fraction(1, 8), Fraction(1, 8)))
_ANCHORS: list[int] = [30, 32, 34]
_TABLE_PATH: Path = (
    Path(__file__).resolve().parents[1] / "data" / "mined" / "_corpus" / "half_bar_clock.yaml")
# C major positions: 26 = A3, 28 = C4, 29 = D4, 30 = E4, 32 = G4, 33 = A4, 34 = B4, 35 = C5, 36 = D5.
_TRIAD: frozenset[int] = frozenset({0, 2, 4})
_A3: int = 26


def _proto(bar: int, degree: int, *, key: str = "C", **marks: object) -> Proto:
    base = Proto(start=Fraction(bar - 1), end=Fraction(bar), local_key=key, root_degree=degree,
                 force_dominant=False, secondary_target=None, numeral_override=None,
                 is_dominant_prep=False)
    return replace(base, **marks)


def _owner(bars: int, family: str = "spun_dialogue") -> dict:
    spec = type("Spec", (), {"figure_family": family})()
    return {b: ("figuration", spec) for b in range(1, bars + 1)}


def _clock(seed: int = 3) -> ClockContext:
    return ClockContext(table=load_clock_table(path=_TABLE_PATH), rng=random.Random(seed))


# --- the metre -------------------------------------------------------------------------------------

def check_a_duple_bar_has_a_half_and_a_triple_bar_has_none() -> None:
    for metre in ((4, 4), (2, 4), (2, 2), (6, 8), (12, 8)):
        assert has_half_bar(metre=metre), metre
    for metre in ((3, 4), (3, 8), (9, 8)):
        assert not has_half_bar(metre=metre), metre


def check_the_brief_narrows_half_bar_to_bar_on_a_triple_metre_only() -> None:
    assert resolved_harmonic_rhythm(declared="half_bar", metre=(3, 4)) == "bar"
    assert resolved_harmonic_rhythm(declared="half_bar", metre=(3, 8)) == "bar"
    assert resolved_harmonic_rhythm(declared="half_bar", metre=(4, 4)) == "half_bar"
    assert resolved_harmonic_rhythm(declared="half_bar", metre=(6, 8)) == "half_bar"
    assert resolved_harmonic_rhythm(declared="bar", metre=(4, 4)) == "bar"


# --- the mined tables ------------------------------------------------------------------------------

def check_move_class_reads_size_and_direction() -> None:
    assert move_class(fold=5) == "fourth_up"          # the root falling a fifth
    assert move_class(fold=-5) == "fourth_down"
    assert move_class(fold=2) == "step_up" and move_class(fold=-1) == "step_down"
    assert move_class(fold=-3) == "third_down" and move_class(fold=4) == "third_up"
    assert move_class(fold=6) == "tritone" and move_class(fold=0) == "same"
    with pytest.raises(AssertionError):
        move_class(fold=7)


def check_the_mined_tables_load_pooled_and_the_landing_favours_the_next_dominant() -> None:
    table = load_clock_table(path=_TABLE_PATH)
    vocabulary = {move_class(fold=f) for f in range(-5, 7)}
    assert set(table.within) <= vocabulary and set(table.landing) <= vocabulary
    assert "same" not in table.within, "a split bar CHANGES chord at its half"
    assert max(table.landing, key=table.landing.get) == "fourth_up", (
        "the corpus's second chord lands on the next downbeat most often a fifth above it")


def check_the_table_loader_refuses_a_missing_file_and_a_malformed_table(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="mine_half_bar_clock"):
        load_clock_table(path=tmp_path / "none.yaml")
    bad = tmp_path / "bad.yaml"
    bad.write_text("all:\n  within_bar: {up: 3}\n  landing: {5: 2}\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="not an int fold"):
        load_clock_table(path=bad)


def check_the_clock_context_exists_only_on_a_half_bar_piece() -> None:
    assert half_bar_clock(harmonic_rhythm="bar", seed=1, path=_TABLE_PATH) is None
    assert half_bar_clock(harmonic_rhythm="half_bar", seed=1, path=_TABLE_PATH) is not None
    with pytest.raises(AssertionError, match="realises harmonic_rhythm"):
        half_bar_clock(harmonic_rhythm="beat", seed=1, path=_TABLE_PATH)


# --- the grid pass ---------------------------------------------------------------------------------

def check_a_plain_bar_splits_at_its_half_and_a_falling_fifth_holds() -> None:
    # C major, 4/4: I -> IV falls a fifth (C->F, fold +5): HOLD. IV -> V steps: SPLIT.
    # V -> I falls a fifth: HOLD. The last bar has no next downbeat: HOLD.
    protos = [_proto(1, 1), _proto(2, 4), _proto(3, 5), _proto(4, 1)]
    out = apply_half_bar_clock(protos=protos, owner=_owner(4), metre=(4, 4), clock=_clock())
    assert [(p.start, p.end) for p in out] == [
        (0, 1), (1, Fraction(3, 2)), (Fraction(3, 2), 2), (2, 3), (3, 4)]
    first, second = out[1], out[2]
    assert first.root_degree == 4, "the bar's planned root keeps its first half"
    assert second.root_degree not in (4, 5), "the second chord is neither the bar's root nor the next"


def check_the_split_is_a_duple_midpoint_in_six_eight() -> None:
    bl: Fraction = Fraction(3, 4)
    protos = [replace(_proto(1, 2), start=Fraction(0), end=bl),
              replace(_proto(2, 3), start=bl, end=2 * bl)]
    out = apply_half_bar_clock(protos=protos, owner=_owner(2), metre=(6, 8), clock=_clock())
    assert (out[0].start, out[0].end, out[1].start) == (0, Fraction(3, 8), Fraction(3, 8))


def check_authored_whole_bar_functions_and_pedal_bars_hold() -> None:
    marks = ({"is_dominant_prep": True}, {"secondary_target": "G", "numeral_override": "V/V"},
             {"force_dominant": True}, {"picardy_third": True})
    for mark in marks:
        protos = [_proto(1, 2, **mark), _proto(2, 3)]
        out = apply_half_bar_clock(protos=protos, owner=_owner(2), metre=(4, 4), clock=_clock())
        assert len(out) == 2, f"a bar carrying {mark} must hold its authored chord"
    protos = [_proto(1, 2), _proto(2, 3)]
    assert len(apply_half_bar_clock(
        protos=protos, owner=_owner(2, family="pedal"), metre=(4, 4), clock=_clock())) == 2


def check_a_walked_bar_holds_and_throws_its_ticket() -> None:
    # IV -> V -> vi -> iii: no bar falls a fifth, so bars 1-3 split (bar 4 is the last). Walking bar 2 holds it
    # on one chord and leaves bar 1 untouched; its ticket is still thrown (the module docstring), so bar 3 draws
    # off the same point of the stream.
    protos = [_proto(1, 4), _proto(2, 5), _proto(3, 6), _proto(4, 3)]
    plain = apply_half_bar_clock(protos=protos, owner=_owner(4), metre=(4, 4), clock=_clock())
    walked = apply_half_bar_clock(protos=protos, owner=_owner(4), metre=(4, 4), clock=_clock(),
                                  walked=frozenset({2}))
    assert len(plain) == 7 and len(walked) == 6, "bar 2 splits unwalked and holds walked"
    assert [p for p in walked if p.start < 1] == [p for p in plain if p.start < 1], "bar 1 is untouched"
    assert [(p.start, p.end) for p in walked if 1 <= p.start < 2] == [(1, 2)], "the walked bar holds one chord"


def check_a_triple_metre_grid_is_refused() -> None:
    protos = [_proto(1, 2), _proto(2, 3)]
    with pytest.raises(AssertionError, match="no half beat"):
        apply_half_bar_clock(protos=protos, owner=_owner(2), metre=(3, 4), clock=_clock())


def check_the_second_chord_is_diatonic_never_x_nor_z_and_seeded() -> None:
    clock = _clock(seed=11)
    for x in range(1, 8):
        proto = _proto(1, x, key="Am")
        for z in range(1, 8):
            landing = _proto(2, z, key="Am")
            if proto_root_pc(proto=landing) == proto_root_pc(proto=proto):
                continue
            degree = second_degree(proto=proto, landing=landing, clock=clock)
            assert degree is not None and 1 <= degree <= 7 and degree not in (x, z), (x, z, degree)
    draws = [second_degree(proto=_proto(1, 1), landing=_proto(2, 5), clock=_clock(seed=5))
             for _ in range(3)]
    assert len(set(draws)) == 1, "one seed draws one second chord"


# --- the context (B3 refit (g)) --------------------------------------------------------------------

def check_an_admitted_draw_stands_and_an_excluded_one_maps_in_proportion() -> None:
    options = [(1, 10), (2, 20), (3, 30), (4, 40)]
    tickets = [(k + 0.5) / 1000 * 100 for k in range(1000)]
    for ticket in tickets:
        whole = drawn_admitted(options=options, admitted=frozenset({1, 2, 3, 4}), ticket=ticket)
        filtered = drawn_admitted(options=options, admitted=frozenset({1, 3, 4}), ticket=ticket)
        assert filtered != 2, "an excluded option is never drawn"
        if whole != 2:
            assert filtered == whole, "a draw the context admits stands exactly where it fell"
    counts = Counter(drawn_admitted(options=options, admitted=frozenset({1, 3, 4}), ticket=t)
                     for t in tickets)
    assert counts == {1: 125, 3: 375, 4: 500}, "a uniform ticket draws the filtered distribution"
    assert drawn_admitted(options=options, admitted=frozenset(), ticket=5.0) is None


def check_a_seam_second_chord_is_a_pivot_and_a_pivotless_seam_holds() -> None:
    # F major's V (C) into E-flat major's IV (A-flat): only G minor (ii) and B-flat (IV) lie inside
    # E-flat; A minor (iii), the chord that slid a semitone into A-flat, never may.
    e_flat: frozenset[int] = frozenset({3, 5, 7, 8, 10, 0, 2})
    drawn: set[int] = set()
    for seed in range(300):
        degree = second_degree(proto=_proto(1, 5, key="F"), landing=_proto(2, 4, key="D#"),
                               clock=_clock(seed=seed))
        assert degree is not None and triad_pcs(key="F", root_degree=degree) <= e_flat, degree
        drawn.add(degree)
    assert drawn == {2, 4}, f"both pivots are drawn and nothing else (drew {sorted(drawn)})"
    # C major's ii into F-sharp major: no C major triad lies inside F-sharp, so the bar holds.
    protos = [_proto(1, 2, key="C"), _proto(2, 1, key="F#")]
    assert len(apply_half_bar_clock(protos=protos, owner=_owner(2), metre=(4, 4), clock=_clock())) == 2


def check_a_second_chord_never_repeats_the_bar_before() -> None:
    # C -> Am -> F -> Dm: three splitting bars in a row (no root falls a fifth into the next).
    protos = [_proto(1, 1), _proto(2, 6), _proto(3, 4), _proto(4, 2)]
    unconstrained_repeats: int = 0
    for seed in range(200):
        out = apply_half_bar_clock(protos=protos, owner=_owner(4), metre=(4, 4), clock=_clock(seed=seed))
        seconds = [proto_root_pc(proto=p) for p in out if p.start != int(p.start)]
        assert len(seconds) == 3, [(p.start, p.end) for p in out]
        assert all(a != b for a, b in zip(seconds, seconds[1:])), (seed, seconds)
        clock = _clock(seed=seed)
        first = second_degree(proto=protos[0], landing=protos[1], clock=clock)
        free = second_degree(proto=protos[1], landing=protos[2], clock=clock)
        unconstrained_repeats += proto_root_pc(proto=replace(protos[0], root_degree=first)) == (
            proto_root_pc(proto=replace(protos[1], root_degree=free)))
    assert unconstrained_repeats > 0, "without the rule some seed repeats: the fixture must bind"


# --- the figure ------------------------------------------------------------------------------------

def _figure(cell: GestureCell, window: "tuple[Fraction, Fraction] | None", anchors=_ANCHORS):
    return spin_bar_figure(cell=cell, anchors=anchors, base_pos=30, bar_start=Fraction(0),
                           bar_end=Fraction(1), metre=(4, 4), pos_midi=key_pos_midi("C"),
                           snap_offsets=None, window=window)


def check_a_whole_bar_window_tiles_exactly_as_the_bar() -> None:
    for cell in (_CELL_855, _CELL_846, _CELL_539):
        assert _figure(cell, None) == _figure(cell, (Fraction(0), Fraction(1))), cell
        down = dict(cell=cell, start_anchor=31, bar_start=Fraction(0), bar_end=Fraction(1),
                    pos_midi=key_pos_midi("C"), up_reach=6, down_reach=6, inst_low=36, inst_high=96)
        assert spin_bar_descend(**down) == spin_bar_descend(**down, window=(Fraction(0), Fraction(1)))


def check_a_window_renders_only_the_statements_that_start_inside_it() -> None:
    whole = _figure(_CELL_855, None)
    assert _figure(_CELL_855, (Fraction(0), Fraction(1, 2))) == whole[:8], (
        "the first window is the bar's first half, untouched")
    assert _figure(_CELL_855, (Fraction(1, 2), Fraction(1)), anchors=[40, 42, 44]) == [], (
        "a whole-bar statement began before the half: its tail is the refit's, never re-opened here")
    down = dict(cell=_CELL_855, start_anchor=31, bar_start=Fraction(0), bar_end=Fraction(1),
                pos_midi=key_pos_midi("C"), up_reach=6, down_reach=6, inst_low=36, inst_high=96)
    assert spin_bar_descend(**down, window=(Fraction(1, 2), Fraction(1))) == []


def check_a_half_bar_cell_states_its_second_statement_on_its_own_chord() -> None:
    second = _figure(_CELL_846, (Fraction(1, 2), Fraction(1)), anchors=[40, 42, 44])
    assert second[0][0] == Fraction(1, 2)
    assert second[0][2] == key_pos_midi("C")(40), (
        "the statement opens on the second window's own opening anchor, not the bar's next rung")


# --- the refit (B3 refit (e)) ----------------------------------------------------------------------

def check_the_strands_are_the_cells_own_implied_voices() -> None:
    assert cell_strands(intervals=_CELL_855.intervals) == (
        (1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15), (0, 8)), "855: the upper line over its low note"
    assert cell_strands(intervals=_CELL_846.intervals) == ((2, 5), (0, 1, 3, 4)), "846: the top over the pair"
    evens, odds = tuple(range(0, 12, 2)), tuple(range(1, 12, 2))
    assert cell_strands(intervals=_CELL_884.intervals) == (odds, evens), "884: the axis over the line"
    assert cell_strands(intervals=tuple(-i for i in _CELL_884.intervals)) == (evens, odds), (
        "the inverted alternation: the line over the axis")
    scale = (2, -1, 2, -1, 2, -1, 2, -1, 3, -1, -1, -1, -1, -1, -1)
    assert cell_strands(intervals=scale) == (tuple(range(16)),), "877: one line"


def check_the_spanning_statement_is_found_only_inside_a_statement() -> None:
    assert spanning_statement(cell=_CELL_855, bar_start=Fraction(0), onset=Fraction(1, 2)) == 0
    assert spanning_statement(cell=_CELL_846_RELIEF, bar_start=Fraction(0), onset=Fraction(1, 2)) == 0
    assert spanning_statement(cell=_CELL_846, bar_start=Fraction(0), onset=Fraction(1, 2)) is None, (
        "a half-bar statement starts at the half: nothing to re-fit")
    assert spanning_statement(cell=_CELL_855, bar_start=Fraction(3), onset=Fraction(7, 2)) == 3


def _refit(cell: GestureCell, anchor: int, base: int, **extra) -> list:
    literal = spin_bar_figure(cell=cell, anchors=[anchor], base_pos=28, bar_start=Fraction(0),
                              bar_end=Fraction(1), metre=(4, 4), pos_midi=key_pos_midi("C"),
                              snap_offsets=None, window=None)
    tail = [n for n in literal if n[0] >= Fraction(1, 2)]
    kwargs = dict(literal=tail, cell=cell, stmt_start=Fraction(0), bar_start=Fraction(0),
                  base_pos=base, chord_offsets=_TRIAD, snap_offsets=None, metre=(4, 4),
                  pos_midi=key_pos_midi("C"), inst_low=36, inst_high=96)
    kwargs.update(extra)
    return tail, refit_tail(**kwargs)


def check_a_whole_bar_tail_refits_strand_by_strand_onto_the_new_chord() -> None:
    # BWV 855 opening on E4 over C, the chord moving to A minor at the half. The literal tail's low note
    # D4 is off A minor, and the build's re-seat (C4 then the cell's intervals) put the upper line's
    # pulse on B4; the refit lifts the low strand a step onto E4 (a tie, a lower strand, so up) and keeps
    # the upper line, whose pulse C5 already sounds the chord.
    tail, refit = _refit(_CELL_855, anchor=30, base=_A3)
    pos_midi = key_pos_midi("C")
    assert [m for _o, _d, m, _g in tail] == [62, 71, 72, 74, 72, 74, 72, 71]
    assert [m for _o, _d, m, _g in refit] == [64, 71, 72, 74, 72, 74, 72, 71]
    assert [n[0] for n in refit] == [n[0] for n in tail], "the rhythm is the statement's own"
    reseat = [pos_midi(p) for p in (28, 33, 34, 35, 34, 35, 34, 33)]
    assert reseat[2] % 12 not in {9, 0, 4} and refit[2][2] % 12 in {9, 0, 4}, (
        "the build's re-seat left the pulse off the chord; the refit puts it on")
    pulse = [m for o, _d, m, _g in refit if o % Fraction(1, 8) == 0]
    assert all(m % 12 in {9, 0, 4} for m in pulse), pulse


def check_a_relief_tail_refits_each_strand_and_keeps_a_common_tone() -> None:
    # BWV 846 on a relief bar, opening on F4 over D minor, moving to G major at the half: the tail A4 (the
    # pair) lifts to B4, the top D5 is a common tone and holds.
    tail, refit = _refit(_CELL_846_RELIEF, anchor=31, base=32)
    assert [m for _o, _d, m, _g in tail] == [69, 74]
    assert [m for _o, _d, m, _g in refit] == [71, 74]


def check_a_tied_strand_moves_inward_and_never_out_of_the_compass() -> None:
    pos_midi = key_pos_midi("C")
    common = dict(positions=[34], pulse=[34], base_pos=_A3, offsets=_TRIAD, pos_midi=pos_midi,
                  inst_low=36)
    assert _strand_shift(**common, top=True, inst_high=96) == -1, "the top strand resolves down: A4"
    assert _strand_shift(**common, top=False, inst_high=96) == 1, "a lower strand resolves up: C5"
    assert _strand_shift(**common, top=False, inst_high=72) == -1, (
        "C5 would need the raise's headroom above a C5 ceiling: not a candidate, so A4")


def check_a_strand_shift_checks_the_snapped_pitch_even_at_zero_shift() -> None:
    assert _strand_shift(
        positions=[34], pulse=[34], base_pos=34, offsets=frozenset({0, 6}),
        top=True, pos_midi=key_pos_midi("C"), inst_low=48, inst_high=72,
        snapped=lambda step: [36 if step == 0 else 34 + step],
    ) == -1


# --- the second voices -----------------------------------------------------------------------------

def _request(*, window: tuple[Fraction, Fraction], bar: tuple[Fraction, Fraction],
             metre: tuple[int, int], fig: list, peer: PeerWindow | None = None) -> SpunWindow:
    return a_spun_window(runner_notes=fig, bounds=window, bar_span=bar, metre=metre, peer=peer,
                         key=(1, 0 if window[0] == bar[0] else 1))


def check_a_held_support_strikes_a_window_start_even_on_a_weak_beat() -> None:
    whole = _request(window=(Fraction(0), Fraction(1)), bar=(Fraction(0), Fraction(1)),
                     metre=(4, 4), fig=[])
    assert window_strikes(whole) == [Fraction(0), Fraction(1, 2)]
    half_24 = _request(window=(Fraction(1, 4), Fraction(1, 2)), bar=(Fraction(0), Fraction(1, 2)),
                       metre=(2, 4), fig=[])
    assert window_strikes(half_24) == [Fraction(1, 4)], "beat 2 of 2/4 is weak, and still struck"


def check_the_peer_attacks_a_window_start_and_reads_nothing_outside_it() -> None:
    rates = tuple([0.5] * 16)
    pattern = tuple(range(16))
    fig = [(k * _S, _S, 60 + k, 1) for k in range(16)]
    drawn = PeerWindow(pattern=pattern, rates=rates, approach=None)
    whole = _request(window=(Fraction(0), Fraction(1)), bar=(Fraction(0), Fraction(1)),
                     metre=(4, 4), fig=fig, peer=drawn)
    assert _window_onsets(whole) == peer_onsets_in_bar(
        bar_start=Fraction(0), bar_end=Fraction(1), metre=(4, 4), fig_notes=fig,
        pattern=pattern, rates=rates)
    tail = [n for n in fig if n[0] >= Fraction(1, 2)]
    half = _request(window=(Fraction(1, 2), Fraction(1)), bar=(Fraction(0), Fraction(1)),
                    metre=(4, 4), fig=tail, peer=drawn)
    onsets = _window_onsets(half)
    assert onsets[0] == Fraction(1, 2) and all(Fraction(1, 2) <= o < 1 for o in onsets)


# The peer's lane bounds, now REQUIRED (S1.1a): the whole MIDI range, so `in_window` is the constant 0 the
# deleted window-None path gave -- every candidate lies inside the compass below, itself inside it.
_ANY_WINDOW: tuple[int, int] = (0, 127)


def _ranked(*, prev_pos: int, fig_midi: int, change_pcs: frozenset[int], states_root: bool) -> list[int]:
    # C major; the peer is the bass (the figure above it), seated on G2 (position 18).
    return rank_peer(
        fig_midi=fig_midi, clear_midi=fig_midi, base_pos=18, fig_is_upper=True, prev_pos=prev_pos,
        fig_dir=0, is_strong=True, states_root=states_root, inst_low=29, inst_high=89,
        pos_midi=key_pos_midi("C"), window=_ANY_WINDOW, change_pcs=change_pcs)


def check_a_change_onset_is_a_line_onset_never_a_tritone() -> None:
    g_major: frozenset[int] = frozenset({7, 11, 2})
    pos_midi = key_pos_midi("C")
    # From B2 under a D5 figure the downbeat's ranking takes F2 -- a tritone down, the imperfect
    # consonance nearest the seat. The change onset ranks the tritone out.
    as_downbeat = _ranked(prev_pos=20, fig_midi=74, change_pcs=frozenset(), states_root=True)
    assert abs(pos_midi(as_downbeat[0]) - pos_midi(20)) % 12 == 6, "the fixture must reach a tritone"
    as_change = _ranked(prev_pos=20, fig_midi=74, change_pcs=g_major, states_root=False)
    assert abs(pos_midi(as_change[0]) - pos_midi(20)) % 12 != 6, pos_midi(as_change[0])
    # From C3 under a D5 figure: B2, a chord tone a step below, over the downbeat's seat-nearest pick.
    step = _ranked(prev_pos=21, fig_midi=74, change_pcs=g_major, states_root=False)
    assert pos_midi(step[0]) == 47, pos_midi(step[0])
    assert pos_midi(_ranked(prev_pos=21, fig_midi=74, change_pcs=frozenset(), states_root=True)[0]) != 47


# --- the draw gate ---------------------------------------------------------------------------------

def check_a_cell_holding_across_the_half_cannot_reseat_there() -> None:
    assert _attacks_at(cell=_CELL_539, offset=Fraction(0))
    assert not _attacks_at(cell=_CELL_539, offset=Fraction(1, 2))
    assert _attacks_at(cell=_CELL_855, offset=Fraction(1, 2))
    assert _attacks_at(cell=_CELL_846, offset=Fraction(1, 2))


# --- the trace -------------------------------------------------------------------------------------

def _slot(start: Fraction, end: Fraction, root: int, function: str) -> HarmonicSlot:
    return HarmonicSlot(start=start, end=end, local_key="C", function=function, numeral="I",
                        root_pc=root, chord_pcs=frozenset({root, (root + 4) % 12, (root + 7) % 12}),
                        raised_natural_pcs=frozenset(), is_dominant_prep=False)


def check_the_trace_names_both_chords_of_a_split_bar_and_one_of_a_held_bar() -> None:
    grid = HarmonicGrid(slots=(
        _slot(Fraction(0), Fraction(1), 0, "T"),
        _slot(Fraction(1), Fraction(3, 2), 5, "PD"), _slot(Fraction(3, 2), Fraction(2), 7, "D")))
    assert _chord_token(harmonic_grid=grid, bar=1, bar_length=Fraction(1)) == "C:C T"
    assert _chord_token(harmonic_grid=grid, bar=2, bar_length=Fraction(1)) == "C:F PD | G D"
