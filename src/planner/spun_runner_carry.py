"""The CARRY of fill 1 (stage M1c; docs/Tier3_Design/figure_memory.md S3.2-S3.3, design A2 S2-S4, S10): every runner
statement of the piece chosen per part -- LINE (`planner.spun_runner_line_nodes.plan_line`), the preset's
`figure_carry` -- before any window is built.

- The ROW a window's first statement opens on: the window's own opening rule (`window_opening`).
- LINE reads the breaths' free bars, the shift-0 bars (`planner.spun_runner_pins`) and each breath's P on the windows
  it touches (its runner part: the one holding the landing, as `phrase_breath_runner.approach_frame` finds it).
- Every window a breath touches is PINNED to the window's opening rule at shift 0 and today's rotation, and the breath
  is built there (`phrase_breath_runner.approach_frame`): the breath sounds as it did before the carry. BR's builder as
  LINE's candidate filter (design A2 S10 build M4 (b)) was NOT built: it could move only the few statements before a P
  off the downbeat (43 of 47 breaths put P on one), far under E011's 2%, and no listener named a fault there (M1c
  STATUS, 2026-10-02).
- The `rotation` carry plans nothing: every window keeps today's figure (the arch: Bob refused CHORALE there,
  figure_memory.md A.0 R42; CHORALE was deleted when M1p closed, S3.6).

The voice-led entry (LINE's b0 over a texture's whole runner-above bars) was deleted with the praeludium, its one
texture (operator 2026-11-25).
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction

from common.constants_texture import FIGURE_CARRY_ROTATION
from common.domain import FigurationSpec
from common.domain_breath import PhraseBreath
from common.domain_texture_preset import TexturePreset
from planner.figure_register_trajectory import BarSeat
from planner.phrase_breath_approach import window_opening
from planner.phrase_breath_runner import landing_window, touches
from planner.spun_runner_entry import free_bars
from planner.spun_runner_geometry import RunnerWindow
from planner.spun_runner_line_nodes import plan_line
from planner.spun_runner_pins import zero_shift_bars
from planner.spun_runner_solve import Choice


@dataclass(frozen=True)
class Carry:
    """The carried statements of every runner window, per part keyed (bar, w), in order; each bar's one shift; and
    the preset's carry *mode*."""
    mode: str
    picks: Mapping[int, Mapping[tuple[int, int], tuple[Choice, ...]]]
    shifts: Mapping[int, int]
    touched: Mapping[int, frozenset[tuple[int, int]]]   # per part, the windows a breath of that part touches


def _cuts(*, breaths: Sequence[PhraseBreath],
          parts: Mapping[int, list[RunnerWindow]]) -> dict[int, dict[tuple[int, int], Fraction]]:
    """Per runner part, each window a breath of that part touches, keyed (bar, w), to the breath's P."""
    out: dict[int, dict[tuple[int, int], Fraction]] = {part: {} for part in parts}
    for b in breaths:
        part, _landing = landing_window(breath=b, parts=parts)
        out[part].update({(rw.bar, rw.w): b.approach for rw in parts[part] if touches(b, rw)})
    return out


def plan_carry(*, parts: Mapping[int, list[RunnerWindow]], figurations: Sequence[FigurationSpec],
               preset: TexturePreset, seats: Mapping[int, BarSeat], metre: tuple[int, int],
               breaths: Sequence[PhraseBreath], bar_length: Fraction) -> Carry:
    """Every part's carried statements (module docstring)."""
    cuts = _cuts(breaths=breaths, parts=parts)
    touched = {part: frozenset(c) for part, c in cuts.items()}
    if preset.figure_carry == FIGURE_CARRY_ROTATION:
        return Carry(mode=preset.figure_carry, picks={part: {} for part in parts}, shifts={}, touched=touched)
    free = free_bars(breaths=breaths, bar_length=bar_length)

    def row_of(rw: RunnerWindow) -> tuple[int, ...]:
        return (window_opening(rw),)
    zero = zero_shift_bars(figurations=figurations, breaths=breaths, bar_length=bar_length)
    picks: dict[int, dict[tuple[int, int], tuple[Choice, ...]]] = {}
    for part, rws in parts.items():
        chosen = plan_line(
            rws=rws, row_of=row_of, seats=seats, zero=zero, metre=metre, free=free, cuts=cuts[part],
            pinned={(rw.bar, rw.w): (window_opening(rw), 0) for rw in rws if (rw.bar, rw.w) in cuts[part]})
        by: dict[tuple[int, int], list[Choice]] = {}
        for c in chosen:
            by.setdefault((c.bar, c.w), []).append(c)
        picks[part] = {k: tuple(v) for k, v in by.items()}
    shifts = {k[0]: v[0].shift for windows in picks.values() for k, v in windows.items()}
    return Carry(mode=preset.figure_carry, picks=picks, shifts=shifts, touched=touched)
