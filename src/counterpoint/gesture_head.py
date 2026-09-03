# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Head SELECTION per class (subject_gesture_first.md section 3, widening head_gesture).

Given a target head CLASS and a duration window, draw a corpus head SHAPE of that class from the
Bach head_source (count-weighted) on a DISTINCTIVE, window-legal opening rhythm of the same
note-count. This generalises counterpoint.head_gesture -- the resolved-leap-only step-1 selector
that landed at 6dbb3971 -- to all six classes, so the class quota (gesture_class) selects across
the whole corpus head vocabulary, never just one class and never the frequency peak.
"""
import random

from counterpoint.duration_window import DurationWindow
from counterpoint.gesture_source import classify, rhythms_by_count, shapes_by_count
from counterpoint.head import Head


def draw_head(*, cls: str, window: DurationWindow, start_degree: int, rng: random.Random) -> Head:
    """A head of class *cls*: a count-weighted corpus shape of that class on a distinctive
    window-legal opening rhythm of the same length, its degrees seated at *start_degree*."""
    assert 1 <= start_degree <= 7, f"start_degree {start_degree} outside [1,7]"
    legal = frozenset(window.legal_durations)
    rhy_by_n = rhythms_by_count()
    legal_rhy: dict[int, list] = {
        n: [r for r in rhy_by_n.get(n, ()) if all(d in legal for d in r)]
        for n in shapes_by_count()
    }
    pool = [(shape, count) for n, pairs in shapes_by_count().items() if legal_rhy[n]
            for shape, count in pairs if classify(shape) == cls]
    assert pool, f"no head_source shape of class {cls!r} has a window-legal distinctive rhythm"
    shape = rng.choices([s for s, _ in pool], weights=[c for _, c in pool])[0]
    rhythm = rng.choice(legal_rhy[len(shape)])
    degrees = tuple(((start_degree - 1 + pl) % 7) + 1 for pl in shape)
    return Head(degrees=degrees, pitch_levels=tuple(shape), durations=rhythm)
