"""The phrase breath's APPROACH, as the runner walks it (stage BR, the BR design's S4.2): the figure slowing into its
landing over [P, landing) -- or into the thinning comma's arrival.

- `approach_rhythm`: the SPAN's cell (never the bar's rhythm cell, which a relief bar has already augmented) augmented
  by `FIGURE_RELIEF_AUGMENT` while every augmented note stays UNDER a felt beat -- a note of a whole felt beat is a
  held note, not motion slowing; otherwise the cell's own rhythm (at slow tempi with a quaver figure it is already
  slower than his exemplar's approach). It is the breath's ONE approach rhythm (S5.2), whichever part carries it.
- `window_opening`: the window's own opening rule (`realizer.spun_bar.entry_opening`: the root for the foundation and
  the parallel family, else the third or the bar's planned voice-led entry member) -- read, never restated; the
  runner plan's windows and the approach share it.
- `approach_walk`: the cell in the approach rhythm tiled from P by today's tiler (`realizer.spun_cell.spin_bar_figure`
  with its limit at the landing or the arrival), each statement opening on the next rotation anchor at the window's
  planned seat and shift and walking the cell's intervals literally, today's strong-beat snap on an elaborate span,
  never the weave. At a comma an UPPER runner never opens on the held dominant root: the third, and where the
  compass keeps no third at the seat, the nearest kept anchors that are not the root.
- `avoid_root`: over a HELD root (the comma's dominant over P; the tonic after the thinning comma's arrival) the
  moving runner never sounds it -- each such note moves to the chord's third or fifth by the snap's own move (his
  exemplar's upper runs C B A F# over a held D): the parallel octave into the landing and the beat octave go at source.

`ApproachFrame` is one breath as the runner reads it: its runner part, the window P lies in and W, each at its bar's
planned shift (the voice-led entry's, else 0), the approach window's opening and the approach rhythm.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction

from common.constants_breath import BREATH_MEMBER_FIFTH, BREATH_MEMBER_ROOT, BREATH_MEMBER_THIRD
from common.constants_figuration import DIATONIC_DEGREE_COUNT, FIGURE_RELIEF_AUGMENT
from common.domain import GestureCell
from common.domain_breath import PhraseBreath
from common.domain_figure_entry import FigureEntry
from planner.phrase_breath_seat import Placed
from planner.spun_runner_geometry import RunnerWindow, rotation, seat
from realizer.spun_bar import entry_opening
from realizer.spun_cell import spin_bar_figure
from register.chord_snap import chord_snap_offsets, snap_to_chord_tone
from realizer.spun_weave import figure_position

# Where a note on a held root moves: the chord's third or fifth (the snap's own move).
_OFF_ROOT: frozenset[int] = frozenset({BREATH_MEMBER_THIRD, BREATH_MEMBER_FIFTH})


@dataclass(frozen=True)
class ApproachFrame:
    """One breath as its runner reads it: the window P lies in (*approach*) and W (*landing*), each at its bar's
    planned *shift*, the approach window's *opening* rule and the breath's approach *rhythm*."""
    breath: PhraseBreath
    part: int
    approach: RunnerWindow
    landing: RunnerWindow
    approach_shift: int
    landing_shift: int
    opening: int
    rhythm: tuple[Fraction, ...]


def approach_rhythm(*, cell: GestureCell, felt: Fraction) -> tuple[Fraction, ...]:
    """The span's *cell* slowed by the relief augmentation while every note stays under a felt beat, else its own."""
    slow = tuple(d * FIGURE_RELIEF_AUGMENT for d in cell.durations)
    return slow if max(slow) < felt else cell.durations


def window_opening(rw: RunnerWindow, entry: FigureEntry | None) -> int:
    """The member *rw*'s figure opens on: the window's own rule, with its bar's planned voice-led *entry* (or none)."""
    f = rw.frame
    return entry_opening(runner_is_foundation=f.runner_is_foundation, opens_on_root=f.opens_on_root,
                         member=None if entry is None else entry.member)


def approach_walk(*, frame: ApproachFrame, end: Fraction, comma: bool) -> list[Placed]:
    """The approach over [P, *end*) from the approach window's opening; at a *comma* (an upper runner over the held
    dominant root) never opening on the root."""
    rw, shift = frame.approach, frame.approach_shift
    member = BREATH_MEMBER_THIRD if comma and frame.opening == BREATH_MEMBER_ROOT else frame.opening
    anchors = rotation(rw, shift, member)
    walk = tiled(rw=rw, shift=shift, rhythm=frame.rhythm, anchors=anchors, start=frame.breath.approach, end=end)
    if not comma or (walk[0][2] - seat(rw, shift)) % DIATONIC_DEGREE_COUNT != BREATH_MEMBER_ROOT:
        return walk
    kept = [p for p in anchors if (p - seat(rw, shift)) % DIATONIC_DEGREE_COUNT != BREATH_MEMBER_ROOT]
    assert kept, (
        f"bar {frame.breath.bar}: the dominant's planned seat keeps only its root in compass, so an upper approach "
        f"over the held root has no other anchor to open on -- the comma cannot be built at this seat (BR S4.2)")
    return tiled(rw=rw, shift=shift, rhythm=frame.rhythm, anchors=kept, start=frame.breath.approach, end=end)


def tiled(*, rw: RunnerWindow, shift: int, rhythm: tuple[Fraction, ...], anchors: list[int], start: Fraction,
          end: Fraction) -> list[Placed]:
    """The span's cell in *rhythm* tiled over [*start*, *end*) from *anchors* at *rw*'s seat moved *shift* octaves:
    today's tiler and snap (`spin_bar_figure`), each note at its position in *rw*'s span coordinates."""
    f, base = rw.frame, seat(rw, shift)
    snap = chord_snap_offsets(slot=rw.windows[rw.w].slot, base_pos=base, pos_midi=f.pos_midi) if f.spec.elaborate \
        else None
    notes = spin_bar_figure(cell=replace(f.cell, durations=rhythm), anchors=anchors, base_pos=base, bar_start=start,
                            bar_end=end, metre=f.metre, pos_midi=f.pos_midi, snap_offsets=snap)
    assert notes, f"bar {rw.bar}: an approach over [{start}, {end}) holds no note -- P lies before the landing (S4.1)"
    return [(o, d, figure_position(midi=m, degree=g, pos_midi=f.pos_midi)) for o, d, m, g in notes]


def avoid_root(walk: list[Placed], *, rw: RunnerWindow, shift: int, keep_last: bool) -> list[Placed]:
    """*walk* with every note on *rw*'s chord root at its planned seat moved to the chord's third or fifth, but the
    last where *keep_last* (the clausula, fixed after)."""
    base, last = seat(rw, shift), len(walk) - 1 if keep_last else len(walk)
    return [(o, d, snap_to_chord_tone(pos=p, base_pos=base, offsets=_OFF_ROOT))
            if i != last and (p - base) % DIATONIC_DEGREE_COUNT == BREATH_MEMBER_ROOT else (o, d, p)
            for i, (o, d, p) in enumerate(walk)]
