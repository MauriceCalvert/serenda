# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units; an operation lays its values in GRID CELLS (SpinContext.unit each)

"""The CONTRACT every library spin operation keeps where it joins the line (subject_quality_first.md P5, amended by
addendum A3/A4, 2026-09-29): the operations' shared context, their entry draw and the seam predicate they are drawn
under -- never repaired (D008). An operation whose parameters fail `admissible` is redrawn by its caller; on
exhaustion the draft is refused.

`admissible(line_levels, cand_levels, ctx, restatement, leap_fill_seam)` holds when, on the line JOINED with the
candidate operation's levels:

- the operation's first note differs from the incoming note, and it contains no zero interval (R1 by construction:
  the only re-strike a library subject can carry is its head's own);
- no x, -x, x over the last three line notes plus the candidate (D006, gesture_legal's asymmetry rule);
- the SEAM into the operation's first note is CLEAN on the realised MIDI (theory.melodic_leap: a step, third,
  perfect fourth, perfect fifth, sixth or octave, never altered), with A3's two exceptions: an octave is refused
  at a RESTATEMENT entry (Bob: "falls off a ledge to start again lower"), and LEAP_FILL's seam-form leap may be
  a RISING seventh (Bach's own leap answered by steps; a falling one is Bob's "figures restarted by a drop of a
  seventh");
- no leading-note duty is broken (theory.leading_tone_duty), the duty open at the line's end CARRIED into the
  candidate, the head's interior exempt (`bound_from` = the head's length);
- the running realised ambitus stays within gesture_legal.AMBITUS_CAP_ST, and the running re-strike count within
  LIBRARY_LINE_RESTRIKE_MAX (counterpoint.line_restrikes, the one counter).

A seam INSIDE an operation -- a block seam of SEQ_NEW, its second block being a restatement entry
(spin_line.block_seams; FRAG is stated once and has none) -- is judged by `clean_seam` on the same
realisation. There is no compass pre-check: the whole-draft legality check refuses a compass fault (the probe's
"never binds" is refuted -- the confirming census refused 28% / 34% of 1-bar / 2-bar drafts on compass, the
yield still fine), so no MIDI literal lives here.

REALISATION. `realised` spells a line from the head's first note (level 0 = the opening degree) as
gesture_legal.realise does -- the minor leading-tone raise of theory.leading_tone on the diatonic scale of
theory.harmony_scale -- from no anchor octave, because only intervals and the span are read; the same
intervals as gesture_legal.realise, pinned within one run by tests/counterpoint/spin_seam_test.py (A007).
Realising the JOINED line matters: a minor degree 7 is raised unless the next note falls from it by a step.
"""
import random
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from counterpoint.gesture_legal import AMBITUS_CAP_ST
from counterpoint.gesture_spin import weighted_key
from counterpoint.line_restrikes import restrikes
from counterpoint.spin_table import SpinTable
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key
from theory.leading_tone import leading_tone_alterations
from theory.leading_tone_duty import duty_broken
from theory.melodic_leap import OCTAVE, SEVENTH, altered, clean

_DEGREES: int = 7
_MAJOR: str = "major"


@dataclass(frozen=True)
class SpinContext:
    """What every operation reads: the head (its levels from 0, its own note VALUES in whole notes, its class), the
    opening degree and home key it is spelled in, the frame's metre, the head length h, the spin table's view at
    h, and the grid unit the operation lays its values in."""
    head_levels: tuple[int, ...]
    head_values: tuple[Fraction, ...]
    head_class: str
    opening_degree: int
    home_key: str
    metre: tuple[int, int]
    h: int
    table: SpinTable
    unit: Fraction
    natural_minor: bool = False   # a minor line sounds the natural scale: no raise, no leading-note duty

    def __post_init__(self) -> None:
        assert self.h == len(self.head_levels) == len(self.head_values) and self.head_levels[0] == 0, (
            f"a head of {len(self.head_levels)} levels from {self.head_levels[:1]} and {len(self.head_values)} "
            f"values is not the h = {self.h} head from level 0 the spin table is read at")
        assert 1 <= self.opening_degree <= _DEGREES and self.unit > 0 and all(v > 0 for v in self.head_values), (
            f"opening degree {self.opening_degree}, unit {self.unit}, head values {self.head_values}: a degree is "
            f"1..7 and every value positive")


def line_degrees(*, levels: Sequence[int], opening_degree: int) -> list[int]:
    """The 1-based scale degree of each level (level 0 = the opening degree): a diatonic-degree wrap."""
    return [(opening_degree - 1 + level) % _DEGREES + 1 for level in levels]


def realised(*, levels: Sequence[int], ctx: SpinContext) -> tuple[list[int], list[int]]:
    """The line's MIDI (anchor-free: intervals and span only) and its per-note alteration, spelled whole."""
    degrees: list[int] = line_degrees(levels=levels, opening_degree=ctx.opening_degree)
    alteration: list[int] = leading_tone_alterations(degrees, list(levels), ctx.home_key, natural_minor=ctx.natural_minor)
    root_pc, mode = parse_key(ctx.home_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == _MAJOR else MINOR_SCALE_ST
    midi: list[int] = [diatonic_pos_to_midi(pos=ctx.opening_degree - 1 + level, root_pc=root_pc, scale=scale) + alt
                       for level, alt in zip(levels, alteration)]
    return midi, alteration


def _seam_ok(*, step: int, semitones: int, restatement: bool, leap_fill_seam: bool) -> bool:
    """A3 on one seam interval: clean, bar the restatement octave, plus LEAP_FILL's rising seventh."""
    if leap_fill_seam and step == SEVENTH:
        return not altered(levels=step, semitones=semitones)
    return clean(levels=step, semitones=semitones) and not (restatement and abs(step) == OCTAVE)


def clean_seam(*, levels: Sequence[int], at: int, ctx: SpinContext, restatement: bool,
               leap_fill_seam: bool) -> bool:
    """Whether the interval INTO note *at* of the line *levels* (from the head's first note) is a clean seam
    (A3) on the whole line's realisation."""
    assert 0 < at < len(levels) and not (restatement and leap_fill_seam), (
        f"seam at {at} of a {len(levels)}-note line, restatement {restatement}, leap_fill {leap_fill_seam}: a "
        f"seam lies inside the line, and a LEAP_FILL entry is no restatement")
    midi, _alteration = realised(levels=levels, ctx=ctx)
    return _seam_ok(step=levels[at] - levels[at - 1], semitones=midi[at] - midi[at - 1],
                    restatement=restatement, leap_fill_seam=leap_fill_seam)


def _oscillates(levels: Sequence[int]) -> bool:
    """D006: some x, -x, x run of intervals (gesture_legal's asymmetry rule)."""
    iv: list[int] = [b - a for a, b in zip(levels, levels[1:])]
    return any(iv[i] == iv[i + 2] == -iv[i + 1] and iv[i] != 0 for i in range(len(iv) - 2))


def admissible(*, line_levels: Sequence[int], cand_levels: Sequence[int], ctx: SpinContext, restatement: bool,
               leap_fill_seam: bool) -> bool:
    """Whether an operation of levels *cand_levels* may follow the line *line_levels* (from the head's first note):
    the module's seam predicate."""
    assert line_levels and cand_levels, "an operation joins a line: both have notes"
    joined: list[int] = [*line_levels, *cand_levels]
    seam: int = len(line_levels)
    assert not (restatement and leap_fill_seam), "a LEAP_FILL entry is no restatement"
    if any(b == a for a, b in zip(joined[seam - 1:], joined[seam:])) or _oscillates(joined[max(0, seam - 3):]):
        return False
    midi, alteration = realised(levels=joined, ctx=ctx)
    degrees: list[int] = line_degrees(levels=joined, opening_degree=ctx.opening_degree)
    return (_seam_ok(step=joined[seam] - joined[seam - 1], semitones=midi[seam] - midi[seam - 1],
                     restatement=restatement, leap_fill_seam=leap_fill_seam)
            and max(midi) - min(midi) <= AMBITUS_CAP_ST
            and restrikes(joined, alteration) <= LIBRARY_LINE_RESTRIKE_MAX
            and not duty_broken(levels=joined, degrees=degrees, key=ctx.home_key, bound_from=ctx.h, closed=False,
                                     natural_minor=ctx.natural_minor))


def draw_entry(*, operation: str, ctx: SpinContext, rng: random.Random) -> int:
    """An operation's ENTRY interval off the incoming note, drawn by Bach's count from the spin table at h with the
    unison removed (SpinTable.entries): an operation enters off the incoming note (R1)."""
    entries: dict[int, int] = ctx.table.entries(operation)
    assert sum(entries.values()) > 0, (
        f"the spin table offers {operation!r} no entry but the unison at h = {ctx.h}: it is not drawable there -- only a "
        f"SpinTable.drawable operation is a chain candidate")
    return weighted_key(entries, sorted(entries), rng)
