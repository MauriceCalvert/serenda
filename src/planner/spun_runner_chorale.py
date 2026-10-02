"""CHORALE mode of the runner plan (docs/Tier3_Design/figure_memory.md S3.3, S12.3; A.0 R16, R17, R31, R34; stage M1c,
ported from attempt 1, design A2 S3 and S10): the arch's statements as voicings of one SHAPE
(`planner.spun_runner_shape`), voice-led as a close chorale.

- A window's first statement opens its strand on the seat plus the row's member exactly; a later one on a kept rung.
- Hard rules (`_admits`, plus `line_step`'s): the compass; R34's ornament LICENCE -- a stepped ornament on a non-chord
  tone of the window's chord, a leapt one on a chord tone, or off the chord a third or sixth (3, 4, 8 or 9 semitones)
  above the voicing's lowest strand, or at the interval class the home voicing gives it, or -- where the home puts it
  a diatonic step above or below its lowest strand -- the same diatonic step from the voicing's lowest strand, on the
  same side, at EITHER size (his ruling 2026-10-02, "give the bass more shapes"; Bach's leapt non-chord tones a step
  over their stream's low are m2 56 / M2 90 of 146, a step under its lowest chord tone m2 39 / M2 58 of 97,
  `output/nvoice_parts/m1c/chorale/leapt_over_low.out`); completeness (as many
  distinct members as the home's strands); doubling counted over the SOUNDING positions (the strands and every
  ornament on a chord tone: a member no oftener than the home sounds it, never a leading tone, an altered fifth or a
  seventh doubled); the tritone (none between strands where the home on that chord has none); the extreme toward the
  second voice within today's kept-rung envelope (a FILTER); no two CONSECUTIVE statements of a window on one voicing
  (R31); no hard loop.
- Cost: (VL, the LINE sum), lexicographic; VL is the strands' semitone motion from the part's previous voicing. A
  RE-ENTRY after a role swap (the part's previous runner bar not the bar before) is FREE (the fold's music M3): no VL
  term and no seam across the gap, its first voicing at shift 0.

Scope (R17): exactly what Q1's arches present -- whole-bar state windows, not elaborate, a one-member row, a triad;
each is asserted (L030). The tail, the march, relief and the half-bar clock are M1p's.
"""
from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from itertools import accumulate

from common.constants_figuration import DIATONIC_DEGREE_COUNT as _D
from common.constants_piece import PIECE_OCTAVE_SEMITONES as _PCS
from planner.figure_register_trajectory import BarSeat, admitted_shifts
from planner.spun_runner_geometry import RunnerWindow, rotation, seat
from planner.spun_runner_line import line_step
from planner.spun_runner_shape import STEP, TRIAD, Shape, shape, voicings
from planner.spun_runner_solve import Choice, Cost, choice, node_of, solve
from realizer.spun_cell import chord_snap_offsets, sounding_pc
from theory.chord_spelling import quality_tone_pcs
from theory.grid_harmony_spelling import leading_tone_pc

_TRITONE = 6
_CONSONANT: frozenset[int] = frozenset({3, 4, 8, 9})   # a third or a sixth above the lowest strand (R34)
_WINDOW_MEMORY: int = 1                 # R31: a statement may not restate the ONE before it in its window


def _admits(*, rw: RunnerWindow, sh: Shape, v: tuple[int, ...], base: int, notes: list[int], env: int) -> bool:
    """R34's licence, completeness, doubling, tritone and extreme rules over voicing *v* (its notes' positions)."""
    slot, midi = rw.windows[rw.w].slot, rw.frame.pos_midi
    pc = {x: sounding_pc(natural_midi=midi(base + x), slot=slot) for x in TRIAD}
    home_low = midi(base + sh.strands[0])

    def leapt_ok(q: int, r: int, off: int) -> bool:
        home_side = sh.strands[r] + off - sh.strands[0]
        return ((q - base) % _D in TRIAD or (midi(q) - midi(v[0])) % _PCS in _CONSONANT | {
            (midi(base + sh.strands[r] + off) - home_low) % _PCS} or (abs(home_side) == STEP and q - v[0] == home_side))
    licensed = all(leapt_ok(q, r, off) if lp else (q - base) % _D not in TRIAD
                   for q, (r, off), lp in zip(notes, sh.notes, sh.leapt) if off)
    held = Counter((p - base) % _D for p in v)
    sounding = Counter((p - base) % _D for p in set(v) | {q for q, (_r, off) in zip(notes, sh.notes)
                                                          if off and (q - base) % _D in TRIAD})
    home = Counter(h % _D for h in sh.strands)
    never = quality_tone_pcs(chord_pcs=slot.chord_pcs, root_pc=slot.root_pc) | {leading_tone_pc(slot=slot)}
    tritone = any((midi(b) - midi(a)) % _PCS == _TRITONE for i, a in enumerate(v) for b in v[i + 1:])
    home_tt = any((midi(base + b) - midi(base + a)) % _PCS == _TRITONE for i, a in enumerate(sh.strands)
                  for b in sh.strands[i + 1:])
    toward = [midi(q) for q in notes]
    return (licensed and len(held) >= len(home)
            and all(n <= max(home[x], 1) and (n == 1 or pc[x] not in never) for x, n in sounding.items())
            and (home_tt or not tritone)
            and (min(toward) >= env if rw.frame.texture.runner_above else max(toward) <= env))


def _statement(*, rw: RunnerWindow, m: int, sh: Shape, shift: int, s: int) -> list[Choice | None]:
    """Statement *s*'s voicings at *shift*: the first opens on the member exactly, a later one on each kept rung."""
    base, start = seat(rw, shift), rw.starts[s]
    rungs = sorted(rotation(rw, shift, m))
    tiling = [(o, min(o + d, rw.bar_end) - o) for o, d in zip(accumulate((start, *rw.cell.durations)),
                                                               rw.cell.durations) if o < rw.bar_end]
    steps = list(accumulate((0, *rw.cell.intervals)))[:len(tiling)]
    reach = [rw.frame.pos_midi(a + k) for a in rungs for k in steps]
    env, out = min(reach) if rw.frame.texture.runner_above else max(reach), []
    for v in (v for o in ((base + m,) if s == 0 else rungs) for v in voicings(sh, o, base)):
        notes = [v[r] + off for r, off in sh.notes[:len(tiling)]]
        if _admits(rw=rw, sh=sh, v=v, base=base, notes=notes, env=env):
            out.append(choice(rw=rw, head=s == 0, member=m, shift=shift, anchors=v, own=int(shift != 0 and s == 0),
                              pitches=tuple(rw.frame.pos_midi(p) for p in v), raw=tuple(
                                  (o, d, rw.frame.pos_midi(q), q % _D + 1) for (o, d), q in zip(tiling, notes))))
    return out


def chorale_nodes(*, rws: Sequence[RunnerWindow], row_of: Callable[[RunnerWindow], tuple[int, ...]],
                  seats: Mapping[int, BarSeat]) -> list[tuple[Choice, ...]]:
    """One part's CHORALE nodes in time order: one per statement of each (whole-bar) window."""
    nodes: list[tuple[Choice, ...]] = []
    for k, rw in enumerate(rws):
        spec, f, row = rw.frame.spec, rw.frame, row_of(rw)
        assert rw.whole and spec.spun_develop is None and not spec.elaborate and len(row) == 1 and chord_snap_offsets(
            slot=rw.windows[0].slot, base_pos=rw.base, pos_midi=f.pos_midi) == set(TRIAD), (
            f"runner v{rw.part} bar {rw.bar}: CHORALE plans whole-bar state windows of a non-elaborate span on a "
            f"one-member row over a triad (S3.3, R17); the tail, the march, relief, the half-bar clock and a "
            f"seventh's strands are M1p's")
        m, sh = row[0], shape(intervals=rw.cell.intervals, member=row[0])
        reentry = k > 0 and rw.bar - rws[k - 1].bar > 1
        shifts = [h for h in ((0,) if reentry else admitted_shifts(seat=seats[rw.bar]))
                  if seat(rw, h) + m in rotation(rw, h, m)]
        nodes.extend(node_of(rw=rw, s=s, found=[c for h in shifts for c in _statement(rw=rw, m=m, sh=sh, shift=h,
                                                                                         s=s)])
                     for s in range(len(rw.starts)))
    return nodes


def chorale_step(pp: Choice | None, p: Choice | None, c: Choice, *, metre: tuple[int, int]) -> Cost | str:
    """(VL, the LINE sum): the strands' semitone motion from the part's previous voicing; a re-entry is free. R31
    and the loop rule bind everywhere: the forced restatement (design A2 S9's yield) is refused by his ruling of
    2026-10-02 -- the widened licence gives the window its second voicing instead."""
    free = p is not None and c.bar - p.bar > 1
    got = line_step(pp, p, c, gap_seams=not free, metre=metre, memory=_WINDOW_MEMORY, free=frozenset())
    assert p is None or len(p.pitches) == len(c.pitches), f"runner bar {c.bar}: one part's voicings hold one K"
    return got if isinstance(got, str) else (0 if p is None or free else sum(
        abs(a - b) for a, b in zip(c.pitches, p.pitches)), got)


def plan_chorale(*, rws: Sequence[RunnerWindow], row_of: Callable[[RunnerWindow], tuple[int, ...]],
                 seats: Mapping[int, BarSeat], metre: tuple[int, int]) -> list[Choice]:
    return solve(nodes=chorale_nodes(rws=rws, row_of=row_of, seats=seats), part=rws[0].part,
                 step=lambda pp, p, c: chorale_step(pp, p, c, metre=metre))
