"""DETECT verbs over a decorated piece (item 3) -- reuse the item-1 partition classifier.

`verb_shapes.classify` is the verb detector; here we run it over every voice-bar, aggregate the
(voice, bar) cells per verb, and format them into the discovery `bars` schema so
`device_relations` consumes detected verbs exactly like model-discovered ones. Pure.
"""
from __future__ import annotations

import collections

from analysis.device.decorated_read import DecoratedPiece
from analysis.device.device_bars import format_voice_bars
from analysis.device.verb_shapes import classify


def detect_verbs(piece: DecoratedPiece) -> list[dict]:
    """Discovery-schema verb entries {name, bars, definition} detected over the piece."""
    cells: dict = collections.defaultdict(set)
    for bar, voices in piece.bars.items():
        for voice, toks in voices.items():
            for verb in classify(toks):
                if verb != "unclaimed":
                    cells[verb].add((voice, bar))
    return [{"name": verb, "bars": format_voice_bars(sorted(cs)),
             "definition": f"detected in {len(cs)} voice-bar cells"}
            for verb, cs in sorted(cells.items())]
