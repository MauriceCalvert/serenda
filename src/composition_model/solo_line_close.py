"""The piece's FINAL SONORITY: the one event the last bar is (S6a, `docs/Tier3_Design/cello_prelude.md` S16).

A solo prelude does not stop figurating and happen to be over. Its last bar is not a figure at all: both
models' own close rows read `figure_class: held, onsets: 1, multistops: 1, modal_ioi: null` -- ONE event,
a chord, on the downbeat. Two blind readers put its absence first on both error-clean pieces: *"the
closing gesture arrives on a semiquaver of the same length as every other note in the piece; no agogic
weight on the final"*, and *"the final tonic is a crotchet on beat 3, metrically weak and rhythmically
short, so the piece is truncated rather than concluded"*.

THE CHORD is the model's own, promoted at `close.final_chord` and read into `PlanClose.final_intervals`
long before this module existed. It is the same shape in all five preludes that write one: the tonic at
its lowest seat, then the fifth, the third an octave up, and the ROOT TWO OCTAVES ABOVE the bass --
1007 `[16, 24]` (it omits the fifth), 1008 `[7, 15, 24]`, 1009 / 1010 / 1011 `[7, 16, 24]`.

Each interval is SEATED ON THE BAR'S OWN CHORD rather than added as a semitone count, so a piece whose
mode differs from its model's ends on its own triad: the mined `16` is a major third plus an octave and
`15` its minor, and snapping to the chord the grid declares picks whichever this piece has. The snap is
provably unambiguous for a triad -- within a semitone of the target only one pitch class is a member.

ONE ONSET, every member the length of the bar. That is the mine's own reading (`onsets: 1`,
`modal_ioi: null`) and it is what the notation says. R3's "rolled" describes how a cellist SOUNDS it --
the curved bridge means the bow crosses the strings rather than holding four at once -- and that is the
performance's business, not the plan's: a staggered roll in the plan is a partial overlap, which
`theory.voice_line` refuses outright (D008), and it would invent a roll speed nothing measured. A
co-onset group of equal duration IS a chord to every line reader, and they read its lowest member as the
line -- so the piece's melodic last note is the tonic at its lowest seat, held for a whole bar.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import BassAnchor, HarmonicGrid, LineNote, ModelPlan
from composition_model.solo_line_bass import bar_chord
from composition_model.solo_line_tiles import degree
from theory.grid_harmony import slot_at
from theory.harmony_scale import parse_key

_SNAP = 1                  # semitones either side of a mined interval a chord member may sit
_PITCH_CLASSES = 12


def final_sonority(*, plan: ModelPlan, grid: HarmonicGrid, anchor: BassAnchor,
                   bar_length: Fraction) -> tuple[LineNote, ...]:
    """The last bar, as notes: the tonic at its lowest seat and the model's own chord above it, as ONE
    onset of a whole bar.

    `anchor` is the final bar's bass anchor, which S8.13 measured IS the tonic at its lowest seat in 3 of
    3 of the family, so the chord is built on the pitch the bass layer already planned rather than on one
    invented here."""
    assert plan.close.final_bar == plan.bars, (
        f"{plan.model}: the model's final chord is at bar {plan.close.final_bar} but the piece is "
        f"{plan.bars} bars; the stated close is the LAST bar or it is not the close")
    assert anchor.bar == plan.bars, f"the final sonority needs bar {plan.bars}'s anchor, got {anchor.bar}"
    start = (plan.bars - 1) * bar_length
    chord = bar_chord(grid=grid, onset=start)
    key = parse_key(slot_at(grid=grid, onset=start).local_key)
    pitches = (anchor.midi,) + tuple(_seated(target=anchor.midi + interval, chord=chord, plan=plan)
                                     for interval in plan.close.final_intervals)
    assert len(pitches) == len(set(pitches)), (
        f"{plan.model}: the final chord {pitches} sounds a pitch twice; its intervals "
        f"{plan.close.final_intervals} do not name distinct notes over MIDI {anchor.midi}")
    return tuple(LineNote(onset=start, duration=bar_length, midi=midi, degree=degree(midi, key))
                 for midi in pitches)


def _seated(*, target: int, chord: tuple[int, frozenset[int]], plan: ModelPlan) -> int:
    """The mined interval's pitch, seated on the bar's OWN chord: the one member within a semitone.

    A triad holds one third, so exactly one pitch class in `target-1 .. target+1` is a member and the
    mode of this piece decides whether the mined 16 comes out as a major third or as a minor 15."""
    _root, pcs = chord
    found = [midi for midi in range(target - _SNAP, target + _SNAP + 1)
             if midi % _PITCH_CLASSES in pcs]                # lawcheck: L028 pitch-class fold
    assert len(found) == 1, (
        f"{plan.model}: {len(found)} pitches of the final chord {sorted(pcs)} sit within {_SNAP} "
        f"semitone(s) of MIDI {target}; the close's sonority must name one member, not {found}")
    return found[0]
