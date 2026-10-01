"""What a phrase breath HOLDS (stage BR, the BR design's S4.2, S5.3): the hold that never re-strikes, and the breath's
fixed points L may not move.

- `continue_hold` (critique 2 music m1): a hold never re-strikes. Where the holding part's note just before P, in the
  same window, already sounds the hold's pitch up to P, the hold CONTINUES it as one RawNote from that note's onset
  (his exemplar steps into its hold; Bach's repeated cadential bass 5 5 | 1 is the re-strike this removes). Fill 1
  writes a lower runner's hold with it (`planner.spun_runner_plan`), fill 2 a lower principal's (`spun_lines`).
- `held_layers`: G's layers with the breath's fixed points HELD (`Layer.held`, the line kernel's own mechanism for a
  note L may not move, with `Layer.breath` saying why), so L cures AROUND them and can never re-strike a landing or undo a clausula: every layer the
  role table names a fixed point -- a landing, a hold, the comma's leading tone, its approach note and its
  resolution, the step into an upper landing (fill 2's `realizer.spun_breath`) -- and, at a plain breath, the LOWER
  part's onset just before its landing in the same window (critique 2 build m2: L could otherwise move it onto the
  landing pitch, the re-strike G's veto refused). A residual whose every cure such a layer bars names `breath`
  (`constants_texture.LINE_BLOCKS`).
"""
from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import replace
from fractions import Fraction

from common.constants_breath import BREATH_TIER_PLAIN
from common.domain_line_plan import RawNote
from planner.line_kernel import Layer


def continue_hold(notes: Sequence[RawNote], approach: Fraction) -> tuple[RawNote, ...]:
    """One window's onset-ordered *notes* with the hold struck at *approach* merged into its part's previous note
    where that note ends there on the hold's pitch; untouched otherwise (another pitch, or no such note before it)."""
    at = next((i for i, n in enumerate(notes) if n[0] == approach), 0)
    if at == 0:
        return tuple(notes)
    prev, hold = notes[at - 1], notes[at]
    if prev[0] + prev[1] != approach or prev[2] != hold[2]:
        return tuple(notes)
    return (*notes[:at - 1], (prev[0], prev[1] + hold[1], prev[2], prev[3]), *notes[at + 1:])


def held_layers(*, layers: Sequence[Layer], fixed: Callable[[Layer], bool],
                lands: Callable[[Layer], bool]) -> tuple[Layer, ...]:
    """*layers* (one window's or one span's, in time order) with every *fixed* layer held, and the layer before each
    layer that *lands* -- its part's landing -- held where that landing is a LOWER part's at a plain breath and the two
    share a window."""
    before = {i - 1 for i, layer in enumerate(layers)
              if i and lands(layer) and _lower_plain(layer) and layers[i - 1].window is layer.window}
    return tuple(replace(layer, held=True, breath=True) if fixed(layer) or i in before else layer
                 for i, layer in enumerate(layers))


def _lower_plain(layer: Layer) -> bool:
    """Whether *layer*'s window lies under a plain breath with its part BELOW the runner."""
    touch = layer.window.breath
    return touch is not None and touch.breath.tier == BREATH_TIER_PLAIN and layer.window.runner_above
