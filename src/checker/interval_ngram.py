"""Interval n-gram plagiarism core (docs/Tier3_Design/bwv1054_genre.md section 7).

Each voice becomes a sequence of IntervalPair values -- (semitone interval to
the next note, exact duration ratio to the next note) -- transposition- and
tempo-invariant by construction. Ratios are Fractions, never floats.

Window rule: a generated window of consecutive pairs exactly matching a
witness window (intervals AND ratios) is a finding. Calibration (2026-07-09,
falsified on real bwv1054 output): it FAILS only when its match set covers
exactly ONE witness group -- Bach's own pieces share interval strings with
each other (the same window matched BWV1054 and BWV1052), so a >=2-group
window is generic lingua franca, reported but not failed. Witness files that
are one movement (BWV1042 and its BWV1054 transcription) form one group. A
window whose ratios are all 1 (straight equal notes, the all-16th concerto
surface) carries no rhythmic information, so it needs UNIFORM_NGRAM_WINDOW=12
intervals (13 notes); mixed-rhythm windows need NGRAM_WINDOW=8 (9 notes).
Generic figuration machinery is whitelisted (checker/figuration_whitelist.py):
low-cardinality windows, monotone runs with repeats and edge tolerance, and
monotone triad arpeggios.

Head rule: HEAD_NGRAM or more consecutive identical intervals (ratios
ignored) between the generated first HEAD_BARS bars and a witness's first
HEAD_BARS bars FAILS regardless of group count -- an opening is identity.

Witness data is computed at runtime from the witness files, never hardcoded.
Pure and deterministic (A005/A008): witnesses scan in sorted order.
"""

from dataclasses import dataclass
from fractions import Fraction
from functools import partial
from typing import Callable, NamedTuple, Sequence

from checker.figuration_whitelist import is_whitelisted
from checker.note_stream_reader import NoteRow, VoiceRows

# Mixed-rhythm quote window: 8 pairs = 9 consecutive notes.
NGRAM_WINDOW: int = 8
# Uniform-rhythm (all ratios 1) quote window: 12 pairs = 13 notes.
UNIFORM_NGRAM_WINDOW: int = 12
# Head rule: >= 6 consecutive identical intervals against a witness head.
HEAD_NGRAM: int = 6
# The head is each voice's first two bars (1-based bars 1..HEAD_BARS).
HEAD_BARS: int = 2
_UNIFORM_RATIO: Fraction = Fraction(1)

# Witness stems sharing a mapped prefix are ONE identity (Bach's own
# transcription of the same movement); every other stem is its own group.
_WITNESS_GROUP_PREFIXES: dict[str, str] = {
    "1256_": "bwv1042+1054",   # Keyboard Concerto BWV1054 =
    "1697_": "bwv1042+1054",   # ... Violin Concerto BWV1042, same movement
}


class IntervalPair(NamedTuple):
    """Semitone interval and exact duration ratio from one note to the next."""
    interval: int
    ratio:    Fraction


Gram = tuple[IntervalPair, ...] | tuple[int, ...]


@dataclass(frozen=True)
class WitnessLocation:
    """Where a gram lives in a witness: file stem, voice, first-note position."""
    witness: str
    voice:   int
    bar:     int
    onset:   Fraction


@dataclass(frozen=True)
class WindowMatch:
    """A generated gram found in the witness index (pairs = gram length)."""
    voice:    int
    bar:      int
    onset:    Fraction
    pairs:    int
    groups:   tuple[str, ...]
    location: WitnessLocation


@dataclass(frozen=True)
class ScanReport:
    """Window-rule outcome: unique-source FAILs vs >=2-group generics."""
    quotes:   tuple[WindowMatch, ...]
    generics: tuple[WindowMatch, ...]


GramIndex = dict[Gram, dict[str, WitnessLocation]]


@dataclass(frozen=True)
class WitnessIndexes:
    """The three witness indexes: 8-pair, 12-pair, and head-interval grams."""
    pair:    GramIndex
    uniform: GramIndex
    head:    GramIndex


def witness_group(stem: str) -> str:
    """The witness identity of a file stem (default: the stem itself)."""
    return next((group for prefix, group in _WITNESS_GROUP_PREFIXES.items()
                 if stem.startswith(prefix)), stem)


def encode_pairs(rows: Sequence[NoteRow]) -> tuple[IntervalPair, ...]:
    """(interval, ratio) from each note to its successor: n rows -> n-1 pairs."""
    return tuple(
        IntervalPair(interval=b.midi - a.midi, ratio=Fraction(b.duration, a.duration))
        for a, b in zip(rows, rows[1:]))


def _is_uniform(window: Sequence[IntervalPair]) -> bool:
    """True when every ratio is 1: straight equal notes, no rhythm signal."""
    return all(pair.ratio == _UNIFORM_RATIO for pair in window)


def _window_grams(rows: Sequence[NoteRow], size: int) -> list[tuple[NoteRow, Gram]]:
    """Every window of `size` pairs, tagged with its first note."""
    pairs: tuple[IntervalPair, ...] = encode_pairs(rows=rows)
    return [(rows[i], pairs[i:i + size]) for i in range(len(pairs) - size + 1)]


def _mixed_grams(rows: Sequence[NoteRow]) -> list[tuple[NoteRow, Gram]]:
    """Fail-eligible mixed-rhythm 8-pair windows (not uniform, not generic)."""
    return [(row, gram) for row, gram in _window_grams(rows=rows, size=NGRAM_WINDOW)
            if not _is_uniform(window=gram)
            and not is_whitelisted(intervals=tuple(p.interval for p in gram))]


def _uniform_grams(rows: Sequence[NoteRow]) -> list[tuple[NoteRow, Gram]]:
    """Fail-eligible uniform-rhythm 12-pair windows (uniform, not generic)."""
    return [(row, gram)
            for row, gram in _window_grams(rows=rows, size=UNIFORM_NGRAM_WINDOW)
            if _is_uniform(window=gram)
            and not is_whitelisted(intervals=tuple(p.interval for p in gram))]


def _head_grams(rows: Sequence[NoteRow]) -> list[tuple[NoteRow, Gram]]:
    """Every HEAD_NGRAM-interval window inside the first HEAD_BARS bars."""
    head: list[NoteRow] = [row for row in rows if row.bar <= HEAD_BARS]
    intervals: tuple[int, ...] = tuple(p.interval for p in encode_pairs(rows=head))
    return [(head[i], intervals[i:i + HEAD_NGRAM])
            for i in range(len(intervals) - HEAD_NGRAM + 1)]


def _index_grams(witnesses: dict[str, VoiceRows],
                 extract: Callable[..., list[tuple[NoteRow, Gram]]]) -> GramIndex:
    """gram -> {group: first location}, scanning witnesses in sorted order."""
    index: GramIndex = {}
    for witness in sorted(witnesses):
        group: str = witness_group(stem=witness)
        for voice, rows in witnesses[witness].items():
            for row, gram in extract(rows=rows):
                by_group: dict[str, WitnessLocation] = index.setdefault(gram, {})
                if group not in by_group:
                    by_group[group] = WitnessLocation(
                        witness=witness, voice=voice, bar=row.bar, onset=row.onset)
    return index


def _scan_grams(voices: VoiceRows, index: GramIndex,
                extract: Callable[..., list[tuple[NoteRow, Gram]]]) -> list[WindowMatch]:
    """Every generated gram found in the index, with its witness group set."""
    out: list[WindowMatch] = []
    for voice, rows in voices.items():
        for row, gram in extract(rows=rows):
            by_group: dict[str, WitnessLocation] | None = index.get(gram)
            if by_group is None:
                continue
            groups: tuple[str, ...] = tuple(sorted(by_group))
            out.append(WindowMatch(voice=voice, bar=row.bar, onset=row.onset,
                                   pairs=len(gram), groups=groups,
                                   location=by_group[groups[0]]))
    return out


def build_witness_indexes(witnesses: dict[str, VoiceRows]) -> WitnessIndexes:
    """All three indexes over the witness corpus, built once."""
    return WitnessIndexes(
        pair=_index_grams(witnesses=witnesses,
                          extract=partial(_window_grams, size=NGRAM_WINDOW)),
        uniform=_index_grams(witnesses=witnesses,
                             extract=partial(_window_grams, size=UNIFORM_NGRAM_WINDOW)),
        head=_index_grams(witnesses=witnesses, extract=_head_grams))


def find_window_matches(voices: VoiceRows, indexes: WitnessIndexes) -> ScanReport:
    """Window rule: unique-source hits FAIL, >=2-group hits are generic."""
    hits: list[WindowMatch] = (
        _scan_grams(voices=voices, index=indexes.pair, extract=_mixed_grams)
        + _scan_grams(voices=voices, index=indexes.uniform, extract=_uniform_grams))
    return ScanReport(quotes=tuple(h for h in hits if len(h.groups) == 1),
                      generics=tuple(h for h in hits if len(h.groups) >= 2))


def find_head_quotes(voices: VoiceRows, indexes: WitnessIndexes) -> list[WindowMatch]:
    """Head rule: any head-gram match FAILS regardless of group count."""
    return _scan_grams(voices=voices, index=indexes.head, extract=_head_grams)
