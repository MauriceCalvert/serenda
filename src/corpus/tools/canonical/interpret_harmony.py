"""Harmonic grid: chord spans + function over the Tier-1 slices (Tier 2, T2).

Ported from the retired `analysis/interpret/harmony.py`; only its imports changed, since it
reads `tSlice` rows (offset, pitch-class set, bass) and those are about pitch and time, not
about which line a note belongs to -- the voice->stream re-key does not reach here.

Consecutive slices sharing a (root, quality) coalesce into a chord span; the span takes its
function from the LOCAL key (from ``tKeyArea``). Function is tonic / predominant / dominant /
tonicisation -- never roman numerals (L008/L009). A span is only labelled ``dominant`` when the
chord actually contains the local leading tone (a major/dom7 on degree 5, or a
diminished/seventh on degree 7), so the faithfulness gate holds by construction. Pure +
deterministic given the slices and the key.
"""
from __future__ import annotations

from dataclasses import dataclass

from corpus.tools.canonical.decorate_music import degree
from corpus.tools.canonical.interpret_chords import best_chord, chord_pcs

_TONIC_DEG = frozenset({1, 3, 6})
_PREDOM_DEG = frozenset({2, 4})
_DOM_QUAL = frozenset({"major", "dom7"})
_LT_QUAL = frozenset({"diminished", "dim7", "halfdim7", "dom7"})
# Every label `function` can return -- the certify field rule is built from this set.
FUNCTIONS: frozenset[str] = frozenset({"tonic", "predominant", "dominant", "tonicisation",
                                       "other"})


@dataclass(frozen=True)
class ChordSpan:
    onset: float
    span: float
    root_pc: int
    quality: str
    bass_pc: int
    confidence: float


def inversion(root_pc: int, bass_pc: int) -> int:
    """0 root position, 1 first (third in bass), 2 second (fifth), 3 (seventh)."""
    iv = (bass_pc - root_pc) % 12
    return {0: 0}.get(iv, 1 if iv in (3, 4) else 2 if iv in (6, 7, 8) else 3)


def function(root_pc: int, quality: str, tonic_pc: int, mode: str) -> str:
    """tonic | predominant | dominant | tonicisation | other, in the local key.

    A ``dominant`` label REQUIRES the chord to contain the local leading tone (tonic + 11) --
    so in minor a diminished chord on the natural subtonic (which lacks the raised 7th) is not
    mislabelled dominant. The validator then holds by construction."""
    interval = (root_pc - tonic_pc) % 12
    has_lt = (tonic_pc - 1) % 12 in chord_pcs(root_pc, quality)
    # dominant by ROOT INTERVAL (mode-independent): V on the fifth, vii-dim on the leading
    # tone -- both must actually contain the leading tone.
    if has_lt and interval == 7 and quality in _DOM_QUAL:
        return "dominant"
    if has_lt and interval == 11 and quality in _LT_QUAL:
        return "dominant"
    deg, infl = degree(root_pc, tonic_pc, mode)
    if infl != 0:
        return "tonicisation" if quality in _DOM_QUAL else "other"
    if deg in _TONIC_DEG:
        return "tonic"
    if deg in _PREDOM_DEG:
        return "predominant"
    return "other"


def segment(slices: list[tuple[float, frozenset[int], int]]) -> list[ChordSpan]:
    """Merge consecutive slices (offset, pitch-classes, bass_pc) sharing a chord into spans.
    Slices whose set names no chord are dropped (rests / too-ambiguous)."""
    named: list[tuple[float, int, str, int, float]] = []
    for offset, pcs, bass in slices:
        chord = best_chord(pcs)
        if chord is not None:
            named.append((offset, chord[0], chord[1], bass, chord[2]))
    out: list[ChordSpan] = []
    for i, (offset, root, quality, bass, fit) in enumerate(named):
        if out and out[-1].root_pc == root and out[-1].quality == quality:
            continue                                 # extend the current span
        end = named[i + 1][0] if i + 1 < len(named) else offset
        out.append(ChordSpan(onset=offset, span=round(max(end - offset, 0.0), 6),
                             root_pc=root, quality=quality, bass_pc=bass, confidence=fit))
    return _close_spans(out, named)


def _close_spans(spans: list[ChordSpan], named: list) -> list[ChordSpan]:
    """Set each span's duration to reach the next DISTINCT span's onset."""
    fixed: list[ChordSpan] = []
    for i, s in enumerate(spans):
        end = spans[i + 1].onset if i + 1 < len(spans) else (named[-1][0] if named else s.onset)
        fixed.append(ChordSpan(s.onset, round(max(end - s.onset, 0.0), 6),
                               s.root_pc, s.quality, s.bass_pc, s.confidence))
    return fixed
