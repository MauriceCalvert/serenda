"""Falsifiable checks for the invariant-cell mine (analysis.device.extract_cell_vocab).

The mine exists because a prelude's IDENTITY is its cell rhythm + contour, and the
subject generator could state only one rhythm at prelude speed -- so every seed's prelude
was the same tune (operator ruling 2026-08-04). The properties that must hold are
therefore about WHAT COUNTS AS THE SAME CELL, and the fixture each one rejects is below.

The load-bearing one is `check_the_bucket_is_rhythm_and_contour_not_exact_intervals`: the
first draft keyed the bucket on exact diatonic intervals and admitted 0 of 96 preludes,
because Bach holds the figure's rhythm and shape while its intervals follow the chord.
That measurement is what this fixture encodes, so the mine cannot silently regress to it.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from analysis.device.cell_bar_shapes import MAJOR_STEPS, NoteRow, diatonic_level
from analysis.device.extract_cell_vocab import mine_cells

_Q = Fraction(1, 4)      # a crotchet, in whole-note units
_E = Fraction(1, 8)
_S = Fraction(1, 16)


def _meta(**over) -> dict:
    """A 4/4 C-major movement of 40 bars, all metadata present."""
    base = {"catalog_number": "846", "ordinal": 1, "title": "Prelude", "tonic_pc": 0,
            "mode": "major", "time_num": 4, "time_den": 4, "metre_changes": False,
            "total_bars": 40}
    base.update(over)
    return base


def _bar(bar: int, midis: list[int], durs: list[Fraction], *, actuator: int = 1,
         den: int = 4) -> list[NoteRow]:
    """One bar's notes, laid consecutively from the bar line by `durs`."""
    start = Fraction(bar - 1)                      # 4/4: one whole note per bar
    out: list[NoteRow] = []
    t = start
    for midi, d in zip(midis, durs):
        beat = float((t - start) / Fraction(1, den)) + 1.0
        out.append(NoteRow(actuator=actuator, bar=bar, beat=beat, offset=t, midi=midi))
        t = t + d
    return out


def _bar_at_slots(bar: int, slots: list[int], midis: list[int], *,
                  actuator: int = 1, den: int = 4) -> list[NoteRow]:
    """One bar's notes placed at explicit sixteenth SLOTS (1-based) from the bar line, so a
    fixture can leave a leading rest -- the shape `_bar` cannot express because it lays notes
    contiguously from beat one."""
    start = Fraction(bar - 1)                      # 4/4: one whole note per bar
    beat_len = Fraction(1, den)
    out: list[NoteRow] = []
    for slot, midi in zip(slots, midis):
        offset = start + Fraction(slot - 1, 16)
        beat = float((offset - start) / beat_len) + 1.0
        out.append(NoteRow(actuator=actuator, bar=bar, beat=beat, offset=offset, midi=midi))
    return out


def _rows(bars: list[list[NoteRow]]) -> dict[int, list[NoteRow]]:
    return {1: [n for b in bars for n in b]}


def _mine(bars: list[list[NoteRow]], **meta_over):
    return mine_cells(rows_by_movement=_rows(bars),
                      meta_by_movement={1: _meta(**meta_over)})


# --- what counts as the same cell ------------------------------------------------------

def check_the_bucket_is_rhythm_and_contour_not_exact_intervals() -> None:
    """The measured fact the mine is built on: a figure keeps its RHYTHM and its up/down
    SHAPE while its intervals follow the harmony, so those bars are one cell.

    REJECT fixture: eight bars alternating two chord-shapes, C-E-G (levels +2,+2) and
    D-F-A over a different chord (+2,+2 here, so the fixture uses a shape whose exact
    steps genuinely differ: +2,+2 against +1,+3). Keyed on exact intervals that is two
    buckets of four bars each, both under the eight-bar floor, and the mine admits
    NOTHING -- which is precisely what the first draft did to all 96 preludes.
    """
    bars = []
    for bar in range(1, 9):
        # same rhythm, same signs (up, up); the exact diatonic steps differ by bar parity
        midis = [60, 64, 67] if bar % 2 else [60, 62, 67]      # +2,+2 vs +1,+3
        bars.append(_bar(bar, midis, [_Q, _Q, Fraction(1, 2)]))
    vocab = _mine(bars)
    assert len(vocab.cells) == 1, (
        f"one movement states one invariant cell; got {len(vocab.cells)} and "
        f"excluded={vocab.excluded}")
    assert vocab.cells[0].bars == 8, (
        f"all eight bars belong to the one (rhythm, contour) bucket; got "
        f"{vocab.cells[0].bars}")


def check_the_emitted_shape_is_a_real_bar_not_an_average() -> None:
    """The bucket is rhythm+contour, but what is EMITTED must be a bar Bach actually
    wrote -- the modal exact interval sequence inside it. REJECT: averaging the two
    shapes above would emit (+1.5, +2.5), a figure no movement states."""
    bars = []
    for bar in range(1, 10):
        midis = [60, 64, 67] if bar <= 5 else [60, 62, 67]     # +2,+2 five times, +1,+3 four
        bars.append(_bar(bar, midis, [_Q, _Q, Fraction(1, 2)]))
    cell = _mine(bars).cells[0]
    assert cell.intervals == (2, 2), (
        f"the emitted shape is the MODAL real bar (+2,+2, stated 5 times), not an average "
        f"or the minority shape; got {cell.intervals}")


def check_a_sub_bar_statement_is_reduced_to_itself() -> None:
    """A bar stating one half-bar figure twice IS that half-bar figure -- the composer's
    tiling re-anchors each statement exactly as the source did. REJECT: emitting the whole
    bar would hand the spin a cell that states the figure twice per anchor, halving the
    rotation the source had."""
    bars = [_bar(bar, [60, 64, 67, 72, 60, 64, 67, 72], [_E] * 8) for bar in range(1, 9)]
    cell = _mine(bars).cells[0]
    assert cell.durations == (_E, _E, _E, _E), (
        f"the statement is the half-bar figure (4 quavers), got {cell.durations}")
    assert cell.intervals == (2, 2, 3), (
        f"the statement is C-E-G-C (+2, +2, +3); the seam interval joining the two "
        f"statements (-7) is NOT part of the cell. Got {cell.intervals}")


def check_a_voice_that_rests_at_the_bar_line_yields_a_bar_dividing_statement() -> None:
    """The leading rest is part of the cell's PERIOD, measured from the bar line -- not from
    the voice's first NOTE (#0311). BWV 846's soprano rests for the first two semiquavers of
    each half-bar and its figure enters on slot 3; the bass minim and inner dotted-crotchet
    hold beneath that rest. REJECT (the pre-fix mine): measured from the first onset the
    leading rest is dropped and the last statement comes up short by it, so the two half-bar
    groups differ in their final duration, no period is found, and a 12-note blob of span 7/8
    is emitted -- a statement that CANNOT divide the 4/4 bar and so is unreachable at any seed.

    Two half-bar statements per bar, each a C-E-G-C-E-G arpeggio entering on slot 3 (slots
    3-8 and 11-16), the two lowest slots of every half-bar left silent for the accompaniment.
    """
    slots = [3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15, 16]
    midis = [60, 64, 67, 60, 64, 67, 60, 64, 67, 60, 64, 67]      # C E G, twice per half-bar
    bars = [_bar_at_slots(bar, slots, midis) for bar in range(1, 11)]
    cell = _mine(bars).cells[0]
    span = sum(cell.durations, Fraction(0))
    assert span == Fraction(1, 2), (
        f"the reduced statement is the half-bar figure (span 1/2), the leading rest counted "
        f"into its last IOI; got span {span} from durations {cell.durations}")
    assert (Fraction(1) / span).denominator == 1, (
        f"the statement must DIVIDE the 4/4 bar so tiling states it whole; span {span} does "
        f"not -- this is exactly the 7/8 blob the pre-fix mine emitted for BWV 846")
    assert cell.durations == (_S, _S, _S, _S, _S, Fraction(3, 16)), (
        f"the six-note statement's last IOI is 3/16 -- one sounding sixteenth plus the next "
        f"statement's two-sixteenth leading rest; got {cell.durations}")
    assert cell.intervals == (2, 2, -4, 2, 2), (
        f"the emitted contour is C-E-G-C-E-G (+2,+2,-4,+2,+2); the -4 seam to the next "
        f"statement is NOT in the cell. Got {cell.intervals}")


# --- admission -------------------------------------------------------------------------

def check_a_through_composed_movement_contributes_nothing() -> None:
    """REJECT: a movement whose bars never repeat a cell has no invariant cell, and it must
    contribute NOTHING rather than its most-frequent accident. Seven distinct rhythms here,
    none reaching the eight-bar floor."""
    rhythms = [[_Q, _Q, Fraction(1, 2)], [_E, _E, Fraction(3, 4)], [_S, _S, Fraction(7, 8)],
               [Fraction(1, 2), _Q, _Q], [_Q, _E, Fraction(5, 8)], [_E, _Q, Fraction(5, 8)],
               [_S, _E, Fraction(13, 16)]]
    bars = [_bar(i + 1, [60, 64, 67], r) for i, r in enumerate(rhythms)]
    vocab = _mine(bars)
    assert vocab.cells == (), f"a through-composed movement states no cell; got {vocab.cells}"
    assert vocab.excluded.get("no invariant cell (through-composed)") == 1, (
        f"the exclusion must be COUNTED, not silent; got {vocab.excluded}")


def check_a_repeated_note_drone_is_not_a_cell() -> None:
    """The negative-musical fixture: a bar repeating one pitch is a drone, and no listener
    identifies a tune by it. REJECT: without the guard this movement mines a cell of all
    zero intervals, which the spin would tile into a stutter."""
    bars = [_bar(bar, [60, 60, 60, 60], [_Q] * 4) for bar in range(1, 13)]
    vocab = _mine(bars)
    assert vocab.cells == (), f"a drone is not an identity cell; got {vocab.cells}"
    assert vocab.excluded.get("no admissible figure bars") == 1, vocab.excluded


def check_an_off_grid_duration_is_refused() -> None:
    """REJECT: a triplet/ornament residue off the 1/32 composition grid. Admitting it would
    put a duration in the vocabulary that `score_source` then refuses at compose time --
    the failure must happen at the mine, where the fix is obvious."""
    third = Fraction(1, 3)
    bars = [_bar(bar, [60, 64, 67], [third, third, third]) for bar in range(1, 13)]
    vocab = _mine(bars)
    assert vocab.cells == (), f"an off-grid bar is not admissible; got {vocab.cells}"


def check_a_chord_bar_is_refused() -> None:
    """REJECT: simultaneous onsets are a chord, not a figure line -- a zero IOI would emit
    a zero duration the tiler divides by."""
    rows = [NoteRow(actuator=1, bar=b, beat=1.0, offset=Fraction(b - 1), midi=m)
            for b in range(1, 13) for m in (60, 64, 67)]
    vocab = mine_cells(rows_by_movement={1: rows}, meta_by_movement={1: _meta()})
    assert vocab.cells == (), f"a chord is not a figure statement; got {vocab.cells}"


def check_a_movement_with_no_stated_key_is_excluded_and_counted() -> None:
    """REJECT: no clean home key means no diatonic level space, so the contour cannot be
    read at all. Guessing one would invent the identity this mine exists to measure."""
    bars = [_bar(bar, [60, 64, 67], [_Q, _Q, Fraction(1, 2)]) for bar in range(1, 13)]
    vocab = _mine(bars, tonic_pc=None, mode=None)
    assert vocab.cells == ()
    assert vocab.excluded == {"corpus states no clean home key": 1}, vocab.excluded


def check_a_metre_change_excludes_the_movement() -> None:
    """REJECT: the bar length is the tiling unit, so a movement that changes metre has two
    of them and its 'cell per bar' is two different questions."""
    bars = [_bar(bar, [60, 64, 67], [_Q, _Q, Fraction(1, 2)]) for bar in range(1, 13)]
    vocab = _mine(bars, metre_changes=True)
    assert vocab.cells == ()
    assert vocab.excluded == {"metre changes mid-movement": 1}, vocab.excluded


def check_an_unknown_mode_is_rejected_loud() -> None:
    """REJECT: a mode with no scale here must THROW naming the fix, never silently take
    major -- the contour of every bar would be read against the wrong collection."""
    bars = [_bar(bar, [60, 64, 67], [_Q, _Q, Fraction(1, 2)]) for bar in range(1, 13)]
    with pytest.raises(AssertionError, match="unknown mode"):
        _mine(bars, mode="dorian")


# --- the level space --------------------------------------------------------------------

def check_diatonic_level_is_monotone_so_interval_signs_are_honest() -> None:
    """A chromatic note must FLOOR to the scale tone below rather than snap to the nearest,
    because a non-monotone snap reports a descent as a repeat. REJECT: G-F#-E in C reads
    (-1, -1) under the floor and (0, -1) under a nearest-snap -- and a zero step is exactly
    what `_interesting` rejects downstream, so the wrong reading silently loses the cell."""
    levels = [diatonic_level(m, 0, MAJOR_STEPS) for m in (67, 66, 64)]
    assert [b - a for a, b in zip(levels, levels[1:])] == [-1, -1], (
        f"a chromatic passing note must not flatten the contour; got levels {levels}")
    ladder = [diatonic_level(m, 0, MAJOR_STEPS) for m in range(48, 85)]
    assert all(b >= a for a, b in zip(ladder, ladder[1:])), (
        "the level space must be monotone in midi, or interval signs are not honest")


def check_the_tonic_sits_on_a_multiple_of_seven() -> None:
    """The level space is TONIC-ROOTED, which is what makes `anchor % 7 + 1` a scale
    degree. REJECT: a level space rooted on C would report degree 1 for E in E minor."""
    assert diatonic_level(64, 4, MAJOR_STEPS) % 7 == 0, "E is degree 1 in E major"
    assert diatonic_level(60, 0, MAJOR_STEPS) % 7 == 0, "C is degree 1 in C major"


def check_the_anchor_degrees_are_recorded_as_evidence() -> None:
    """The seat evidence is what a later spin-machinery change would consume; it must be
    per-degree counts, not a single winner. REJECT: recording only the modal degree would
    hide that BWV 846 anchors its cell on several."""
    bars = [_bar(bar, [60 if bar % 2 else 62, 64, 67], [_Q, _Q, Fraction(1, 2)])
            for bar in range(1, 11)]
    cell = _mine(bars).cells[0]
    assert set(cell.anchor_degrees) == {1, 2}, (
        f"both anchors the source used must be recorded; got {cell.anchor_degrees}")
    assert sum(cell.anchor_degrees.values()) == cell.bars
