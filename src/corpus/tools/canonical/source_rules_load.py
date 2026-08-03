"""Load the movement-naming RULES from their YAML (the IO half of `source_names`).

Split out under M008 (#0208). The seam is A008's: everything left in `source_names` is a pure
function of a filename string, while this one reads a file and validates external data. Every
key is checked on the way in, because a rules file is exactly the kind of input that acquires a
typo and then quietly stops matching -- which would read as "the corpus has no such movement".
"""
from __future__ import annotations

import os
import re

import yaml

from corpus.tools.canonical.source_names import MovementRules


def load_movement_rules(path: str) -> MovementRules:
    assert os.path.isfile(path), f"movement rules not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict), f"{path}: expected a mapping at the top level"
    for key in ("letter_series", "word_ordinals", "multi_movement_titles",
                "marker_junk", "marker_terminator", "confidence", "label_kinds",
                "max_label_windows"):
        assert key in raw, f"{path}: missing required key {key!r}"
    kinds = tuple(str(k) for k in raw["label_kinds"])
    assert kinds, f"{path}: label_kinds must name at least one tEvent kind"
    cap = int(raw["max_label_windows"])
    assert cap > 1, f"{path}: max_label_windows must exceed 1, got {cap}"
    words = tuple((re.compile(str(w["pattern"])), int(w["shift"]))
                  for w in raw["word_ordinals"])
    conf = {str(k): float(v) for k, v in raw["confidence"].items()}
    for name in ("filename_suffix", "letter_series", "word_ordinal",
                 "single_movement", "midi_marker"):
        assert name in conf, f"{path}: confidence.{name} is required"
        assert 0.0 < conf[name] <= 1.0, f"{path}: confidence.{name} must be in (0, 1]"
    return MovementRules(
        letter_series=frozenset(str(s) for s in raw["letter_series"]),
        word_ordinals=words,
        multi_movement_titles=tuple(str(t) for t in raw["multi_movement_titles"]),
        marker_junk=tuple(re.compile(str(p)) for p in raw["marker_junk"]),
        marker_terminator=tuple(re.compile(str(p)) for p in raw["marker_terminator"]),
        confidence=conf, label_kinds=kinds, max_label_windows=cap)
