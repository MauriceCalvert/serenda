"""The spin census's REPORT: the design's headline numbers, read from the checked table, and the diagnostics
the composer never reads (subject_quality_first.md P4). Split from the miner so the tool stays an argv-and-IO
shell (A010) and each module within its size (M008).

`headlines(table)` reads counterpoint.spin_table's checked table, so what is reported is what the library
loads: operation shares over every operation occurrence, the head restated first, unison entries, holds, turning
arpeggios, leap-fill fourths and ascents, sequence steps by direction, and distinct operations per band.
`diagnostics(subjects, h)` re-reads the parse for what the table deliberately does not store: the OTHER
share of notes, operation occurrences per subject, how often the chain changes motion family, and the operation
bigrams -- printed, never written, because the chain is never drawn from the previous operation.
"""
from collections import Counter
from collections.abc import Sequence

from analysis.device.spin_census import parsed_for
from analysis.device.spin_census_params import SpinSubject
from analysis.device.spin_parse import OTHER, merged
from common.constants import SPIN_OPERATIONS
from counterpoint.spin_table import SPIN_BANDS, SpinTable

# The motion FAMILY of each operation, for the diagnostic of how often a chain changes family.
_FAMILY: dict[str, str] = {"run": "step", "neigh": "step", "arp": "leap", "leap_fill": "leap", "osc": "osc",
                           "seq": "restate", "inv": "restate", "retro": "restate", "seq_mod": "restate",
                           "frag": "restate", "seq_new": "sequence"}
_BIGRAMS_SHOWN: int = 12
_FOURTH: int = 3     # a leap of a fourth, in diatonic steps
_K_SHOWN: int = 4    # distinct-operation counts shown one by one; more are pooled as "4+"
_DIGITS: int = 3


def _share(part: float, whole: float) -> float:
    return round(part / whole, _DIGITS) if whole else 0.0


def _pooled_k(counts: dict[int, int]) -> dict[str, float]:
    """Distinct-operation shares, counts past _K_SHOWN pooled as its "+" bucket."""
    pooled: Counter[int] = Counter()
    for k, n in counts.items():
        pooled[min(k, _K_SHOWN)] += n
    return {f"{k}+" if k == _K_SHOWN else str(k): _share(n, sum(counts.values())) for k, n in sorted(pooled.items())}


def headlines(table: SpinTable) -> dict[str, object]:
    """The design's headline numbers for one head length."""
    occurrences: dict[str, int] = {operation: sum(table.entry[operation].values()) for operation in SPIN_OPERATIONS}
    total: int = sum(occurrences.values())
    steps, fill = table.params["seq"]["step"], table.params["leap_fill"]
    held = [table.hold[band] for band in SPIN_BANDS]
    return {
        "operation_share": {v: _share(n, total) for v, n in sorted(occurrences.items(), key=lambda vn: -vn[1])},
        "seq_first_or_only": _share(table.roles["seq"]["only"] + table.roles["seq"]["first"], table.subjects),
        "unison_entry": _share(sum(table.entry[v].get(0, 0) for v in SPIN_OPERATIONS), total),
        "hold": _share(sum(b["held"] for b in held), sum(b["total"] for b in held)),
        "arp_turning": _share(table.params["arp"]["shape"].get("turning", 0),
                              sum(table.params["arp"]["shape"].values())),
        "leap_fill_fourth": _share(fill["leap"].get(_FOURTH, 0), sum(fill["leap"].values())),
        "leap_fill_up": _share(fill["direction"].get("up", 0), sum(fill["direction"].values())),
        "seq_steps": {way: _share(sum(n for s, n in steps.items() if test(s)), sum(steps.values()))
                      for way, test in (("up", lambda s: s > 0), ("down", lambda s: s < 0),
                                        ("same", lambda s: s == 0))},
        "k_by_band": {band: _pooled_k(dict(table.k[band])) for band in SPIN_BANDS},
    }


def diagnostics(subjects: Sequence[SpinSubject], h: int) -> dict[str, object]:
    """What the parse shows and the table does not store."""
    parsed = parsed_for(subjects, h)
    segments = [s for _, parse in parsed for s in parse]
    chains = [merged(parse) for _, parse in parsed]
    pairs = [(a, b) for chain in chains for a, b in zip(chain, chain[1:])]
    bigrams = Counter(pair for chain in chains for pair in zip(["HEAD", *chain], [*chain, "END"]))
    return {
        "other_share_of_notes": _share(sum(s.last - s.first + 1 for s in segments if s.kind == OTHER),
                                       sum(s.last - s.first + 1 for s in segments)),
        "operations_per_subject": _share(sum(1 for s in segments if s.kind != OTHER), len(parsed)),
        "family_change": _share(sum(1 for a, b in pairs if _FAMILY[a] != _FAMILY[b]), len(pairs)),
        "bigrams": [f"{a}>{b} {n}" for (a, b), n in bigrams.most_common(_BIGRAMS_SHOWN)],
    }
