# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Abstract head (kopfmotiv) -- a catchy opening HANDFUL OF NOTES.

The head is measured in NOTES, not bars: a bar is a metre artefact (1/3 of a 4/4 is not
1/3 of a 6/8), so the head is a small note COUNT carried purely abstractly -- diatonic
degrees + a pitch-level SHAPE (the unwrapped contour) + relative durations. No metre, no
key. Its total duration is emergent, never a bar-fraction target. Memorability is scored
later on the shape alone (counterpoint.select). No leap is FORCED here -- a
characteristic leap is a memorability signal, not a generation gate; the shape space
stays broad and the score sorts.

Rhythm is NOT enumerated here: the shape x free-rhythm product explodes (4^n = 290M full
heads at 6 notes, design S11.5), and the old SG never walked it -- head rhythms come from
the curated km-template catalogue (counterpoint.head_rhythms); the pool assembly lives in
counterpoint.head_pool.
"""

from dataclasses import dataclass
from fractions import Fraction

# The head note-count band (operator ruling 2026-08-17, design S11.4: a catchy opening
# handful of notes is a small COUNT, ~3-6). The band ceiling is also the richness
# normaliser of the selection score (counterpoint.select).
HEAD_MIN_NOTES: int = 3
HEAD_MAX_NOTES: int = 6

# Shape search-DOMAIN bounds (the S11.5 measured enumeration ran these): each step at
# most a sixth, the whole head within an octave. Domain bounds, not a style -- widening
# either only enlarges the scored pool; the realised leap/range laws still govern the
# solve (law_geometry).
HEAD_MAX_STEP: int = 5
HEAD_SPAN_LIMIT: int = 7


@dataclass(frozen=True)
class Head:
    """An abstract head cell. `pitch_levels` is the unwrapped contour (cumulative signed
    diatonic steps, [0] == 0); `degrees` are its 1-based scale degrees; `durations` are
    whole-note fractions. Metre-free and key-free -- the shape and rhythm ARE the head."""
    degrees: tuple[int, ...]
    pitch_levels: tuple[int, ...]
    durations: tuple[Fraction, ...]

    @property
    def span(self) -> Fraction:
        """The head's total duration in whole-note units (emergent, not a target)."""
        return sum(self.durations, Fraction(0))


def head_shapes(
    n: int, max_step: int = HEAD_MAX_STEP, span_limit: int = HEAD_SPAN_LIMIT,
) -> list[tuple[int, ...]]:
    """Every pitch-level contour of n notes: start at 0, each step in
    [-max_step, max_step], total span <= span_limit. Broad -- no leap floor, only the
    compactness ceiling. Deterministic enumeration order (step ascending per note)."""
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
