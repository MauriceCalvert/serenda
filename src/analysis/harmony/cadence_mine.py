"""The INTERIOR-CADENCE vocabulary of a slice -- the pure core.

Feeds the interior-cadence confirmation design
(`docs/Tier3_Design/interior_cadence_confirmation.md` S5): HOW Bach confirms an interior key
area -- the cadence TYPE (IAC / HC / PAC / ...), how MANY confirmations per piece, and WHICH
home-relative areas earn one. Mined, not invented, from the corpus's stated interior cadences
(`tCadence`, `is_final = 0`), over the SAME staged population the journey was mined from
(`analysis.io.mined_slice`), so "which movements" has one spelling.

**The under-detection caveat is load-bearing and is stamped into the artifact.** The
`degree-arrival` detector under-fires on ELIDED interior cadences -- it records ~0 in the
two-part inventions despite their known midpoint dominant cadence (BWV 772: a G-major area at
confidence 0.17, zero cadence detected). So every count here is a LOWER BOUND. This mine
characterises the SHAPE of Bach's interior confirmation (what TYPE, and on WHICH area), which is
robust to that under-count; it does NOT claim a per-arrival confirmation RATE, which is not.

Pure over tuples the thin DB reader (`tools/mine_interior_cadence.py`) pulls; reuses
`journey_mine`'s home-relative tokeniser rather than a hand-rolled `(root - tonic) % 12`.
"""
from __future__ import annotations

import statistics
from collections import Counter

from analysis.harmony.journey_mine import parse_key, roman

# The corpus's closed interior-cadence TYPE set (`tCadence.type`). An unknown value is refused,
# never pooled: the corpus and this mine must agree on the vocabulary, and a silent fold would
# hide a schema drift. `unknown` is the corpus's OWN bucket for an unclassified arrival, distinct
# from a type this mine failed to anticipate.
CADENCE_TYPES: tuple[str, ...] = (
    "PAC", "IAC", "HC", "Phrygian", "deceptive", "plagal", "unknown",
)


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
        assert ctype in CADENCE_TYPES, (
            f"cadence type {ctype!r} at bar {bar} is outside the closed set {CADENCE_TYPES}; "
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
