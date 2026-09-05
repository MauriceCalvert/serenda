# Degree convention: 1-based. Duration convention: whole-note units.

"""theory.harmony_infer -- WHICH diatonic triad a set of sounding notes implies.

The one reader of that question (canon_breathing_solution.md Stage B, spec S3.1). The engine had
two: `canon_metrics.best_triad`, which scored all twelve roots by three qualities and so could
explain a chromatic rub as a chord, and nothing at all on the planning side -- the canon's harmonic
grid was a DECLARED ground the pair did not follow. The inferred grid needs the pair's own harmony
read off it, and the measurement needs to read chords the same way, or the number a run prints is
not the number the plan was built on (L017).

Candidates are the seven diatonic triads of the key and nothing else. That is the restriction that
makes the reading falsifiable: a chromatic pitch class belongs to no candidate, so it scores
nothing and can never be explained away as a chord of its own.

Neutral theory (A009): the checker, the measurement harness and the canon planner may all read it,
and it reads nothing back.
"""

from fractions import Fraction

from common.domain import Note
from theory.grid_harmony import natural_scale_pcs, triad_pcs

_OCTAVE: int = 12
_DEGREES: tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7)


def triad_scores(*, weights: dict[int, Fraction], key: str) -> dict[int, Fraction]:
    """How much of `weights` (pitch class -> sounding weight) each diatonic triad of `key`
    explains, by root degree. A pitch class outside the key contributes to nothing."""
    assert weights, "triad_scores needs a non-empty pitch-class weighting"
    return {d: sum((w for pc, w in weights.items() if pc in triad_pcs(key=key, root_degree=d)),
                   Fraction(0))
            for d in _DEGREES}


def _overlap(note: Note, lo: Fraction, hi: Fraction) -> Fraction:
    """How long `note` sounds inside `[lo, hi)` -- zero when it does not."""
    return max(Fraction(0), min(note.onset + note.duration, hi) - max(note.onset, lo))


def _bass_on_beat(notes: list[Note], lo: Fraction, hi: Fraction, beat: Fraction) -> int | None:
    """The lowest pitch attacking on a `beat` multiple inside `[lo, hi)`, or None."""
    attacks = [n.pitch for n in notes if lo <= n.onset < hi and n.onset % beat == 0]
    return min(attacks) if attacks else None


def implied_root(
    *, notes: list[Note], window: tuple[Fraction, Fraction], key: str,
    previous_root: int | None, beat: Fraction,
) -> int:
    """The root degree of the diatonic triad `notes` imply over `window`.

    Score is sounding DURATION inside the window, not note count: a held minim states its chord
    more than a passing semiquaver does. Ties are broken the way an ear breaks them -- by the
    lowest note on the beat if it roots one of the tied candidates, then by CONTINUITY with the
    previous slot, then by the lowest degree so the reading is deterministic."""
    lo, hi = window
    assert notes, (
        f"no note sounds in window [{lo}, {hi}) of {key!r}, so it implies no chord; the caller "
        f"must inherit the previous slot's root rather than ask for one here")
    weights: dict[int, Fraction] = {}
    for note in notes:
        weights[note.pitch % _OCTAVE] = weights.get(note.pitch % _OCTAVE, Fraction(0)) + _overlap(
            note, lo, hi)
    scores = triad_scores(weights=weights, key=key)
    best: Fraction = max(scores.values())
    tied: list[int] = [d for d in _DEGREES if scores[d] == best]
    if len(tied) == 1:
        return tied[0]
    bass: int | None = _bass_on_beat(notes, lo, hi, beat)
    scale: tuple[int, ...] = natural_scale_pcs(key=key)
    if bass is not None and bass % _OCTAVE in scale:
        degree: int = scale.index(bass % _OCTAVE) + 1
        if degree in tied:
            return degree
    return previous_root if previous_root in tied else min(tied)
