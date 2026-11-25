# Duration convention: whole-note units.

"""The per-span KEY schedule for the harmonic journey (design section 11.3, spec sections 7, 23).

`key_plan: journey` composes the dux span by span, each span minted in its station's LOCAL KEY.
This maps a GENERATOR-TIME onset to the key of the station covering it, so both image voices mint a
span in the SAME local key (the vertical between them is that scale-step interval transposed into
the new key -- self-consonance-safe for the non-octave tonal pair, design section 11.3); the
follower's delay merely shifts WHEN it sounds, which is the cross-key SEAM the window gate composes
around.

The schedule is built from the SAME key journey the harmonic grid uses -- the pipeline's
`allocate_key_bars(subject_key_path, body_bars, jitter)` (bar, key) arrivals -- so a melodic
station's accidental is WARRANTED by the grid's chord in that bar, not flagged as an unwarranted
chromatic. The draw and the render reproduce that journey deterministically (the same seed-salted
jitter), so a solution clean at the draw re-solves at the render. A single-arrival journey is one
span, so the `single` plan reads one key everywhere. This module is the KEY stations only; the
material span schedule that subdivides them -- spec section 7's cell-family RNG, deferred at Stage 2
and built in design section 11.8 -- is `canon_span_plan`. Pure.
"""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class SpanSlot:
    """One station over a half-open generator-time span. Hashable, so a tuple of these rides
    the frozen SolveCtx."""

    start: Fraction            # generator-time, inclusive
    end: Fraction              # generator-time, exclusive
    key: str
    # The cell family this span prefers (spec section 7), "" on a bare KEY station. `key_spans`
    # below tiles the body into key stations; `canon_span_plan.span_schedule` subdivides those into
    # the MATERIAL spans the solver walks, each carrying its station's key and a drawn family.
    family: str = ""
    # A phrased canon's span ROLE (canon_engine.md section 11.14), which fixes the span's domain:
    # "subject" restates the whole subject, "cadence" holds a phrase's arrival; "" is a drawn span.
    role: str = ""
    # The span's register target, diatonic steps from the subject's opening level; the arch and
    # the seat cost read it. 0 everywhere on a drawn schedule, which is the fixed target it was.
    target_pl: int = 0


def key_spans(
    *, key_journey: list[tuple[int, str]], body_end: Fraction, bar_length: Fraction,
) -> tuple[SpanSlot, ...]:
    """Tile `[0, body_end)` into one SpanSlot per (bar, key) arrival of `key_journey` -- the
    pipeline's `allocate_key_bars` journey, so the melody mints in the SAME keys the harmonic grid
    declares (a station's accidental is diatonic to its grid chord). Bars are 1-based; an arrival at
    bar b begins at `(b - 1)` bar-lengths. A single-arrival journey is one span (the `single` plan,
    byte-unchanged). Asserts the tiling."""
    assert key_journey and key_journey[0][0] == 1, (
        f"a key schedule must start at bar 1, got {key_journey}"
    )
    slots: list[SpanSlot] = []
    for i, (bar, key) in enumerate(key_journey):
        start: Fraction = (bar - 1) * bar_length
        end: Fraction = (
            body_end if i == len(key_journey) - 1
            else (key_journey[i + 1][0] - 1) * bar_length)
        assert start < end <= body_end, (
            f"journey arrival {(bar, key)} does not fit inside [0, {body_end}): {start}..{end}"
        )
        slots.append(SpanSlot(start=start, end=end, key=key))
    assert slots[0].start == 0 and slots[-1].end == body_end, (
        f"the schedule must tile [0, {body_end}); got {slots[0].start}..{slots[-1].end}"
    )
    return tuple(slots)


def key_at(*, spans: tuple[SpanSlot, ...], onset: Fraction) -> str:
    """The local key of the station covering a generator-time onset. An onset at or past `body_end`
    (the appended close) mints in the last station -- the home return."""
    for s in spans:
        if s.start <= onset < s.end:
            return s.key
    return spans[-1].key
