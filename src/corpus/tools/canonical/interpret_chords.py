"""Chord scoring by duration-weighted pitch-class template matching (Tier 2, T2).

Rewritten for the beat-windowed identifier (harmonic_grammar_campaign.md section 5.7). The
retired scorer (`best_chord`) matched the INSTANTANEOUS pitch-class set of a salami slice by
plain Jaccard fit -- memoryless, unweighted, and tie-broken by template iteration order -- which
over-segmented BWV 846/1 to 8.37 spans/bar and named a chord per passing sonority (section 5.6's
root cause). What replaces it scores a duration-weighted pitch-class PROFILE:

    precision = the share of the profile's mass the template explains   (weighted)
    recall    = the share of the template's members actually present    (unweighted)
    score     = precision * recall

so a sixteenth passing tone cannot outvote a half-note chord tone, and a dyad cannot reach 1.0
against a triad. The ROOT and the QUALITY are decided separately -- `call_root` per window,
`best_quality` once over a merged same-root run -- because on a sparse profile the two templates
sharing a root tie exactly and the tie must not fall to iteration order (section 5.7, element 4).
Sparse profiles score low honestly; the caller withholds rather than guessing (element 6).

Also home to the chord-in-key semantics (`function`, `inversion`; moved here from
`interpret_harmony` under M008): what a chord IS and what it MEANS in a local key are one
subject, while the identifier that decides where chords sit is another. Function is tonic /
predominant / dominant / tonicisation -- never roman numerals (L008/L009) -- and a `dominant`
label REQUIRES the local leading tone, so the faithfulness gate holds by construction.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from corpus.tools.canonical.decorate_music import degree

# quality -> pitch-class offsets from the root. Triads before sevenths so a bare triad
# is not over-explained as a seventh; deterministic iteration order.
_TEMPLATES: tuple[tuple[str, frozenset[int]], ...] = (
    ("major", frozenset({0, 4, 7})),
    ("minor", frozenset({0, 3, 7})),
    ("diminished", frozenset({0, 3, 6})),
    ("augmented", frozenset({0, 4, 8})),
    ("dom7", frozenset({0, 4, 7, 10})),
    ("minor7", frozenset({0, 3, 7, 10})),
    ("halfdim7", frozenset({0, 3, 6, 10})),
    ("dim7", frozenset({0, 3, 6, 9})),
    ("major7", frozenset({0, 4, 7, 11})),
)
_BY_QUALITY: dict[str, frozenset[int]] = dict(_TEMPLATES)
# The quality vocabulary, taken FROM the template table rather than restated: the certify field
# rule for tHarmony.quality is built from this, so adding a template extends the gate instead of
# quietly falling outside it.
QUALITIES: frozenset[str] = frozenset(_BY_QUALITY)
_TONIC_DEG = frozenset({1, 3, 6})
_PREDOM_DEG = frozenset({2, 4})
_DOM_QUAL = frozenset({"major", "dom7"})
_LT_QUAL = frozenset({"diminished", "dim7", "halfdim7", "dom7"})
# Every label `function` can return -- the certify field rule is built from this set.
FUNCTIONS: frozenset[str] = frozenset({"tonic", "predominant", "dominant", "tonicisation",
                                      "other"})
# Two float scores computed over the same masses in a different summation order may differ in
# the last bit; a tie test at exact equality would then be seed-shaped noise.
_TIE_EPS = 1e-9


@dataclass(frozen=True)
class RootCall:
    """The best root for a profile, with the evidence a withholding rule needs.

    `score` is the best score over all qualities AT `root_pc`; `rival` is the best score at
    any OTHER root. The caller decides whether the gap clears its margin -- this module only
    reports the arithmetic, so the withholding policy lives in exactly one place
    (`interpret_harmony`)."""
    root_pc: int
    score: float
    rival: float


def chord_pcs(root_pc: int, quality: str) -> frozenset[int]:
    """The pitch classes of a chord rooted at ``root_pc`` (for function/LT checks)."""
    assert quality in _BY_QUALITY, f"unknown chord quality {quality!r}"
    return frozenset((p + root_pc) % 12 for p in _BY_QUALITY[quality])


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


def score(profile: Mapping[int, float], root_pc: int, quality: str) -> float:
    """Weighted precision x unweighted recall of one template against a pc-mass profile."""
    template = chord_pcs(root_pc, quality)
    total = sum(profile.values())
    assert total > 0, "score over an empty profile -- the caller filters silent windows"
    hit = sum(mass for pc, mass in profile.items() if pc in template)
    present = sum(1 for pc in template if profile.get(pc, 0.0) > 0.0)
    return (hit / total) * (present / len(template))


def call_root(profile: Mapping[int, float]) -> RootCall | None:
    """The best-scoring root over all qualities, or None for an empty profile.

    An exact tie between roots is NOT resolved here: it is reported as ``rival == score``
    (within float noise) and the caller withholds -- resolving it would re-commit the
    template-iteration-order defect this rewrite exists to retire. The nominal `root_pc` on
    a tie is the lowest root, stated so the report is deterministic, never trusted."""
    if not profile:
        return None
    per_root = [max(score(profile, root, quality) for quality, _ in _TEMPLATES)
                for root in range(12)]
    best_root = max(range(12), key=lambda r: (per_root[r], -r))
    rival = max(per_root[r] for r in range(12) if r != best_root)
    return RootCall(root_pc=best_root, score=per_root[best_root], rival=rival)


def best_quality(profile: Mapping[int, float], root_pc: int) -> tuple[str, float, bool]:
    """(quality, score, tied) for a FIXED root over a merged span's profile.

    Decided once per root run (section 5.7, element 4): on a beat where the third is absent,
    dom7 and minor7 tie exactly, and per-window argmax alternated them by iteration order --
    the first simulation's `D dom7 / D minor7 / D dom7 / D minor7` bar. Over the whole run the
    third is normally present somewhere and the tie vanishes. Where it never is, the quality
    is genuinely under-determined: the winner is the first template in declared order and
    ``tied`` says so, so the pass can COUNT the arbitrariness instead of hiding it."""
    scored = [(score(profile, root_pc, quality), quality) for quality, _ in _TEMPLATES]
    top, winner = max(scored, key=lambda s: s[0])
    tied = sum(1 for s, _ in scored if s >= top - _TIE_EPS) > 1
    return winner, top, tied
