"""The voice-led figure ENTRY's facts that fill 1's carry reads (docs/Tier3_Design/praeludium_figure_entry.md,
figure_memory.md S3.2): whether a texture plans its upper runner's entries voice-led, which windows are its ROWS, and
which bars a phrase breath FREES.

The entry PROGRAMME itself is LINE's layer b0 (`planner.spun_runner_line.approved_line`, R15): it replaced the
approved programme a0 (`planner.figure_entry_plan`, deleted at M1c after b0 equalled it on all 201 rows,
`output/nvoice_parts/m1c/gate/b0_equals_a0.out`), and the carry (`planner.spun_runner_carry`) runs it.

- A voice-led texture's preset declares `figure_entry: voice_led` (`leaping_bass_2v`): each whole runner-above bar is
  a ROW, its member and octave chosen by b0; a figure below and a bar the harmony splits keep the rotation's entry.
- Across a PHRASE BREATH (stage BR, the BR design's S4.4) every bar whose downbeat lies in the breath's (P, barline] is
  a FREE entry: LINE prices none of those barlines, neither the one into a landing bar (its approach and landing no
  longer sound the raw figures the price reads) nor the one after the release.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from fractions import Fraction

from common.constants_figuration import FIGURE_FAMILY_PARALLEL
from common.constants_texture import FIGURE_ENTRY_VOICE_LED
from common.domain_breath import PhraseBreath
from planner.spun_runner_geometry import RunnerWindow
from planner.texture_preset_load import load_texture_preset


def texture_is_voice_led(*, texture: str) -> bool:
    """Whether the brief's *texture* plans its runner's entries voice-led (`leaping_bass_2v`): each whole runner-above
    bar's member and octave chosen in fill 1 (LINE's b0), after the breath plan."""
    return load_texture_preset(name=texture).figure_entry == FIGURE_ENTRY_VOICE_LED


def free_bars(*, breaths: Sequence[PhraseBreath], bar_length: Fraction) -> frozenset[int]:
    """The bars whose downbeat lies in a breath's (P, barline] (the BR design's S4.4, critique 2 build m1): RA's
    entry-after-breath licence, "a resting hand repositions free" -- the approach and the landing no longer sound the
    raw figures the barline's price reads, and the bar after the release follows a silence."""
    return frozenset(bar for b in breaths for bar in range(int(b.approach // bar_length) + 2,
                                                           int(b.barline // bar_length) + 2)
                     if b.approach < (bar - 1) * bar_length <= b.barline)


def voice_led_rows(parts: Mapping[int, list[RunnerWindow]]) -> list[RunnerWindow]:
    """The piece's ROWS in bar order: every whole bar whose runner sounds above its second voice, any part."""
    return sorted((rw for rws in parts.values() for rw in rws if _voice_led(rw)), key=lambda rw: rw.bar)


def _voice_led(rw: RunnerWindow) -> bool:
    """Whether *rw* is a row: a whole bar whose runner sounds above its second voice."""
    assert rw.frame.spec.figure_family != FIGURE_FAMILY_PARALLEL, (
        f"span at bar {rw.frame.spec.start_bar}: the parallel family opens its figure on the root for its shadow's "
        f"sake (#0329), and a voice-led entry over it is not designed -- a voice_led texture cannot wear it")
    return rw.frame.texture.runner_above and rw.whole
