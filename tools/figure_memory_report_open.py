"""figure_memory_report_open -- the dark reporter's OPENING columns (docs/Tier3_Design/figure_memory.md S7.4 items 2
and 3; A.0 R3, R28), read on the SOUNDING (spelled) `.note` at the statement starts the runner geometry names
(`figure_memory_report_runner.RunnerContext`), against each chord window's own root (`HarmonicSlot.root_pc`, the grid
the plan composed from):

  openings  A RUNNER OPENING is the first note of a window's first statement; a BARLINE OPENING that of a bar's first
            window. Each counted, with those on a diminished or augmented fifth over the window's root (6 or 8
            semitones above it, by pitch class); beside them a LATER statement's first note (every statement of a
            window after its first), counted the same way.
  perfects  the BARLINE PERFECTS: bars whose barline opening forms a P5 or a P8 (compound included: 7 or 0 semitones
            by pitch class) with the other part's lowest note ATTACKED on the downbeat (the `probe_bar_repeats`
            statistic-3 reading of a downbeat note); a bar where the other part attacks nothing there is not read.
            Measured part against part, so a runner BELOW its companion is read as truly as one above.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import Callable

from common.constants_piece import PIECE_OCTAVE_SEMITONES, PIECE_PERFECT_SEMITONE_CLASSES
from figure_memory_report_read import Composed
from figure_memory_report_runner import RunnerContext

# A diminished or augmented fifth over the root, as a pitch-class interval (A.0 R3): this module's one reading.
_ALTERED_FIFTHS: frozenset[int] = frozenset({6, 8})


def _struck(c: Composed, part: int, *, pick: Callable[[int, int], int]) -> dict[Fraction, int]:
    """The part's attacked pitch per onset, *pick* (max: its highest, min: its lowest) where it strikes two."""
    out: dict[Fraction, int] = {}
    for n in c.voices[part]:
        out[n.onset] = pick(n.pitch, out.get(n.onset, n.pitch))
    return out


def _altered(pitch: int, root_pc: int) -> bool:
    return (pitch - root_pc) % PIECE_OCTAVE_SEMITONES in _ALTERED_FIFTHS  # lawcheck: L028 a pitch-class interval


def openings(c: Composed, rc: RunnerContext) -> dict[str, object]:
    """Runner, barline and later-statement openings, each with its altered fifths, and the barline perfects."""
    tally, sites = Counter[str](), []
    for part, rws in rc.parts.items():
        mine, other = _struck(c, part, pick=max), [_struck(c, p, pick=min) for p in c.voices if p != part]
        for rw in (rw for rw in rws if rw.starts):
            missing = [t for t in rw.starts if t not in mine]
            assert not missing, f"{c.folder}: runner v{part} bar {rw.bar} sounds no note at its statement starts {missing}"
            heard = [_altered(mine[t], rw.windows[rw.w].slot.root_pc) for t in rw.starts]
            tally.update({"runner": 1, "runner_altered": heard[0], "later": len(heard) - 1,
                          "later_altered": sum(heard[1:])})
            sites.extend([f"v{part} bar {rw.bar} w{rw.w}"] if heard[0] else [])
            if rw.w != 0:
                continue
            assert rw.starts[0] == rw.bar_start, f"{c.folder}: bar {rw.bar}'s first statement starts off its barline"
            tally.update({"barline": 1, "barline_altered": heard[0]})
            low = [o[rw.bar_start] for o in other if rw.bar_start in o]
            tally.update({"perfect_read": bool(low), "perfect": bool(low) and abs(
                mine[rw.bar_start] - min(low)) % PIECE_OCTAVE_SEMITONES in PIECE_PERFECT_SEMITONE_CLASSES})
    keys = ("runner", "runner_altered", "barline", "barline_altered", "later", "later_altered", "perfect_read",
            "perfect")
    return {**{k: int(tally[k]) for k in keys}, "altered_sites": sites}
