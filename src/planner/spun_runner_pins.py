"""The bars where LINE admits SHIFT 0 ONLY (stage M1c, design A2 S3 R35 and S10's fold, builds M4 and M5): a bar
whose figure moved off its trajectory octave would leave a planned fact behind.

- every bar a COMMA touches (`comma` and `thinning`), from its approach P's bar to its own: BR.1b seats a comma's
  approach and landing on one seat (`phrase_breath_one_seat`), so a shifted bar there breaks it (F_14 b10>11, F_2
  b14>15);
- every bar of a DEVELOP span: its window is one node marching (the rosalia), and its tail reads the earlier window
  unshifted (`spun_bar._refitted_tail`): Eb_5 b18, F_6 b3, C_12 b12, C_17 b8;
- R35 widened: every bar of a SHADOW span (the parallel family: its octave shadow reads no lane, so a bar shift moves
  it unplanned, Eb_5 b18) and the bar before it, whose closing second-voice note seeds the shadow's `seam_shift`.
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction

from common.constants_breath import BREATH_TIER_PLAIN
from common.constants_figuration import FIGURE_FAMILY_PARALLEL
from common.domain import FigurationSpec
from common.domain_breath import PhraseBreath


def zero_shift_bars(*, figurations: Sequence[FigurationSpec], breaths: Sequence[PhraseBreath],
                    bar_length: Fraction) -> frozenset[int]:
    """The bars admitting shift 0 only (module docstring)."""
    commas = {bar for b in breaths if b.tier != BREATH_TIER_PLAIN
              for bar in range(int(b.approach // bar_length) + 1, b.bar + 1)}
    held = {bar for fg in figurations if fg.spun_develop is not None or fg.figure_family == FIGURE_FAMILY_PARALLEL
            for bar in range(fg.start_bar, fg.start_bar + fg.bars)}
    seeds = {fg.start_bar - 1 for fg in figurations if fg.figure_family == FIGURE_FAMILY_PARALLEL}
    return frozenset(commas | held | seeds)
