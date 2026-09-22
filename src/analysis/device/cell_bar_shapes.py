"""The BAR-CELL READ shared by the invariant-cell mine and the figure INVENTORY.

One movement's bars, reduced to their statement and bucketed by the identity a listener
segments on -- the (contour, rhythm) pair. `extract_cell_vocab` takes the modal bucket as
the movement's one invariant cell; `figure_inventory` takes the whole RANKING, so a
movement's SECOND figure can be read beside its first (#0508, operator 2026-09-22: *does
Bach's second figure in a prelude differ from his first in rhythm, in note count, or only
in contour?*).

It is its own module rather than four more functions in `extract_cell_vocab` for the reason
`analysis.io.paths` gives for the same split: that module is already 132 statements against
an M008 cap of 80, and a shared convention is not a good excuse to push a module further
past a law it already breaks. Everything here MOVED out of it unchanged -- the reduction,
the diatonic level space, the grid refusal, the bucket key -- so the mine's answer is the
same answer, and the inventory's rank 1 IS the committed cell rather than a second reading
of it.

WHAT THE BUCKET IS, and why it is not the exact intervals (measured before the mine was
written): keying a movement's recurring bar-cell on its exact diatonic intervals admits
NOTHING -- 0 of 96 preludes -- because Bach holds the cell's RHYTHM and CONTOUR while its
intervals follow the chord. BWV 846 bar 1 is G-C-E and bar 2 is A-D-F, the same figure over
different harmony. Keyed on (rhythm, contour SIGNS) the same movement reads 32 of its 35
bars.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

# A figure-bearing bar-group needs at least this many sounding notes: two notes carry one
# interval, which any accompaniment matches; three is the smallest spinnable shape.
MIN_CELL_NOTES: int = 3
# Mined IOIs must land on the legal note-carry grid (LEGAL_GRID is 1/32): a duration with a
# larger denominator is an unquantised triplet/ornament residue this vocabulary refuses.
GRID_DENOMINATOR: int = 32
# Sub-bar statement reduction: try the largest statement count first so the smallest
# repeating statement wins (a bar stating a quarter-bar figure four times is that figure).
STATEMENT_COUNTS: tuple[int, ...] = (4, 3, 2)

# The major/minor scale semitone sets, index = diatonic level within the octave.
MAJOR_STEPS: tuple[int, ...] = (0, 2, 4, 5, 7, 9, 11)
MINOR_STEPS: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 10)   # natural minor (L007)


@dataclass(frozen=True)
class NoteRow:
    """One non-junk note as the miner reads it: actuator + bar/beat + offset + pitch."""
    actuator: int
    bar: int
    beat: float
    offset: Fraction
    midi: int


def steps_of(mode: str) -> tuple[int, ...]:
    """The mode's scale-step semitone offsets. The corpus states only major and minor
    through `stated_key` (anything else -- 'C Dorian', 'A major / G major' -- is not one
    clean key and never reaches here), so an unknown mode is a divergence, not a case."""
    assert mode in ("major", "minor"), (
        f"unknown mode {mode!r}: analysis.io.corpus_key states only 'major' or 'minor'. "
        f"If the corpus gained a mode, this read needs its scale, not a default.")
    return MINOR_STEPS if mode == "minor" else MAJOR_STEPS


def diatonic_level(midi: int, tonic_pc: int, steps: tuple[int, ...]) -> int:
    """The note's diatonic LEVEL in a tonic-rooted level space: 7 levels per octave,
    level % 7 == 0 on the tonic. Chromatic notes FLOOR to the scale tone below (monotone
    in midi, so interval signs stay honest: G-F#-E in C reads -1, -1). Snapping keeps the
    STEP contour of a tonicised statement; it never invents a pitch downstream -- only
    this contour reading uses it."""
    n = midi - tonic_pc
    octave, r = divmod(n, 12)
    idx = max(i for i, s in enumerate(steps) if s <= r)
    return octave * 7 + idx


def bar_group_cell(
    notes: list[NoteRow], den: int, num: int, tonic_pc: int, steps: tuple[int, ...],
) -> "tuple[tuple[int, ...], tuple[Fraction, ...], int] | None":
    """One (actuator, bar) group -> (intervals, durations, anchor_level), or None when the
    group is not a clean monophonic figure statement (too few notes, a chord, an
    off-grid duration, or bar/beat arithmetic that disagrees between its notes)."""
    if len(notes) < MIN_CELL_NOTES:
        return None
    notes = sorted(notes, key=lambda n: n.offset)
    onsets = [n.offset for n in notes]
    if any(b - a <= 0 for a, b in zip(onsets, onsets[1:])):
        return None                               # a chord or zero IOI: not a figure line
    beat_len = Fraction(1, den)
    starts = {n.offset - Fraction(n.beat - 1).limit_denominator(GRID_DENOMINATOR) * beat_len
              for n in notes}
    if len(starts) != 1:
        return None                               # bar/beat arithmetic drifts: refuse
    bar_end = next(iter(starts)) + Fraction(num, den)
    if notes[-1].offset >= bar_end:
        return None
    # The statement's PERIOD is measured from the BAR LINE, never from the voice's first NOTE
    # (#0311). A figure whose voice rests at the bar line -- BWV 846's soprano enters on slot 3,
    # the bass minim and inner dotted-crotchet holding beneath it -- carries that rest as part of
    # its rhythm, not padding. So the final duration is whatever makes the bar cell span the WHOLE
    # bar: `Fraction(num, den) - onsets[-1] + onsets[0]` is the bar length minus the interior span
    # (the absolute bar offset cancels in `onsets[0] - onsets[-1]`). Equivalently the last note's
    # IOI wraps to the next statement's first onset, which by periodicity opens after the same
    # leading rest -- so the bar cell's k statements are identical and `reduce_statement` finds
    # the period. Measured to `bar_end` alone the leading rest was dropped and the final group came
    # up short by it, breaking the reduction -- the canonical C-major figure was emitted as a 7/8
    # blob no metre can tile.
    durations = ([b - a for a, b in zip(onsets, onsets[1:])]
                 + [Fraction(num, den) - onsets[-1] + onsets[0]])
    if any(d <= 0 or (GRID_DENOMINATOR % d.denominator) != 0 for d in durations):
        return None                               # off the 1/32 composition grid
    levels = [diatonic_level(n.midi, tonic_pc, steps) for n in notes]
    intervals = tuple(b - a for a, b in zip(levels, levels[1:]))
    return reduce_statement(intervals, tuple(durations)) + (levels[0],)


def reduce_statement(
    intervals: tuple[int, ...], durations: tuple[Fraction, ...],
) -> tuple[tuple[int, ...], tuple[Fraction, ...]]:
    """Reduce a bar to its repeating STATEMENT where one exists: k identical duration
    groups whose interior intervals agree (the SEAM interval joining statements is free --
    each statement re-anchors, exactly as the spin re-anchors). Largest k wins, so the
    smallest genuine statement is emitted; a bar with no sub-bar period IS the cell."""
    n = len(durations)
    for k in STATEMENT_COUNTS:
        if n % k or n // k < MIN_CELL_NOTES:
            continue
        m = n // k
        if any(durations[i] != durations[i % m] for i in range(n)):
            continue
        interior = [tuple(intervals[j * m: j * m + m - 1]) for j in range(k)]
        if any(g != interior[0] for g in interior[1:]):
            continue
        return interior[0], durations[:m]
    return intervals, durations


def bar_shapes(
    rows: list[NoteRow], *, num: int, den: int, tonic_pc: int, steps: tuple[int, ...],
) -> dict[tuple, dict]:
    """One movement's bars bucketed by SHAPE -- `{(signs, durations): slot}`.

    A slot is `{"bars": set of bar numbers, "anchors": degree -> count, "exact": exact
    interval tuple -> count}`. Bars that are not a clean monophonic statement, and
    repeated-note drones (nobody's identity cell), are dropped without a bucket."""
    groups: dict[tuple[int, int], list[NoteRow]] = {}
    for row in rows:
        groups.setdefault((row.actuator, row.bar), []).append(row)
    out: dict[tuple, dict] = {}
    for (_act, bar), notes in groups.items():
        got = bar_group_cell(notes, den, num, tonic_pc, steps)
        if got is None:
            continue
        intervals, durations, anchor = got
        if any(a == b == 0 for a, b in zip(intervals, intervals[1:])):
            continue                # a repeated-note drone is no one's identity cell
        signs = tuple((i > 0) - (i < 0) for i in intervals)
        slot = out.setdefault((signs, durations), {"bars": set(), "anchors": {}, "exact": {}})
        slot["bars"].add(bar)
        degree = anchor % 7 + 1
        slot["anchors"][degree] = slot["anchors"].get(degree, 0) + 1
        slot["exact"][intervals] = slot["exact"].get(intervals, 0) + 1
    return out


def movement_shapes(rows: list[NoteRow], meta: dict) -> "dict[tuple, dict] | str":
    """One movement's shape buckets, or the REASON it contributes none -- one gate, so the
    mine and the inventory admit the same movements and count the same exclusions.

    `meta` carries tonic_pc / mode / time_num / time_den / metre_changes; `tonic_pc` is None
    where the corpus states no clean home key. Nothing is defaulted: a movement the corpus
    cannot key, or whose metre moves under it, is refused by name and counted."""
    if meta["tonic_pc"] is None:
        return "corpus states no clean home key"
    if meta["time_num"] is None:
        return "no metre"
    if meta["metre_changes"]:
        return "metre changes mid-movement"
    return bar_shapes(rows, num=int(meta["time_num"]), den=int(meta["time_den"]),
                      tonic_pc=int(meta["tonic_pc"]),
                      steps=steps_of(str(meta["mode"]))) or "no admissible figure bars"
