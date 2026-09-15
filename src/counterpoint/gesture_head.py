# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Head SELECTION per class (subject_gesture_first.md section 3, widening head_gesture).

Given a target head CLASS and a duration window, draw a corpus head SHAPE of that class from the
Bach head_source (count-weighted) on a window-legal opening rhythm of the same note-count. This
generalises counterpoint.head_gesture -- the resolved-leap-only step-1 selector that landed at
6dbb3971 -- to all six classes, so the class quota (gesture_class) selects across the whole corpus
head vocabulary, never just one class and never the frequency peak.

WHICH rhythms a head may take is the caller's policy (common.constants HEAD_RHYTHM_*): `distinctive`
draws a non-uniform shoulder rhythm at equal odds (the canon family; its draw is exactly what this
module always did), `corpus` draws any listed regular rhythm by Bach's count, uniform 8th/16th
openings included (the 1-bar library frame, operator ruling 2026-09-15).
"""
import random
from fractions import Fraction

from common.constants import HEAD_RHYTHM_DISTINCTIVE, HEAD_RHYTHM_POLICIES
from counterpoint.duration_window import DurationWindow
from counterpoint.gesture_source import (
    classify, rhythms_by_count, shapes_by_count, weighted_rhythms_by_count)
from counterpoint.head import Head

_Rhythm = tuple[Fraction, ...]


def _legal_rhythms(*, policy: str, legal: frozenset[Fraction]) -> dict[int, tuple[list[_Rhythm], list[int]]]:
    """Per head note-count: the window-legal rhythms *policy* admits, in table order, with their Bach
    counts (the distinctive draw ignores the counts)."""
    if policy == HEAD_RHYTHM_DISTINCTIVE:
        by_n = {n: [(r, 1) for r in rhythms_by_count().get(n, ())] for n in shapes_by_count()}
    else:
        by_n = {n: list(weighted_rhythms_by_count().get(n, ())) for n in shapes_by_count()}
    out: dict[int, tuple[list[_Rhythm], list[int]]] = {}
    for n, pairs in by_n.items():
        kept = [(r, c) for r, c in pairs if all(d in legal for d in r)]
        out[n] = ([r for r, _ in kept], [c for _, c in kept])
    return out


def draw_head(*, cls: str, window: DurationWindow, start_degree: int, rng: random.Random,
              rhythm_policy: str) -> Head:
    """A head of class *cls*: a count-weighted corpus shape of that class on a window-legal opening
    rhythm of the same length, its degrees seated at *start_degree*. *rhythm_policy* picks the rhythm:
    HEAD_RHYTHM_DISTINCTIVE a non-uniform one at equal odds, HEAD_RHYTHM_CORPUS any listed one by count."""
    assert 1 <= start_degree <= 7, f"start_degree {start_degree} outside [1,7]"
    assert rhythm_policy in HEAD_RHYTHM_POLICIES, (
        f"head rhythm policy must be one of {list(HEAD_RHYTHM_POLICIES)}, got {rhythm_policy!r}")
    rhythms = _legal_rhythms(policy=rhythm_policy, legal=frozenset(window.legal_durations))
    pool = [(shape, count) for n, pairs in shapes_by_count().items() if rhythms[n][0]
            for shape, count in pairs if classify(shape) == cls]
    assert pool, f"no head_source shape of class {cls!r} has a window-legal {rhythm_policy} rhythm"
    shape = rng.choices([s for s, _ in pool], weights=[c for _, c in pool])[0]
    options, counts = rhythms[len(shape)]
    rhythm = (rng.choice(options) if rhythm_policy == HEAD_RHYTHM_DISTINCTIVE
              else rng.choices(options, weights=counts)[0])
    degrees = tuple(((start_degree - 1 + pl) % 7) + 1 for pl in shape)
    return Head(degrees=degrees, pitch_levels=tuple(shape), durations=rhythm)
