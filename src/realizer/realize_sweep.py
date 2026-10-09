"""The SWEEP span realizer (docs/Tier3_Design/toccata.md S6c.3, S6d.3, S6d.6): the free line a capriccio opens on.

ONE line, never two notes at once, carried by both keyboard parts in turn across most of the keyboard, over the
span's HELD harmonies, landing a semitone from the next section's first support note. Every decision is the plan's
(`FigurationSpec.sweep`, drawn at plan time); this module is a pure function of it and the grid (A005).

- **The line** -- its contour, its runs and their anchors, every note's position -- is `realizer.sweep_line`'s.
- **Hands.** A run is played by one part. The line moves to the other part only at a run boundary, when the next run
  would leave the current part's compass and fits the other's; a run that fits neither is cut where it leaves, and
  the cut is a run boundary. The idle part rests (toccata.md S6c.4 Q6: a rest is no fault).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_sweep import SweepPlan
from emission.emit import RawVoices
from realizer.line_steps import sounding
from realizer.realize_ladder import degree_of_pos
from realizer.sweep_contour import keyboard
from realizer.sweep_line import run_lengths, sweep_positions
from register.skeleton import PosMidi, key_pos_midi
from theory.grid_harmony import slot_at
from theory.metre import bar_length, beat_length
from tracer import NULL_TRACER, Tracer


def _fits(pitches: list[int], compass: tuple[int, int]) -> bool:
    return all(compass[0] <= p <= compass[1] for p in pitches)


def assign_hands(*, pitches: list[int], runs: list[int], compasses: dict[int, tuple[int, int]],
                 first: int) -> list[int]:
    """The part of every note: a run stays on the part that plays it; the line moves to the other part only where
    the next run would leave the current part's compass and fits the other's. A run that fits neither is cut at its
    first note outside the current part, and the rest of it is a new run."""
    out: list[int] = []
    part: int = first
    i: int = 0
    for length in runs:
        run: list[int] = pitches[i:i + length]
        while run:
            if not _fits(run, compasses[part]):
                other: list[int] = [v for v in compasses if v != part and _fits(run, compasses[v])]
                if other:
                    part = other[0]
                else:
                    cut: int = next(j for j, p in enumerate(run) if not _fits([p], compasses[part]))
                    if cut == 0:
                        part = next(v for v in compasses if v != part and _fits([run[0]], compasses[v]))
                        continue
                    out.extend([part] * cut)
                    run = run[cut:]
                    continue
            out.extend([part] * len(run))
            run = []
        i += length
    return out


def realize_sweep(*, spec: FigurationSpec, grid: HarmonicGrid, scoring: Scoring, metre: tuple[int, int],
                  tracer: Tracer = NULL_TRACER) -> RawVoices:
    """Realize one sweep span: one line in the drawn currency over the span's bars, both parts in turn."""
    plan: SweepPlan | None = spec.sweep
    assert plan is not None, f"the sweep span at bar {spec.start_bar} carries no SweepPlan: the sectional plan stamps one"
    bl: Fraction = bar_length(metre=metre)
    start: Fraction = (spec.start_bar - 1) * bl
    notes: Fraction = spec.bars * bl / plan.draw.currency
    per_beat: Fraction = beat_length(metre=metre) / plan.draw.currency
    assert notes.denominator == 1 and per_beat.denominator == 1, (
        f"sweep {plan.draw.witness}: currency {plan.draw.currency} does not tile {spec.bars} bars of {metre} by beats")
    onsets: list[Fraction] = [start + i * plan.draw.currency for i in range(int(notes))]
    positions: list[int] = sweep_positions(spec=spec, grid=grid, onsets=onsets, per_beat=int(per_beat),
                                           scoring=scoring, tracer=tracer)
    pm: PosMidi = key_pos_midi(key=spec.from_key)
    pitches: list[int] = [sounding(pos=p, pm=pm, slot=slot_at(grid=grid, onset=o)) for p, o in zip(positions, onsets)]
    runs: list[int] = run_lengths(plan=plan, notes=len(onsets), per_beat=int(per_beat))
    compasses, _band = keyboard(scoring=scoring)
    first: int = min(compasses, key=lambda v: (not _fits(pitches[:runs[0]], compasses[v]),
                                               abs(sum(compasses[v]) / 2 - pitches[0])))
    hands: list[int] = assign_hands(pitches=pitches, runs=runs, compasses=compasses, first=first)
    raw: RawVoices = {voice: [] for voice in compasses}
    for onset, pos, pitch, part in zip(onsets, positions, pitches, hands):
        raw[part].append((onset, plan.draw.currency, pitch, degree_of_pos(pos=pos)))
    changes: int = sum(1 for a, b in zip(hands, hands[1:]) if a != b)
    tracer.trace_decision(
        f"L2v sweep bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} ({plan.draw.witness}, {plan.draw.family} "
        f"in {plan.draw.currency}): compass {min(pitches)}-{max(pitches)}, {len(runs)} runs, {changes} hand changes, "
        f"lands {pitches[-1]} -> {plan.target} ({plan.draw.landing} via {plan.draw.landing_witness})")
    return raw
