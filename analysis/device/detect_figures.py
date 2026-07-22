"""DETECT figures over a decorated piece (item 3) -- reuse the item-1 partition classifier.

`figure_shapes.classify` is the figure detector; here we run it over every voice-bar, aggregate the
(voice, bar) cells per figure, and format them into the discovery `bars` schema so
`device_relations` consumes detected figures exactly like model-discovered ones. Pure.
"""
from __future__ import annotations

import collections

from analysis.device.decorated_read import DecoratedPiece
from analysis.device.device_bars import format_voice_bars
from analysis.device.figure_shapes import classify


def detect_figures(piece: DecoratedPiece) -> list[dict]:
    """Discovery-schema figure entries {name, bars, definition} detected over the piece."""
    cells: dict = collections.defaultdict(set)
    for bar, voices in piece.bars.items():
        for voice, toks in voices.items():
            for figure in classify(toks):
                if figure != "unclaimed":
                    cells[figure].add((voice, bar))
    return [{"name": figure, "bars": format_voice_bars(sorted(cs)),
             "definition": f"detected in {len(cs)} voice-bar cells"}
            for figure, cs in sorted(cells.items())]
