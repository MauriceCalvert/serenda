"""The moving peer strikes on its FIGURE's grid (stage M1w, the design C3's S17: Bob's W3, "the left hand limps").

Bob refused the first build's peer as LIMPING: stray semiquavers off the beat against a figure of even quavers, and
long notes entering off the beat (Eb_1016 b7, b12, b30-32; F_1007 b1-3). Bach's slower voice under a running figure
does neither: under an 8th figure it strikes no 16th and is never syncopated (prel2fig: syncopation 0 under an 8th
figure, .015 under a 16th, design C S4's table). So, from the peer's drawn onsets:

- an onset off the figure's own grid (finer than the window's figure value: its commonest note length) is dropped;
- an onset off the beat whose note would sound over the next beat (no onset at or before that beat) is dropped --
  the note before it holds instead, so a supporting note entering off the beat never ties over the beat;
- the same one level down (Bob's second read, 2026-10-02: he counts the quavers of 6/8 and 9/8): an onset off the
  beat's SUBDIVISION is kept only inside a run at the figure's own speed (the onset before it one figure value
  earlier) and never tied over the next subdivision -- no dotted-quaver-and-semiquaver snap, no stray semiquaver;
- the window's first onset always stays (the new chord is struck where it begins);
- over a phrase breath's approach [P, t) nothing is dropped here: the approach has its own grid
  (`spun_approach_grid`, C3 S5.4), and BR's gesture assert judges the notes there (a dropped onset left an approach
  note held dissonant into the landing, prelude_drawn_7 b11).

Pitch-independent: G and L share the onsets (figure_memory.md S4.1). Determinism (A005): a pure function of the drawn
slots and the planned figure; no RNG.
"""
from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from fractions import Fraction

from realizer.spun_request import SpunWindow
from theory.metre import beat_length
from theory.metre_beats import subdivision_length


def _figure_value(window: SpunWindow) -> Fraction | None:
    """The window's figure value: its runner notes' commonest length (None on a window with no runner note)."""
    lengths: Counter = Counter(d for _o, d, _m, _g in window.runner_notes)
    return lengths.most_common(1)[0][0] if lengths else None


def _steady(*, offset: Fraction, step: Fraction, nxt: Fraction) -> bool:
    """An onset *offset* into its bar on the *step* grid, or one whose note ends by the next *step* point (*nxt*: the
    next onset's offset)."""
    return offset % step == 0 or nxt <= -(-offset // step) * step  # lawcheck: L028 a time offset on its own grid, one unit


def figure_grid(*, window: SpunWindow, onsets: Sequence[Fraction]) -> list[Fraction]:
    """*onsets* of the peer kept to the figure's grid and never tied over a beat or a subdivision from off it (module
    docstring)."""
    unit: Fraction | None = _figure_value(window)
    start, bar_start = window.bounds[0], window.bar_span[0]
    beat, sub = beat_length(metre=window.metre), subdivision_length(metre=window.metre)
    zone: tuple[Fraction, Fraction] | None = (None if window.breath is None else
                                              (window.breath.breath.approach, window.breath.breath.landing))

    def free(onset: Fraction) -> bool:
        return onset == start or (zone is not None and zone[0] <= onset < zone[1])
    kept: list[Fraction] = [o for o in onsets if free(o) or unit is None or (o - bar_start) % unit == 0]  # lawcheck: L028 a time offset on its own grid, one unit
    out: list[Fraction] = []
    for k, onset in enumerate(kept):
        offset: Fraction = onset - bar_start
        nxt: Fraction = (kept[k + 1] if k + 1 < len(kept) else window.bounds[1]) - bar_start
        run: bool = bool(out) and unit is not None and onset - out[-1] == unit
        on_sub: bool = offset % sub == 0  # lawcheck: L028 a time offset on its own grid, one unit
        if free(onset) or (_steady(offset=offset, step=beat, nxt=nxt)
                           and (on_sub or (run and _steady(offset=offset, step=sub, nxt=nxt)))):
            out.append(onset)
    return out
