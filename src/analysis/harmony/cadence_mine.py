"""The INTERIOR-CADENCE vocabulary of a slice -- the pure core.

Feeds the interior-cadence confirmation design
(`docs/Tier3_Design/interior_cadence_confirmation.md` S5): HOW Bach confirms an interior key
area -- the cadence TYPE (IAC / HC / PAC / ...), how MANY confirmations per piece, and WHICH
home-relative areas earn one. Mined, not invented, from the corpus's stated interior cadences
(`tCadence`, `is_final = 0`), over the SAME staged population the journey was mined from
(`analysis.io.mined_slice`), so "which movements" has one spelling.

**The under-detection caveat is load-bearing and is stamped into the artifact.** An interior
arrival is the union of the detector's ARREST arm (a strong-beat repose) and its ELIDED arm
(#0326, `corpus.tools.canonical.interpret_cadence_scan`). The arrest arm alone recorded ~0 in the
two-part inventions; since #0326, 11 of the 15 carry a raw interior cadence (BWV 772: its bar-7
PAC in G). The elided arm is PAC-only by design, so an imperfect or half close spun through
without a repose is still counted by neither arm: every count here is a LOWER BOUND, and in a
running texture the type mix leans toward PAC. This mine characterises the SHAPE of Bach's
interior confirmation (what TYPE, and on WHICH area); it does NOT claim a per-arrival
confirmation RATE, which the under-count would falsify.

Pure over tuples the thin DB reader (`tools/research/mine_interior_cadence.py`) pulls; reuses
`journey_mine`'s home-relative tokeniser rather than a hand-rolled `(root - tonic) % 12`.
"""
from __future__ import annotations

import statistics
from collections import Counter

from analysis.harmony.journey_mine import parse_key, roman
from common.constants import CORPUS_CADENCE_TYPES

# The corpus's closed interior-cadence TYPE set is `common.constants.CORPUS_CADENCE_TYPES`
# (homed there because the planner's seam-grade table reads it too, and may not import `analysis`).


def home_relative(*, home_key: str, cadence_key: str) -> str:
    """The home-relative roman token for a cadence's key: a cadence in G under a C home is "V", in
    A minor "vi". Reuses `journey_mine.roman` (the corpus's own degree functions), cased by the
    cadence key's own mode."""
    home_pc, home_mode = parse_key(key=home_key)
    key_pc, key_mode = parse_key(key=cadence_key)
    return roman(root_pc=key_pc, tonic_pc=home_pc, tonic_mode=home_mode, token_mode=key_mode)


def movement_cadences(
    *, home_key: str, rows: list[tuple[int, str, int, str, float]],
) -> list[tuple[int, str, int, str]]:
    """One movement's interior cadences as `(bar, type, strength, home_token)`. `rows` is
    `(bar, type, strength, key, confidence)` in bar order; external data, so the type is checked
    against the closed set and the confidence is the caller's threshold, already applied."""
    out: list[tuple[int, str, int, str]] = []
    for bar, ctype, strength, key, _conf in rows:
        assert ctype in CORPUS_CADENCE_TYPES, (
            f"cadence type {ctype!r} at bar {bar} is outside the closed set {CORPUS_CADENCE_TYPES}; "
            f"the corpus and this mine disagree about the vocabulary")
        out.append(
            (bar, ctype, int(strength), home_relative(home_key=home_key, cadence_key=key)))
    return out


def aggregate(*, per_movement: list[tuple[str, list[tuple[int, str, int, str]]]]) -> dict:
    """The interior-cadence vocabulary across the slice. `per_movement` is
    `[(work, cadences), ...]`; a movement with no interior cadence contributes an empty list (it
    is a real datum -- the piece Bach did NOT punctuate interiorly), so `per_piece` counts it."""
    assert per_movement, "no movements to aggregate"
    type_counts: Counter = Counter()
    token_counts: Counter = Counter()
    strength_counts: Counter = Counter()
    type_by_token: dict[str, Counter] = {}
    for _work, cadences in per_movement:
        for _bar, ctype, strength, token in cadences:
            type_counts[ctype] += 1
            token_counts[token] += 1
            strength_counts[strength] += 1
            type_by_token.setdefault(token, Counter())[ctype] += 1
    counts: list[int] = [len(cadences) for _work, cadences in per_movement]
    per_piece: dict[str, float] = {
        "median_low": statistics.median_low(counts),
        "mean": sum(counts) / len(counts),
        "min": min(counts), "max": max(counts),
        "zero_pieces": sum(1 for c in counts if c == 0),
    }
    return {
        "type_counts": type_counts,
        "token_counts": token_counts,
        "strength_counts": strength_counts,
        "type_by_token": type_by_token,
        "per_piece": per_piece,
        "n_cadences": sum(type_counts.values()),
        "n_movements": len(per_movement),
    }
