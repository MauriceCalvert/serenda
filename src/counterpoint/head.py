# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Abstract head (kopfmotiv) generation -- a catchy opening HANDFUL OF NOTES.

The head is measured in NOTES, not bars: a bar is a metre artefact (1/3 of a 4/4 is not
1/3 of a 6/8), so the head is a small note COUNT carried purely abstractly -- diatonic
degrees + a pitch-level SHAPE (the unwrapped contour) + relative durations drawn from the
corpus window. No metre, no key. Its total duration is emergent, never a bar-fraction
target. Memorability is scored later on the shape alone (counterpoint.select). No leap is
FORCED here -- a characteristic leap is a memorability signal, not a generation gate; the
generator stays broad and the score sorts.
"""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Head:
    """An abstract head cell. `pitch_levels` is the unwrapped contour (cumulative signed
    diatonic steps, [0] == 0); `degrees` are its 1-based scale degrees; `durations` are
    whole-note fractions. Metre-free and key-free -- the shape and rhythm ARE the head."""
    degrees: tuple[int, ...]
    pitch_levels: tuple[int, ...]
    durations: tuple[Fraction, ...]


def _shapes(n: int, max_step: int, span_limit: int) -> list[tuple[int, ...]]:
    """Every pitch-level contour of n notes: start at 0, each step in [-max_step, max_step],
    total span <= span_limit. Broad -- no leap floor, only a compactness ceiling."""
    out: list[tuple[int, ...]] = []

    def walk(levels: list[int]) -> None:
        if len(levels) == n:
            out.append(tuple(levels))
            return
        for step in range(-max_step, max_step + 1):
            nxt = levels[-1] + step
            span = max(levels + [nxt]) - min(levels + [nxt])
            if span <= span_limit:
                walk(levels + [nxt])

    walk([0])
    return out


def _rhythms(n: int, window: tuple[Fraction, ...]) -> list[tuple[Fraction, ...]]:
    """Every n-note rhythm drawn from the corpus window (the head's duration is emergent)."""
    out: list[tuple[Fraction, ...]] = [()]
    for _ in range(n):
        out = [r + (d,) for r in out for d in window]
    return out


def generate_heads(
    *, min_notes: int, max_notes: int, max_step: int, span_limit: int,
    window: tuple[Fraction, ...], start_degree: int = 1,
) -> list[Head]:
    """Every abstract head in the note-count band, shape x rhythm. Broad by design; the
    selection score and dedup narrow it."""
    heads: list[Head] = []
    for n in range(min_notes, max_notes + 1):
        rhythms = _rhythms(n, window)
        for shape in _shapes(n, max_step, span_limit):
            degrees = tuple(((start_degree - 1 + pl) % 7) + 1 for pl in shape)
            for rhythm in rhythms:
                heads.append(Head(degrees=degrees, pitch_levels=shape, durations=rhythm))
    return heads
