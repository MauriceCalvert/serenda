"""The PHRASE PLAN, stages P1 and P2: where each half CLOSES before its own structural cadence, and which phrases
RETURN an earlier phrase's material (scarlatti_phrase_design.md S2.1-S2.2).

Scarlatti closes about every five bars (the experts' cadence marks: gap median 5 [P25 3, P75 8], 11.7 per sonata);
the binary plan stamps two closes per piece (the double bar and the final). This plan draws the INTERIOR closes of
each half from the mined table (`planner.binary_phrases_load`), on its own seeded stream (A005), phrase by phrase:

1. its MATERIAL, at the measured rate for its third of the piece: NEW, or a RETURN of the PREVIOUS phrase or of an
   EARLIER one (`analysis.phrase_returns`: 37% of the experts' phrases return, more toward the end). A return restates
   its source: its length and its close's type, and -- read by the spine (`periodic.build_spans`) -- its bars' figures
   and grips and its harmony, in its own key. Only an interior phrase is a source or a return: a half's last phrase
   closes on the structural cadence, whose approach is another contract; a source must still fit before that close.
   No source fitting, the phrase is new;
2. a NEW phrase's length, from the measured gap sample: the gaps that leave the structural close a phrase of its own
   (at least `MIN_PHRASE_BARS`; a one-bar phrase is the close's own stamp with no bar of music before it, and the
   corpus's 0- and 1-bar gaps, 3%, are double marks), together with the REMAINDER -- the bars to the structural close's
   own resolution -- at its measured count, since the half's last phrase is one of the sample's gaps too. Drawing the
   remainder ends the half; a half with no fitting gap and a remainder the sample never measured ends there as well;
3. a NEW phrase's close TYPE at the measured rate for its third of the half: a half close (HC), a perfect (PAC) or
   imperfect (IAC) close, or a deceptive one (DC) -- the experts' interior types, the evaded close (3%) excepted, for
   which the cadence family declares no gesture (`cadence.cadence_interior_draw.draw_interior`).

The RHYME: at its measured rate (of the second half's last-third phrases, those returning a phrase of the first half's
last third), the second half's LAST phrase restates the first half's last phrase -- the second half's interior closes
are then drawn up to the bar that leaves it exactly that phrase's length. Pure: the plan is a function of the table,
the halves and the seed.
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
_PREVIOUS: str = "previous"
_EARLIER: str = "earlier"


@dataclass(frozen=True)
class PhraseClose:
    """One interior close: the bar it resolves on (1-based, the piece's) and its type (HC / PAC / IAC / DC)."""
    bar: int
    kind: str


@dataclass(frozen=True)
class Phrase:
    """One phrase: its first bar and the last bar of its MUSIC (the bar before its close's stamp), its interior close
    (None for a half's last phrase, which closes on the structural cadence), and the index of the phrase it restates
    (None when new)."""
    first: int
    last: int
    close: PhraseClose | None
    source: int | None


@dataclass(frozen=True)
class PhrasePlan:
    phrases: tuple[Phrase, ...]

    @property
    def closes(self) -> tuple[PhraseClose, ...]:
        return tuple(p.close for p in self.phrases if p.close is not None)


def _third(*, bar: int, first: int, last: int) -> str:
    """Which third of the span [first, last] *bar* lies in (`analysis.phrase_cadences.third_of`'s reading)."""
    return THIRDS[min(2, 3 * (bar - first) // (last - first + 1))]


def _new_gap(*, rng: random.Random, table: PhraseTable, boundary: int, stamp: int, resolution: int) -> int | None:
    """A new phrase's length (module docstring, 2), or None when the half ends here."""
    remainder: int = resolution - boundary
    pool: list[int] = [g for g in table.gaps if MIN_PHRASE_BARS <= g <= stamp - MIN_PHRASE_BARS - boundary
                       or g == remainder]
    if not pool:
        return None
    gap: int = rng.choice(pool)
    return None if gap == remainder else gap


def _material(*, phrases: list[Phrase], i: int) -> int:
    """The phrase whose material phrase *i* sounds: itself when new, else its source's, followed back."""
    while phrases[i].source is not None:
        i = phrases[i].source
    return i


def _source(*, rng: random.Random, kind: str, phrases: list[Phrase], room: int) -> int | None:
    """The phrase a return restates: the previous one, or one further back, among the interior phrases whose length
    fits *room*; None when none does. Never one whose material the two phrases before already both sound: a third
    statement in a row is a literal loop, D019's hard fault (the screen: Dm/6 stated one bar four times, bars 28-34)."""
    spent: set[int] = ({_material(phrases=phrases, i=len(phrases) - 1)} if len(phrases) >= 2 and _material(
        phrases=phrases, i=len(phrases) - 1) == _material(phrases=phrases, i=len(phrases) - 2) else set())
    fits = [i for i, p in enumerate(phrases) if p.close is not None and p.close.bar - p.first + 1 <= room
            and _material(phrases=phrases, i=i) not in spent]
    pool = [i for i in fits if i == len(phrases) - 1] if kind == _PREVIOUS else \
        [i for i in fits if i < len(phrases) - 1]
    return rng.choice(pool) if pool else None


def _half(*, rng: random.Random, table: PhraseTable, phrases: list[Phrase], first: int, stamp: int, resolution: int,
          piece_bars: int) -> None:
    """Draw one half's interior phrases into *phrases* (a structural close at *stamp*..*resolution*)."""
    boundary: int = first - 1
    while True:
        material = table.material[_third(bar=boundary + 1, first=1, last=piece_bars)]
        kinds, weights = zip(*material)
        drawn: str = rng.choices(kinds, weights=weights)[0]
        room: int = stamp - MIN_PHRASE_BARS - boundary
        source: int | None = None if drawn == "new" else _source(rng=rng, kind=drawn, phrases=phrases, room=room)
        if source is not None:
            src = phrases[source]
            gap, kind = src.close.bar - src.first + 1, src.close.kind
        else:
            new_gap = _new_gap(rng=rng, table=table, boundary=boundary, stamp=stamp, resolution=resolution)
            if new_gap is None:
                return
            gap = new_gap
            types, type_weights = zip(*table.interior[_third(bar=boundary + gap, first=first, last=stamp - 1)])
            kind = rng.choices(types, weights=type_weights)[0]
        bar: int = boundary + gap
        phrases.append(Phrase(first=boundary + 1, last=bar - 1, close=PhraseClose(bar=bar, kind=kind), source=source))
        boundary = bar


def plan_phrases(*, table: PhraseTable, halves: tuple[tuple[int, int, int], ...], seed: int) -> PhrasePlan:
    """The phrases of every half. A half is (its first bar, the first bar of its structural close's stamp, the bar
    that close resolves on): every interior close resolves at least `MIN_PHRASE_BARS` after the previous boundary and
    at least `MIN_PHRASE_BARS - 1` bars before that stamp begins, so every phrase holds a bar of music before its
    close. The second half's last phrase may RHYME with the first half's (module docstring)."""
    assert any(g >= MIN_PHRASE_BARS for g in table.gaps), (
        f"the phrase plan's gap sample holds no phrase of {MIN_PHRASE_BARS}+ bars; re-mine the table")
    rng: random.Random = random.Random(seed + _SALT)
    piece_bars: int = halves[-1][2]
    phrases: list[Phrase] = []
    for h, (first, stamp, resolution) in enumerate(halves):
        assert first < stamp <= resolution, (
            f"a half from bar {first} to its structural close at bars {stamp}-{resolution} holds no bar of music")
        rhymes: Phrase | None = None
        if h == len(halves) - 1 and h > 0 and rng.random() * table.rhyme_n < table.rhyme_returns:
            rhymes = next(p for p in reversed(phrases) if p.close is None)
        if rhymes is not None and stamp - 1 - (rhymes.last - rhymes.first + 1) - first + 1 >= MIN_PHRASE_BARS:
            # the bar the phrase before the rhyme closes on: the rhyme then fills exactly its source's length
            closing: int = stamp - 1 - (rhymes.last - rhymes.first + 1)
            _half(rng=rng, table=table, phrases=phrases, first=first, stamp=closing + 1, resolution=closing,
                  piece_bars=piece_bars)
            start: int = phrases[-1].close.bar + 1 if phrases and phrases[-1].first >= first else first
            types, type_weights = zip(*table.interior[_third(bar=closing, first=first, last=stamp - 1)])
            phrases.append(Phrase(first=start, last=closing - 1,
                                  close=PhraseClose(bar=closing, kind=rng.choices(types, weights=type_weights)[0]),
                                  source=None))
            phrases.append(Phrase(first=closing + 1, last=stamp - 1, close=None, source=phrases.index(rhymes)))
            continue
        _half(rng=rng, table=table, phrases=phrases, first=first, stamp=stamp, resolution=resolution,
              piece_bars=piece_bars)
        start = phrases[-1].close.bar + 1 if phrases and phrases[-1].close and phrases[-1].first >= first else first
        phrases.append(Phrase(first=start, last=stamp - 1, close=None, source=None))
    return PhrasePlan(phrases=tuple(phrases))
