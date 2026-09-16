"""The HALF-BAR HARMONIC CLOCK (prelude break plan step B3, prelude_break_plan.md S5.3).

Falsifiable both ways, at every link the clock crosses:

  * the METRE -- a duple bar has a half, a triple bar has none, and the brief narrows `half_bar`
    to `bar` on a triple metre;
  * the mined TABLES -- loaded, pooled by class and direction, refused when malformed;
  * the GRID PASS -- a plain figuration bar MUST split at its half; a bar whose root falls a fifth
    into the next, an authored whole-bar function, a pedal bar and the last bar MUST hold; the second
    chord is never the bar's own root nor the next downbeat's; a triple-metre grid is refused;
  * the FIGURE -- a whole-bar window MUST tile exactly as the bar did (every bar-clock piece rides
    that path), and a second window MUST re-seat onto its own anchor;
  * the SECOND VOICES -- a held support strikes a window's start even on a weak beat, the moving
    peer always attacks it and reads nothing outside it;
  * the DRAW GATE -- a cell holding one note across the half cannot re-seat there;
  * the TRACE -- a split bar names both chords.
"""
import random
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from brief.brief_resolver_genre import resolved_harmonic_rhythm
from common.domain import GestureCell, HarmonicGrid, HarmonicSlot
from device_schedule.device_schedule_plan_tree_block import _chord_token
from planner.half_bar_clock import (
    ClockContext, half_bar_clock, load_clock_table, move_class,
)
from planner.harmonic_planner_clock import apply_half_bar_clock, proto_root_pc, second_degree
from planner.harmonic_planner_proto import Proto
from realizer.spun_cell import spin_bar_figure
from realizer.spun_dialogue import _window_onsets
from realizer.spun_peer import peer_onsets_in_bar
from realizer.spun_request import SecondVoiceRequest, window_strikes
from realizer.spun_rosalia import spin_bar_descend
from realizer.spun_seat import _attacks_at
from register.skeleton import key_pos_midi
from theory.metre import has_half_bar

_S: Fraction = Fraction(1, 16)
# BWV 855's two-half 16th cell and BWV 846's half-bar cell, from the promoted prelude pool.
_CELL_855: GestureCell = GestureCell(
    intervals=(3, 1, 1, -1, 1, -1, -1, -4, 5, 1, 1, -1, 1, -1, -1), durations=(_S,) * 16)
_CELL_846: GestureCell = GestureCell(
    intervals=(2, 3, -5, 2, 3), durations=(_S,) * 5 + (3 * _S,))
# BWV 539's cell holds its first note across the half bar of 4/4.
_CELL_539: GestureCell = GestureCell(
    intervals=(0, -1, 1), durations=(Fraction(5, 8), Fraction(1, 8), Fraction(1, 8), Fraction(1, 8)))
_ANCHORS: list[int] = [30, 32, 34]
_TABLE_PATH: Path = (
    Path(__file__).resolve().parents[1] / "data" / "mined" / "_corpus" / "half_bar_clock.yaml")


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


def check_a_triple_metre_grid_is_refused() -> None:
    protos = [_proto(1, 2), _proto(2, 3)]
    with pytest.raises(AssertionError, match="no half beat"):
        apply_half_bar_clock(protos=protos, owner=_owner(2), metre=(3, 4), clock=_clock())


def check_the_second_chord_is_diatonic_never_x_nor_z_and_seeded() -> None:
    clock = _clock(seed=11)
    for x in range(1, 8):
        proto = _proto(1, x, key="Am")
        for z in range(1, 8):
            landing = proto_root_pc(proto=_proto(2, z, key="Am"))
            if landing == proto_root_pc(proto=proto):
                continue
            degree = second_degree(proto=proto, landing_pc=landing, clock=clock)
            assert 1 <= degree <= 7 and degree not in (x, z), (x, z, degree)
    draws = [second_degree(proto=_proto(1, 1), landing_pc=7, clock=_clock(seed=5)) for _ in range(3)]
    assert len(set(draws)) == 1, "one seed draws one second chord"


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


def check_the_second_window_reseats_the_tail_of_a_whole_bar_cell() -> None:
    whole = _figure(_CELL_855, None)
    first = _figure(_CELL_855, (Fraction(0), Fraction(1, 2)))
    second = _figure(_CELL_855, (Fraction(1, 2), Fraction(1)), anchors=[40, 42, 44])
    assert first == whole[:8], "the first window is the bar's first half, untouched"
    assert [n[0] for n in second] == [n[0] for n in whole[8:]], "the rhythm runs on from the barline"
    pos_midi = key_pos_midi("C")
    expected: list[int] = [40]
    for step in _CELL_855.intervals[8:15]:
        expected.append(expected[-1] + step)
    assert [n[2] for n in second] == [pos_midi(p) for p in expected], (
        "the tail re-seats on the window's anchor and keeps the cell's own intervals")


def check_a_half_bar_cell_states_its_second_statement_on_its_own_chord() -> None:
    second = _figure(_CELL_846, (Fraction(1, 2), Fraction(1)), anchors=[40, 42, 44])
    assert second[0][0] == Fraction(1, 2)
    assert second[0][2] == key_pos_midi("C")(40), (
        "the statement opens on the second window's own opening anchor, not the bar's next rung")


# --- the second voices -----------------------------------------------------------------------------

def _request(*, window: tuple[Fraction, Fraction], bar: tuple[Fraction, Fraction],
             metre: tuple[int, int], fig: list) -> SecondVoiceRequest:
    return SecondVoiceRequest(
        fig_notes=fig, base_pos=24, fig_is_upper=True, bar_start=window[0], bar_end=window[1],
        bar_span=bar, metre=metre, inst_low=29, inst_high=89, prev_pos=None,
        pos_midi=key_pos_midi("C"), raised_pcs=frozenset(), quality_pcs=frozenset(),
        prev_fig=(), prev_sup=())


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
    whole = _request(window=(Fraction(0), Fraction(1)), bar=(Fraction(0), Fraction(1)),
                     metre=(4, 4), fig=fig)
    assert _window_onsets(req=whole, pattern=pattern, rates=rates) == peer_onsets_in_bar(
        bar_start=Fraction(0), bar_end=Fraction(1), metre=(4, 4), fig_notes=fig,
        pattern=pattern, rates=rates)
    tail = [n for n in fig if n[0] >= Fraction(1, 2)]
    half = _request(window=(Fraction(1, 2), Fraction(1)), bar=(Fraction(0), Fraction(1)),
                    metre=(4, 4), fig=tail)
    onsets = _window_onsets(req=half, pattern=pattern, rates=rates)
    assert onsets[0] == Fraction(1, 2) and all(Fraction(1, 2) <= o < 1 for o in onsets)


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
