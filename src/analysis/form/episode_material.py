"""What an EPISODE is made of: whose material each voice carries, and how it breathes.

W6's alphabet. The claim it has to test is that Bach's episodes differ in CHARACTER -- some
spin the subject's tail, some are led by the countersubject, some release into a held note
over a moving bass -- where the engine's episodes are the same two sources re-run. So this
reads, per episode and per voice, which of three stated materials the voice quotes, and two
textural facts beside it.

MATERIAL IS MATCHED BY DIRECTED INTERVAL, EXACTLY, over a sliding window -- the criterion
`interpret_theme` uses for an exact restatement, so "the tail" here means what the corpus
means by it. A voice matching none of the three is `free`, and `free` is a real answer: it
is the share of episode writing that quotes nothing, which is itself the measurement.

HELD is the release texture's signature: one voice holding at least half a bar while the
other attacks. The bass's own step out of each held beat is recorded because a suspension
chain is defined by where the bass goes under the held note, not by the holding itself. The
step is in SEMITONES, signed: a diatonic step would need the local key, which this core is
not given and must not guess.

MIRRORED counts the bars whose two voices carry the same duration multiset -- the question
behind the engine's mirrored follower schedules (kept mirrored deliberately, operator ruling
2026-09-15). If Bach mirrors rarely, that ruling has a number against it.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from analysis.form.beat_grid import beat_grid, sounding_at
from theory.metre import bar_length

MATERIAL: tuple[str, ...] = ("head", "tail", "countersubject", "free")
# A voice must sound at least this long, unbroken, to count as HOLDING at a beat.
_HOLD_BARS: Fraction = Fraction(1, 2)
# A window shorter than this cannot state a quotation: two intervals is a turn of phrase.
_MIN_MATCH_INTERVALS: int = 3


@dataclass(frozen=True)
class EpisodeRead:
    """One episode, read."""
    off_lo: Fraction
    off_hi: Fraction
    bars: Fraction
    upper: str
    lower: str
    in_sequence: bool
    mirrored_bars: int
    bars_counted: int
    held_beats: int
    beats_counted: int
    held: bool
    held_bass_steps: tuple[int, ...]


def intervals(rows: list[tuple[Fraction, Fraction, int]]) -> tuple[int, ...]:
    """A line's directed interval sequence in semitones -- what a quotation is matched on."""
    return tuple(b[2] - a[2] for a, b in zip(rows, rows[1:]))


def _quotes(line: tuple[int, ...], motif: tuple[int, ...]) -> bool:
    """Whether *line* contains *motif* whole, as a contiguous directed-interval window."""
    if len(motif) < _MIN_MATCH_INTERVALS or len(line) < len(motif):
        return False
    return any(line[i:i + len(motif)] == motif for i in range(len(line) - len(motif) + 1))


def material_of(*, line: tuple[int, ...], material: dict[str, tuple[int, ...]]) -> str:
    """The FIRST of `MATERIAL` the line quotes, else `free`. The order is the answer's
    precedence and it is fixed here: head before tail before countersubject, so a voice
    quoting the whole subject is reported as its head rather than arbitrarily."""
    for name in MATERIAL[:-1]:
        assert name in material, (
            f"material is missing {name!r}; give every one of {MATERIAL[:-1]} even if empty")
        if _quotes(line, material[name]):
            return name
    return MATERIAL[-1]


def _window(rows: list[tuple[Fraction, Fraction, int]], lo: Fraction,
            hi: Fraction) -> list[tuple[Fraction, Fraction, int]]:
    return [row for row in rows if lo <= row[0] < hi]


def _mirrored(*, upper: list, lower: list, lo: Fraction, hi: Fraction,
              bar: Fraction) -> tuple[int, int]:
    """(bars whose two voices carry the same duration multiset, bars counted)."""
    edges = [lo + bar * n for n in range(int((hi - lo) / bar))]
    same: int = sum(1 for edge in edges
                    if sorted(d for _o, d, _m in _window(upper, edge, edge + bar))
                    == sorted(d for _o, d, _m in _window(lower, edge, edge + bar)))
    return (same, len(edges))


def _held(*, upper: list, lower: list, grid: tuple[Fraction, ...], bar: Fraction,
          lo: Fraction, hi: Fraction) -> tuple[int, int, tuple[int, ...]]:
    """(held beats, beats counted, the lower voice's semitone step out of each held beat)."""
    beats = [t for t in grid if lo <= t < hi]
    held: int = 0
    steps: list[int] = []
    for t in beats:
        holding = [i for i, rows in enumerate((upper, lower))
                   if any(o <= t < o + d and d >= _HOLD_BARS * bar for o, d, _m in rows)]
        others = [i for i in (0, 1) if i not in holding]
        if not holding or not others:
            continue
        if not any(o == t for i in others for o, _d, _m in (upper, lower)[i]):
            continue
        held += 1
        under = sounding_at(rows=lower, t=t)
        later = [m for o, _d, m in lower if o > t]
        if under is not None and later:
            steps.append(later[0] - under)
    return (held, len(beats), tuple(steps))


def read_episode(*, span: tuple[Fraction, Fraction],
                 voices: tuple[list, list], material: dict[str, tuple[int, ...]],
                 runs: tuple[tuple[int, int, int], ...],
                 metre: tuple[int, int]) -> EpisodeRead:
    """One episode's read. `voices` is `(upper, lower)`; `runs` are T5's `(first, length, step)`."""
    lo, hi = span
    assert hi > lo, f"episode span [{lo}, {hi}) runs backwards or is empty"
    assert metre[0] > 1, f"metre {metre} has a numerator of 1: an anacrusis marker"
    bar: Fraction = bar_length(metre=metre)
    upper, lower = voices
    grid = beat_grid(metre=metre, end=hi + bar)
    mirrored, counted = _mirrored(upper=upper, lower=lower, lo=lo, hi=hi, bar=bar)
    held, beats, steps = _held(upper=upper, lower=lower, grid=grid, bar=bar, lo=lo, hi=hi)
    first_bar: int = int(lo // bar) + 1
    last_bar: int = int((hi - bar / 2) // bar) + 1
    return EpisodeRead(
        off_lo=lo, off_hi=hi, bars=(hi - lo) / bar,
        upper=material_of(line=intervals(_window(upper, lo, hi)), material=material),
        lower=material_of(line=intervals(_window(lower, lo, hi)), material=material),
        in_sequence=any(first <= b < first + length
                        for first, length, _step in runs
                        for b in range(first_bar, last_bar + 1)),
        mirrored_bars=mirrored, bars_counted=counted,
        held_beats=held, beats_counted=beats, held=held > 0, held_bass_steps=steps)
