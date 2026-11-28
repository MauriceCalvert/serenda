# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The shared head draw (counterpoint.gesture_head; subject_quality_first.md P3): the canons' draw_head is the
core over head_source, draw for draw -- a within-run code-path identity, never a golden file (E008) -- and the
library's draw_library_head draws only admitted voice-faithful heads, on window-legal rhythms of their own
length, never one over the repeat cap."""
from __future__ import annotations

import random

from common.constants import HEAD_RHYTHM_POLICIES, LIBRARY_LINE_RESTRIKE_MAX
from counterpoint.duration_window import default_window
from counterpoint.gesture_head import _draw_from, draw_head, draw_library_head
from counterpoint.gesture_source import (
    HEAD_CLASSES, classify, rhythms_by_count, shapes_by_count, weighted_rhythms_by_count,
)
from counterpoint.line_restrikes import restrikes
from counterpoint.subject_heads_library import library_shapes_by_count

_SEEDS: range = range(12)


def check_draw_head_is_the_core_over_the_canon_tables() -> None:
    window = default_window()
    for cls in HEAD_CLASSES:
        for policy in HEAD_RHYTHM_POLICIES:
            for seed in _SEEDS:
                for start in (1, 5):
                    via_core = _draw_from(source="canon", cls=cls, window=window, start_degree=start, rng=random.Random(seed),
                                          rhythm_policy=policy, shapes=shapes_by_count(),
                                          rhythms_listed=rhythms_by_count(),
                                          rhythms_weighted=weighted_rhythms_by_count())
                    assert draw_head(cls=cls, window=window, start_degree=start, rng=random.Random(seed),
                                     rhythm_policy=policy) == via_core


def check_draw_library_head_draws_admitted_heads_on_legal_rhythms() -> None:
    window = default_window()
    legal = set(window.legal_durations)
    admitted = {shape for pairs in library_shapes_by_count().values() for shape, _ in pairs}
    for cls in HEAD_CLASSES:
        for policy in HEAD_RHYTHM_POLICIES:
            for seed in _SEEDS:
                head = draw_library_head(cls=cls, window=window, start_degree=1, rng=random.Random(seed),
                                         rhythm_policy=policy)
                assert head.pitch_levels in admitted and classify(head.pitch_levels) == cls
                assert restrikes(head.pitch_levels, None) <= LIBRARY_LINE_RESTRIKE_MAX
                assert len(head.durations) == len(head.pitch_levels) and set(head.durations) <= legal
