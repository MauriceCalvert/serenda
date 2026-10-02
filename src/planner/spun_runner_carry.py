"""The CARRY of fill 1 (stage M1c; docs/Tier3_Design/figure_memory.md S3.2-S3.3, design A2 S2-S4, S10): every runner
statement of the piece chosen per part -- LINE (`planner.spun_runner_line_nodes.plan_line`) or CHORALE
(`planner.spun_runner_chorale.plan_chorale`), the preset's `figure_carry` -- before any window is built.

- The ROW a window's first statement opens on: the voice-led entry's members (`FIGURE_ENTRY_MEMBERS`) for an upper
  runner of a voice-led texture, else the window's own opening rule (`window_opening`).
- LINE reads the piece's b0 (`approved_line`, the voice-led rows) for R32, the breaths' free bars, the shift-0 bars
  (`planner.spun_runner_pins`) and each breath's P on the windows it touches (its runner part: the one holding the
  landing, as `phrase_breath_runner.approach_frame` finds it).
- BR reads the carry through one accessor (design A2 S4.1): `entries`, each bar's (member, shift) as the
  `FigureEntry` its approach frame already reads -- the first planned window's member and the bar's one shift.
- Every window a breath touches is PINNED to the approved choice -- b0's (member, shift) on a voice-led bar (R15:
  b0 equalled the deleted entry programme a0 on all 201 rows), else the window's opening rule at shift 0, and today's
  rotation -- and BR reads those entries there: the breath sounds as it did before the carry (the 2026-10-02 Q1 found
  a carried approach breaking BR's landing step on praeludium_G_8 b23). BR's builder as LINE's candidate filter
  (design A2 S10 build M4 (b)) was NOT built: it could move only the few statements before a P off the downbeat (43
  of 47 breaths put P on one), far under E011's 2%, and no listener named a fault there (M1c STATUS, 2026-10-02).
- The `rotation` carry plans nothing: every window keeps today's figure (the arch: Bob refused CHORALE there,
  `output/nvoice_parts/m1c/chorale/STOP.md`).
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction

from common.constants_texture import (
    FIGURE_CARRY_CHORALE, FIGURE_CARRY_LINE, FIGURE_CARRY_ROTATION, FIGURE_ENTRY_VOICE_LED,
)
from common.domain import FigurationSpec
from common.domain_breath import PhraseBreath
from common.domain_figure_entry import FIGURE_ENTRY_MEMBERS, FigureEntry
from common.domain_texture_preset import TexturePreset
from planner.figure_register_trajectory import BarSeat
from planner.phrase_breath_approach import window_opening
from planner.phrase_breath_runner import landing_window, touches
from planner.spun_runner_chorale import plan_chorale
from planner.spun_runner_entry import free_bars, voice_led_rows
from planner.spun_runner_geometry import RunnerWindow
from planner.spun_runner_line import approved_line
from planner.spun_runner_line_nodes import plan_line
from planner.spun_runner_pins import zero_shift_bars
from planner.spun_runner_solve import Choice


@dataclass(frozen=True)
class Carry:
    """The carried statements of every runner window, per part keyed (bar, w), in order; each bar's one shift; BR's
    accessor (`entries`, the bars a breath touches -- the only ones BR reads); and the preset's carry *mode*."""
    mode: str
    picks: Mapping[int, Mapping[tuple[int, int], tuple[Choice, ...]]]
    shifts: Mapping[int, int]
    entries: Mapping[int, FigureEntry]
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
    led = preset.figure_entry == FIGURE_ENTRY_VOICE_LED
    assert not led or preset.figure_carry == FIGURE_CARRY_LINE, (
        f"texture preset {preset.name!r}: a voice_led entry is LINE's b0, so `figure_entry: voice_led` needs "
        f"`figure_carry: line`, not {preset.figure_carry!r}")
    cuts = _cuts(breaths=breaths, parts=parts)
    touched = {part: frozenset(c) for part, c in cuts.items()}
    if preset.figure_carry == FIGURE_CARRY_ROTATION:
        return Carry(mode=preset.figure_carry, picks={part: {} for part in parts}, shifts={}, entries={},
                     touched=touched)
    free = free_bars(breaths=breaths, bar_length=bar_length)
    approved = approved_line(rows=voice_led_rows(parts) if led else [], row=FIGURE_ENTRY_MEMBERS, seats=seats,
                             metre=metre, free=free)
    today = {bar: FigureEntry(member=m, shift=h) for bar, (m, h) in approved.items()}

    def row_of(rw: RunnerWindow) -> tuple[int, ...]:
        return FIGURE_ENTRY_MEMBERS if led and rw.frame.texture.runner_above else (window_opening(rw, None),)
    zero = zero_shift_bars(figurations=figurations, breaths=breaths, bar_length=bar_length)
    picks: dict[int, dict[tuple[int, int], tuple[Choice, ...]]] = {}
    for part, rws in parts.items():
        chosen = plan_chorale(rws=rws, row_of=row_of, seats=seats, metre=metre) \
            if preset.figure_carry == FIGURE_CARRY_CHORALE else plan_line(
                rws=rws, row_of=row_of, seats=seats, zero=zero, metre=metre, free=free, approved=approved,
                cuts=cuts[part], pinned={(rw.bar, rw.w): (window_opening(rw, today.get(rw.bar)),
                                                         today[rw.bar].shift if rw.bar in today else 0)
                                         for rw in rws if (rw.bar, rw.w) in cuts[part]})
        by: dict[tuple[int, int], list[Choice]] = {}
        for c in chosen:
            by.setdefault((c.bar, c.w), []).append(c)
        picks[part] = {k: tuple(v) for k, v in by.items()}
    shifts = {k[0]: v[0].shift for windows in picks.values() for k, v in windows.items()}
    bars = {bar for t in touched.values() for bar, _w in t}
    return Carry(mode=preset.figure_carry, picks=picks, shifts=shifts, touched=touched,
                 entries={bar: e for bar, e in today.items() if bar in bars})
