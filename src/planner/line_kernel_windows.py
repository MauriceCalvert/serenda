"""A segment's chord windows as L reads them (docs/Tier3_Design/figure_memory.md S4.3): the layers grouped
by window, and per layer what the window owes G -- the apex (item 7) and the quality tones G states
there (item 6). Split out of `line_kernel_segment` to hold it to M008.
"""
from collections.abc import Callable, Sequence

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from planner.line_kernel import Layer
from planner.line_kernel_predicates import apex, apex_allows


def windows(layers: Sequence[Layer]) -> list[list[int]]:
    """The layer indices grouped by chord window. A window is one family's run of consecutive onsets, and
    an onset that does not reset its span continues its own family's."""
    groups: list[list[int]] = []
    for j, layer in enumerate(layers):
        assert layer.resets or (j > 0 and layers[j - 1].adapter is layer.adapter), (
            f"layer {j}: an onset that does not reset its span must continue its own family's span")
        if groups and layers[groups[-1][0]].place.window == layer.place.window:
            groups[-1].append(j)
            continue
        assert all(layers[g[0]].place.window != layer.place.window for g in groups), (
            f"window {layer.place.window} returns after another window: a window's onsets are consecutive")
        groups.append([j])
    return groups


def window_facts(layers: Sequence[Layer], groups: list[list[int]]
                 ) -> tuple[list[Callable[[int], bool]], list[frozenset[int]]]:
    """Per layer: which pitches the window's apex admits there (item 7), and the window's quality tones
    that G states (item 6)."""
    allows: list[Callable[[int], bool]] = [lambda _pitch: True] * len(layers)
    wants: list[frozenset[int]] = [frozenset()] * len(layers)
    for group in groups:
        quality: frozenset[int] = layers[group[0]].place.quality
        assert all(layers[j].place.quality == quality for j in group), (
            f"window {layers[group[0]].place.window}: its onsets disagree on the window's quality tones")
        stated: frozenset[int] = frozenset(layers[j].midi % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 midi -> pitch class
                                           for j in group) & quality
        peak: tuple[int, int] | None = apex([layers[j].midi for j in group])
        for k, j in enumerate(group):
            wants[j] = stated
            if peak is not None:
                allows[j] = lambda pitch, k=k, peak=peak: apex_allows(peak=peak, index=k, pitch=pitch)
    return allows, wants
