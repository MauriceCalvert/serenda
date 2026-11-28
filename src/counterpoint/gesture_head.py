# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Head SELECTION per class (subject_gesture_first.md section 3).

Given a target head CLASS and a duration window, draw a corpus head SHAPE of that class from the
Bach head_source (count-weighted) on a window-legal opening rhythm of the same note-count. This
generalised the resolved-leap-only step-1 selector (`head_gesture`, 6dbb3971, retired with the joint
path in Session 4) to all six classes, so the class quota (gesture_class) selects across the whole
corpus head vocabulary, never just one class and never the frequency peak.

WHICH rhythms a head may take is the caller's policy (common.constants HEAD_RHYTHM_*): `distinctive`
draws a non-uniform shoulder rhythm at equal odds (the canon family; its draw is exactly what this
module always did), `corpus` draws any listed regular rhythm by Bach's count, uniform 8th/16th
openings included (the 1-bar library frame, operator ruling 2026-09-15).

TWO HEAD SOURCES share one draw, `_draw_from`, which takes the shape and rhythm tables as arguments.
`draw_head` passes the canons' head_source (gesture_source: subject_geometry.yaml), exactly as it always
drew. `draw_library_head` passes the library's voice-faithful heads and THEIR rhythms, the note values the
same Bach part played on those heads (counterpoint.subject_heads_library; subject_quality_first.md P3).
"""
import random
from collections.abc import Mapping, Sequence
from fractions import Fraction

from common.constants import HEAD_RHYTHM_DISTINCTIVE, HEAD_RHYTHM_POLICIES
from counterpoint.duration_window import DurationWindow
from counterpoint.gesture_source import (
    classify, rhythms_by_count, shapes_by_count, weighted_rhythms_by_count)
from counterpoint.head import Head
from counterpoint.subject_heads_library import (
    library_rhythms_by_count, library_shapes_by_count, library_weighted_rhythms_by_count)

_Rhythm = tuple[Fraction, ...]
_Shapes = Mapping[int, Sequence[tuple[tuple[int, ...], int]]]


def _legal_rhythms(*, policy: str, legal: frozenset[Fraction], shapes: _Shapes,
                   rhythms_listed: Mapping[int, Sequence[_Rhythm]],
                   rhythms_weighted: Mapping[int, Sequence[tuple[_Rhythm, int]]],
                   ) -> dict[int, tuple[list[_Rhythm], list[int]]]:
    """Per head note-count of *shapes*: the window-legal rhythms *policy* admits, in table order, with
    their Bach counts (the distinctive draw ignores the counts)."""
    if policy == HEAD_RHYTHM_DISTINCTIVE:
        by_n = {n: [(r, 1) for r in rhythms_listed.get(n, ())] for n in shapes}
    else:
        by_n = {n: list(rhythms_weighted.get(n, ())) for n in shapes}
    out: dict[int, tuple[list[_Rhythm], list[int]]] = {}
    for n, pairs in by_n.items():
        kept = [(r, c) for r, c in pairs if all(d in legal for d in r)]
        out[n] = ([r for r, _ in kept], [c for _, c in kept])
    return out


_PREPARED: dict[tuple, tuple] = {}


def _prepared(*, source: str, cls: str, legal: frozenset[Fraction], policy: str, shapes: _Shapes,
              rhythms_listed: Mapping[int, Sequence[_Rhythm]],
              rhythms_weighted: Mapping[int, Sequence[tuple[_Rhythm, int]]]) -> tuple:
    """(the window-legal rhythms per head length, the class's shapes, their counts): a function of the table
    *source* and the class, window and policy alone, so it is worked out once per process, not once per draw."""
    key = (source, cls, legal, policy)
    if key not in _PREPARED:
        rhythms = _legal_rhythms(policy=policy, legal=legal, shapes=shapes, rhythms_listed=rhythms_listed,
                                 rhythms_weighted=rhythms_weighted)
        pool = [(shape, count) for n, pairs in shapes.items() if rhythms[n][0]
                for shape, count in pairs if classify(shape) == cls]
        assert pool, f"no head shape of class {cls!r} has a window-legal {policy} rhythm"
        _PREPARED[key] = (rhythms, [s for s, _ in pool], [c for _, c in pool])
    return _PREPARED[key]


def _draw_from(*, source: str, cls: str, window: DurationWindow, start_degree: int, rng: random.Random,
               rhythm_policy: str, shapes: _Shapes, rhythms_listed: Mapping[int, Sequence[_Rhythm]],
               rhythms_weighted: Mapping[int, Sequence[tuple[_Rhythm, int]]]) -> Head:
    """A head of class *cls* from the given tables: a count-weighted shape of that class on a window-legal
    opening rhythm of the same length, its degrees seated at *start_degree*. *rhythm_policy* picks the
    rhythm: HEAD_RHYTHM_DISTINCTIVE a non-uniform one at equal odds, HEAD_RHYTHM_CORPUS any listed one by
    count."""
    assert 1 <= start_degree <= 7, f"start_degree {start_degree} outside [1,7]"
    assert rhythm_policy in HEAD_RHYTHM_POLICIES, (
        f"head rhythm policy must be one of {list(HEAD_RHYTHM_POLICIES)}, got {rhythm_policy!r}")
    rhythms, pool_shapes, pool_counts = _prepared(
        source=source, cls=cls, legal=frozenset(window.legal_durations), policy=rhythm_policy, shapes=shapes,
        rhythms_listed=rhythms_listed, rhythms_weighted=rhythms_weighted)
    shape = rng.choices(pool_shapes, weights=pool_counts)[0]
    options, counts = rhythms[len(shape)]
    rhythm = (rng.choice(options) if rhythm_policy == HEAD_RHYTHM_DISTINCTIVE
              else rng.choices(options, weights=counts)[0])
    degrees = tuple(((start_degree - 1 + pl) % 7) + 1 for pl in shape)
    return Head(degrees=degrees, pitch_levels=tuple(shape), durations=rhythm)


def draw_head(*, cls: str, window: DurationWindow, start_degree: int, rng: random.Random,
              rhythm_policy: str) -> Head:
    """A head of class *cls* from the canons' head_source (gesture_source), on its opening rhythms."""
    return _draw_from(source="canon", cls=cls, window=window, start_degree=start_degree, rng=rng,
                      rhythm_policy=rhythm_policy, shapes=shapes_by_count(), rhythms_listed=rhythms_by_count(),
                      rhythms_weighted=weighted_rhythms_by_count())


def draw_library_head(*, cls: str, window: DurationWindow, start_degree: int, rng: random.Random,
                      rhythm_policy: str) -> Head:
    """A head of class *cls* from the library's voice-faithful heads (subject_heads_library), on the
    rhythms Bach played on them."""
    return _draw_from(source="library", cls=cls, window=window, start_degree=start_degree, rng=rng,
                      rhythm_policy=rhythm_policy, shapes=library_shapes_by_count(), rhythms_listed=library_rhythms_by_count(),
                      rhythms_weighted=library_weighted_rhythms_by_count())
