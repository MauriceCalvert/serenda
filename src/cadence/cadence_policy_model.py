"""Cadence-policy data model (finding #0071).

The frozen dataclasses that carry the policy tables loaded from
data/cadences/policy.yaml. Split out of `cadence_policy` for M008; the
public names are re-exported from `cadence.cadence_policy` so importers are
unchanged.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class TellRule:
    name:                str
    min_strength:        int
    requires_authentic:  bool
    requires_triple:     bool


@dataclass(frozen=True)
class RealisationCandidate:
    template:       str
    requires_tell:  str | None
    min_strength:   int
    requires_final: bool = False   # reachable ONLY at the FINAL slot (P1.2)
    requires_major: bool = False   # reachable ONLY in a major key (P2.1)


@dataclass(frozen=True)
class CadencePolicy:
    authentic:       frozenset[str]
    by_position:     dict[str, tuple[int, tuple[str, ...]]]   # slot -> (strength, types)
    slots_by_model:  dict[str, tuple[str, ...]]
    tells:           tuple[TellRule, ...]
    realisation:     dict[str, tuple[RealisationCandidate, ...]]
