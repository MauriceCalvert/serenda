"""The TREADING-WATER rulers (docs/Tier3_Design/toccata.md S6t.1), read over one span of attacks by
`tools/research/toccata_arioso_study.py` (Bach's off `canonical.db`, ours off a `.note`), one line a span:

- the FIGURE: each half bar's busiest part (its CARRIER) read as its rhythm and the steps of its top notes. Counted:
  the half bars restating a figure an earlier half bar of the span played (the same rhythm and steps, at any pitch);
  how many restate it at the same pitch (literal repetition, which Bach's sections avoid: S6p.1 rule 2); the longest run
  of half bars playing one figure; and the carrier's attacks a half bar (its surface RATE: 910/1's arioso changes it 14
  times in 15 stretches, S6k.1);
- the ACCOMPANIMENT: the attacks a beat of each part but the half bar's carrier;
- the BASS: the lowest note attacked at each beat, how often it changes a bar, and the most bars in a row whose beats'
  lowest notes hold two pitch classes or fewer (the harmony parked).

A view: nothing here composes or gates.
"""

from collections import defaultdict
from fractions import Fraction

# One span's attacks: (bar, onset in whole notes from the bar's start, part, onset in whole notes from the span's start,
# MIDI pitch).
Attacks = list[tuple[int, Fraction, int, Fraction, int]]
Figure = tuple[tuple[Fraction, ...], tuple[int, ...]]

_HALF: Fraction = Fraction(1, 2)
_BEATS: int = 4                     # beats a 4/4 bar
_PITCH_CLASSES: int = 12
_PARKED: int = 2                    # a bar's beats parked on this many pitch classes or fewer


def _halves(attacks: Attacks) -> dict[tuple[int, int], dict[int, list[tuple[Fraction, int]]]]:
    """Each half bar's attacks by part: (onset inside the half bar, pitch)."""
    out: dict[tuple[int, int], dict[int, list[tuple[Fraction, int]]]] = defaultdict(lambda: defaultdict(list))
    for b, o, a, _at, p in attacks:
        out[(b, int(o // _HALF))][a].append((o % _HALF, p))
    return out


def _figures(attacks: Attacks) -> tuple[list[Figure], list[int], dict[int, int], list[Fraction]]:
    """Each half bar's carrier figure and its first pitch, the carriers' attack counts, the others' attacks a beat."""
    figures: list[Figure] = []
    heads: list[int] = []
    rates: dict[int, int] = defaultdict(int)
    accompaniment: list[Fraction] = []
    halves = _halves(attacks)
    for h in sorted(halves):
        parts = halves[h]
        carrier: int = max(parts, key=lambda a: (len({t for t, _p in parts[a]}), -a))
        onsets = sorted({t for t, _p in parts[carrier]})
        top = [max(p for t, p in parts[carrier] if t == u) for u in onsets]
        figures.append((tuple(onsets), tuple(q - p for p, q in zip(top, top[1:]))))
        heads.append(top[0])
        rates[len(onsets)] += 1
        accompaniment.extend(Fraction(len({t for t, _p in parts[a]}), 2) for a in parts if a != carrier)
    return figures, heads, rates, accompaniment


def _restated(figures: list[Figure], heads: list[int]) -> tuple[int, int, int, int]:
    """The half bars restating a figure, those at the same pitch, the longest run of one figure, the distinct ones."""
    seen: set[Figure] = set()
    played: set[tuple[Figure, int]] = set()
    restated, literal, run, longest = 0, 0, 0, 0
    for i, (f, h) in enumerate(zip(figures, heads)):
        restated += f in seen
        literal += (f, h) in played
        seen.add(f)
        played.add((f, h))
        run = run + 1 if i and figures[i - 1] == f else 1
        longest = max(longest, run)
    return restated, literal, longest, len(seen)


def _bass(attacks: Attacks, lo: int, hi: int) -> tuple[int, int]:
    """The lowest note's changes from beat to beat, and the most bars in a row parked (module docstring)."""
    low: dict[tuple[int, int], int] = {}
    for b, o, _a, _at, p in attacks:
        beat = (b, int(o * _BEATS))
        low[beat] = min(low.get(beat, p), p)
    beats = [low[k] for k in sorted(low)]
    pcs: dict[int, set[int]] = defaultdict(set)
    for (b, _q), p in low.items():
        pcs[b].add(p % _PITCH_CLASSES)  # lawcheck: L028 pc
    held: set[int] = set()
    parked, longest = 0, 0
    for b in range(lo, hi + 1):
        held = held | pcs[b] if parked else set(pcs[b])
        parked = parked + 1 if len(held) <= _PARKED else 0
        if parked == 0 and len(pcs[b]) <= _PARKED:
            held, parked = set(pcs[b]), 1
        longest = max(longest, parked)
    return sum(p != q for p, q in zip(beats, beats[1:])), longest


def tread(attacks: Attacks, lo: int, hi: int) -> str:
    """The rulers over bars lo..hi, one line (module docstring)."""
    figures, heads, rates, accompaniment = _figures(attacks)
    restated, literal, longest, distinct = _restated(figures, heads)
    changes, parked = _bass(attacks, lo, hi)
    mean = float(sum(accompaniment) / len(accompaniment)) if accompaniment else 0.0
    return (f"  figure: {restated}/{len(figures)} half bars restate one ({literal} at the same pitch), longest run "
            f"{longest}, distinct {distinct}; the carrier's attacks a half bar "
            f"{' '.join(f'{n}x{rates[n]}' for n in sorted(rates))}; accompaniment {mean:.2f} attacks a beat a part; "
            f"bass changes {changes / (hi - lo + 1):.2f} a bar, parked (<= {_PARKED} pitch classes) {parked} bars in "
            f"a row")
