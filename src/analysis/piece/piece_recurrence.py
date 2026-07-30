"""Bar-level self-similarity: the engine that finds a piece's reuse without being
told what to look for.

A bar's signature is its rhythm and its melodic shape, stripped of absolute pitch:
`(slot within the bar, semitones from the bar's first note)` per stream. Two bars
match when their signatures are equal; the pitch difference between their first notes
is the transposition. Four relations are reported, in decreasing strength:

  literal     -- identical pitches, same stream (the material is simply restated)
  transposed  -- identical shape at a constant offset, same stream
  exchanged   -- the streams have swapped material (invertible counterpoint)
  loose       -- shape matches only modulo the octave (a restatement that re-registers
                 one leap). Reported separately because it is weaker evidence.

Run over BWV 855 this recovers, unprompted: all nine subject entries, the two episode
models and their reuse (one voice-exchanged at a fifth, one byte-literal nineteen bars
later), the sequence step inside each episode, and both octave passages.

Known limit: matching is bar-anchored, so a restatement straddling a barline is
invisible. Widening to a sliding window is the obvious extension and is deliberately
NOT done here -- a bar-anchored report is what stays legible.
"""
from __future__ import annotations

from dataclasses import dataclass

from analysis.io.corpus_reader import Row

MIN_NOTES = 4      # below this a bar's shape matches too much to mean anything
_OCTAVE = 12

Signatures = dict[int, dict[str, tuple[tuple[int, int], ...]]]
BarStreams = dict[int, dict[str, list[Row]]]


@dataclass(frozen=True)
class Recall:
    kind: str                  # literal | transposed | exchanged | loose
    bar_a: int
    bar_b: int
    shifts: tuple[int, ...]    # semitones bar_a -> bar_b, by sorted stream name


def bar_streams(rows: list[Row], bar_len: float) -> BarStreams:
    """{bar: {stream: its notes, in onset order}} over already-rebarred rows."""
    assert bar_len > 0, f"bar_streams: bar_len must be > 0 whole notes, got {bar_len!r}"
    out: BarStreams = {}
    for r in sorted(rows, key=lambda r: (r.offset, -r.midi)):
        out.setdefault(r.bar, {}).setdefault(r.track, []).append(r)
    return out


def signature(notes: list[Row], bar_start: float, grid: float,
              *, fold: bool = False) -> tuple[tuple[int, int], ...]:
    """A stream's shape in one bar: (slot, semitones from its first note). `fold`
    reduces the pitch component modulo the octave, tolerating a restatement that
    displaces one note by an octave."""
    base = notes[0].midi
    return tuple((int(round((n.offset - bar_start) / grid)),
                  (n.midi - base) % _OCTAVE if fold else n.midi - base)
                 for n in notes)


def _sigs(bars: BarStreams, bar_len: float, grid: float, *, fold: bool) -> Signatures:
    """Signatures per bar, dropping streams too sparse to carry evidence."""
    return {b: {t: signature(ns, (b - 1) * bar_len, grid, fold=fold)
                for t, ns in streams.items() if len(ns) >= MIN_NOTES}
            for b, streams in bars.items()}


def _same_voice(a: dict[str, tuple], b: dict[str, tuple], bars: BarStreams,
                ba: int, bb: int) -> "Recall | None":
    """Both bars present the same streams carrying the same shapes. Per-stream
    shifts may DIFFER (two voices can restate at different octaves -- the two octave
    bars of BWV 855 do exactly that), so every shift is reported."""
    if not a or set(a) != set(b) or any(a[t] != b[t] for t in a):
        return None
    shifts = tuple(bars[bb][t][0].midi - bars[ba][t][0].midi for t in sorted(a))
    return Recall(kind="literal" if set(shifts) == {0} else "transposed",
                  bar_a=ba, bar_b=bb, shifts=shifts)


def _exchanged(a: dict[str, tuple], b: dict[str, tuple], bars: BarStreams,
               ba: int, bb: int) -> "Recall | None":
    """The two streams have traded material. Defined only for a two-stream texture;
    with more streams 'exchange' is not a single relation and is not guessed at."""
    if len(a) != 2 or set(a) != set(b):
        return None
    one, two = sorted(a)
    if a[one] != b[two] or a[two] != b[one]:
        return None
    return Recall(kind="exchanged", bar_a=ba, bar_b=bb,
                  shifts=(bars[bb][two][0].midi - bars[ba][one][0].midi,
                          bars[bb][one][0].midi - bars[ba][two][0].midi))


def _match(exact: Signatures, loose: Signatures, bars: BarStreams,
           ba: int, bb: int) -> "Recall | None":
    """The strongest relation between two bars, or None. Exact shape first; the
    octave-folded pass only runs when the exact one found nothing, and its verdict
    is downgraded to `loose` so the weaker evidence is never mistaken for the
    stronger."""
    strict = (_same_voice(exact[ba], exact[bb], bars, ba, bb)
              or _exchanged(exact[ba], exact[bb], bars, ba, bb))
    if strict is not None:
        return strict
    folded = (_same_voice(loose[ba], loose[bb], bars, ba, bb)
              or _exchanged(loose[ba], loose[bb], bars, ba, bb))
    return None if folded is None else Recall(
        kind="loose", bar_a=ba, bar_b=bb, shifts=folded.shifts)


def recalls(rows: list[Row], *, bar_len: float, grid: float) -> list[Recall]:
    """Every matching bar pair, strongest relation per pair, in bar order."""
    bars = bar_streams(rows, bar_len)
    exact = _sigs(bars, bar_len, grid, fold=False)
    loose = _sigs(bars, bar_len, grid, fold=True)
    ordered = sorted(b for b in exact if exact[b])
    found = [_match(exact, loose, bars, ba, bb)
             for i, ba in enumerate(ordered) for bb in ordered[i + 1:]]
    return [r for r in found if r is not None]
