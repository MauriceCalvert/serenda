"""Head-gesture instantiation for the kopfmotiv search (Phase S S1).

The dormant data/subject_src/corpus/head_gestures.yaml vocabulary -- 23
curated openings that couple SHAPE to RHYTHM -- becomes candidate seeds
for the v8 kopfmotiv search (v1_5 OD-A, route (c) stage S1,
docs/Tier3_Design/subject_gestures.md). Each gesture compatible with
the brief's metre is instantiated into concrete (interval-tuple,
rhythm) seeds; search_kopfmotiv then runs every seed through ALL
existing gates and scoring unchanged (D010: gestures that violate the
hard gates simply fall out of the pool; the v8 enumeration remains
the floor).

Wire-but-zeroed (ruling 3): this module is only invoked when
GESTURE_POOL_BIAS is non-zero, so at the default 0 the generator's
output -- including its rng stream -- is byte-identical v8.

This module is a FACADE (M008 split): the YAML load/validation lives in
theory.gestures_vocab_load and the seed instantiation in
theory.gestures_seed_build. Their public names re-import below, so every
external caller of theory.gestures resolves unchanged.
"""

from __future__ import annotations

import logging

from theory.gestures_seed_build import (
    GestureSeed,
    _interval_choices,
    gesture_seeds,
)
from theory.gestures_vocab_load import (
    load_head_gestures,
)

__all__ = [
    "GestureSeed",
    "gesture_seeds",
    "load_head_gestures",
]


_logger: logging.Logger = logging.getLogger(__name__)
