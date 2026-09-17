"""Can a running piece's final be drawn? The predicate that PREVENTS the no-final crash (D010).

The running-final draw (`cadence_retrieval.draw_retrieved_final`) throws when no Bach final fits
its request -- no fallback, L030. A request is the piece's mode, metre, running note value and
voice count, and every one of them is settled before the brief resolver draws the metre. So the
resolver asks this predicate for each metre it could draw and offers only the metres whose close
exists: a minor prelude never draws a metre Bach left no minor close in (the Em seed-34 crash: a
minor 2/4 prelude, whose metre palette had been ruled on major closes only).

It reads the draw's OWN walk (`outer_frame_finals`, `voice_finals`), never a restatement of its
filters, so the two cannot disagree: a request is drawable exactly when that walk yields a final.
The walk visits the whole pool from any start, so the answer holds for every seed. The throw in the
draw stays, as the guard for a caller that bypasses the resolver.
"""
from fractions import Fraction
from functools import lru_cache

from cadence.cadence_retrieval import outer_frame_finals
from cadence.cadence_retrieval_voices import voice_finals

_MODES: frozenset[str] = frozenset({"major", "minor"})


@lru_cache(maxsize=None)
def final_drawable(
    *, mode: str, metre: tuple[int, int], subdivision: Fraction, voice_count: int,
) -> bool:
    """True when a running final can be drawn for this request, for every seed."""
    assert mode in _MODES, f"final_drawable: mode must be one of {sorted(_MODES)}, got {mode!r}"
    assert voice_count >= 2, f"final_drawable: a close needs at least two voices, got {voice_count}"
    assert subdivision > 0, f"final_drawable: the running note value must be positive, got {subdivision}"
    if voice_count == 2:
        return next(outer_frame_finals(
            mode=mode, metre=metre, subdivision=subdivision, variant=0), None) is not None
    return next(voice_finals(
        mode=mode, metre=metre, subdivision=subdivision, variant=0, voice_count=voice_count,
        require_third=False), None) is not None
