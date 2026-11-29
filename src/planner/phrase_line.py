"""The phrase plan's LINE, P4 (scarlatti_phrase_design.md S2.4): each phrase's contour, and where the right hand
breaks into an arpeggio.

Measured (`tools/research/scarlatti_line_shape.py`, `tools/research/scarlatti_line_leaps.py`): Scarlatti's phrases peak EARLY (median
0.26 of the phrase, 56% in its first third) and range wider the longer they are (15 / 17 / 19 / 23 semitones for 1-4 /
5-8 / 9-16 / 17+ bars); his line reaches a chord tone by a leap 36% of the time whatever the harmony, a non-chord tone
16%, and a leap follows a leap 57% of the time against 26% after a step -- a broken chord persists. Our line peaked
mid-span from a per-piece arch and ran by step (leaps 15%).

So, on streams of their own (A005):

- CONTOUR: each figuration span (the music of a phrase, P1) draws its arch's peak position from the measured peak
  sample and its height from the measured range sample of its length, the arch rising to half that range in scale
  steps (the other half is the figure's own motion around its goals and the fall to the cadence);
- ARPEGGIOS: each FREE bar (a connective run, `planner.figure_plan`) arpeggiates -- chord tone to chord tone, skipping
  one, so the line moves by fourths and wider -- with the measured probability after an arpeggiated bar, else after a
  stepwise one; the surface (`surface.melody_fill`) reads the flag and draws nothing.
"""
from __future__ import annotations

import random
from dataclasses import replace
from fractions import Fraction

from common.domain import FigurationSpec, GaitVariant
from common.domain_figure_plan import FIGURE_FREE, FigurePlan
from planner.binary_phrases_load import PhraseTable, range_band

_ARPEGGIO_SALT: int = 961
_CONTOUR_SALT: int = 967
_SEMITONES_PER_OCTAVE: int = 12
_STEPS_PER_OCTAVE: int = 7
_PEAK_DENOMINATOR: int = 12     # a drawn peak position as a fraction of the span (a mechanism resolution)


def draw_arpeggios(*, plan: FigurePlan, table: PhraseTable, seed: int) -> FigurePlan:
    """*plan* with its FREE bars' arpeggio flags (module docstring); one draw per bar, used or not."""
    rng: random.Random = random.Random(seed + _ARPEGGIO_SALT)
    flags: list[bool] = []
    for role in plan.roles:
        u: float = rng.random()
        p: float = table.leap_after_leap if flags and flags[-1] else table.leap_after_step
        flags.append(role == FIGURE_FREE and u < p)
    return replace(plan, arpeggios=tuple(flags))


def span_variants(*, figurations: list[FigurationSpec], variant: GaitVariant, table: PhraseTable,
                  seed: int) -> list[GaitVariant]:
    """Each span's arch (module docstring): *variant* with its own peak position and height."""
    rng: random.Random = random.Random(seed + _CONTOUR_SALT)
    out: list[GaitVariant] = []
    for fg in figurations:
        peak: float = rng.choice(table.contour_peak)
        semitones: int = rng.choice(table.contour_range[range_band(bars=fg.bars)])
        steps: int = round(semitones * _STEPS_PER_OCTAVE / (2 * _SEMITONES_PER_OCTAVE))
        out.append(replace(variant, peak_fraction=Fraction(peak).limit_denominator(_PEAK_DENOMINATOR),
                           peak_steps=steps))
    return out
