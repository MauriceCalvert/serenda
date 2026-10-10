"""The PHRASE PLAN, stage P1: where each half CLOSES before its own structural cadence (scarlatti_phrase_design.md
S2.1).

Scarlatti closes about every five bars (the experts' cadence marks: gap median 5 [P25 3, P75 8], 11.7 per sonata);
the binary plan stamps two closes per piece (the double bar and the final). This plan draws the INTERIOR closes of
each half from the mined table (`planner.binary_phrases_load`), on its own seeded stream (A005):

1. the next phrase's length, from the measured gap sample: the gaps that leave the structural close a phrase of its
   own (at least `MIN_PHRASE_BARS`; a one-bar phrase is the close's own stamp with no bar of music before it, and the
   corpus's 0- and 1-bar gaps, 3%, are double marks), together with the REMAINDER -- the bars to the structural
   close's own resolution -- at its measured count, since the half's last phrase is one of the sample's gaps too;
2. drawing the remainder ends the half: its last phrase runs to the structural close. A half with no fitting gap and
   a remainder the sample never measured ends there as well (a draw would need a phrase the corpus does not write);
3. the close's TYPE at the measured rate for its third of the half: a half close (HC, open on the dominant), a perfect
   (PAC) or imperfect (IAC) close, or a deceptive one (DC) -- the experts' interior types, the evaded close (3%)
   excepted, for which the cadence family declares no gesture (`cadence.cadence_interior_draw.draw_interior`).

Each phrase is a run of bars ending on its close; the figuration span is the run between two closes (the spine's
`figuration_spans`). Pure: the plan is a function of the table, the halves and the seed.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from planner.binary_phrases_load import THIRDS, PhraseTable

# The plan's own seeded stream (A005), clear of every other axis read against one seed (constants_form's note; the
# binary plan is 907, the figure and grip plans 911-947).
_SALT: int = 953
# The shortest phrase: one bar of music before its one-bar close.
MIN_PHRASE_BARS: int = 2


@dataclass(frozen=True)
class PhraseClose:
    """One interior close: the bar it resolves on (1-based, the piece's) and its type (HC / PAC / IAC / DC)."""
    bar: int
    kind: str


def _third(*, bar: int, first: int, last: int) -> str:
    """Which third of the half [first, last] *bar* lies in (`analysis.phrase_cadences.third_of`'s reading)."""
    return THIRDS[min(2, 3 * (bar - first) // (last - first + 1))]


def plan_phrases(*, table: PhraseTable, halves: tuple[tuple[int, int, int], ...],
                 seed: int) -> tuple[PhraseClose, ...]:
    """The interior closes of every half. A half is (its first bar, the first bar of its structural close's stamp, the
    bar that close resolves on): every interior close resolves at least `MIN_PHRASE_BARS` after the previous boundary
    and at least `MIN_PHRASE_BARS - 1` bars before that stamp begins, so every phrase holds a bar of music before its
    close."""
    assert any(g >= MIN_PHRASE_BARS for g in table.gaps), (
        f"the phrase plan's gap sample holds no phrase of {MIN_PHRASE_BARS}+ bars; re-mine the table")
    rng: random.Random = random.Random(seed + _SALT)
    closes: list[PhraseClose] = []
    for first, stamp, resolution in halves:
        assert first < stamp <= resolution, (
            f"a half from bar {first} to its structural close at bars {stamp}-{resolution} holds no bar of music")
        boundary: int = first - 1
        while True:
            remainder: int = resolution - boundary
            pool: list[int] = [g for g in table.gaps
                               if MIN_PHRASE_BARS <= g <= stamp - MIN_PHRASE_BARS - boundary or g == remainder]
            if not pool:
                break
            gap: int = rng.choice(pool)
            if gap == remainder:
                break
            bar: int = boundary + gap
            kinds, weights = zip(*table.interior[_third(bar=bar, first=first, last=stamp - 1)])
            closes.append(PhraseClose(bar=bar, kind=rng.choices(kinds, weights=weights)[0]))
            boundary = bar
    return tuple(closes)
