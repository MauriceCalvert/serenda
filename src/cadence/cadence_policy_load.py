"""Cadence-policy loading and validation (finding #0071).

Defensive parse of data/cadences/policy.yaml into the frozen
`CadencePolicy` model -- assume the YAML is faulty. Split out of
`cadence_policy` for M008; `load_policy` is re-exported from
`cadence.cadence_policy` so importers are unchanged.
"""

from pathlib import Path

import yaml

from cadence.cadence_policy_model import (
    CadencePolicy,
    RealisationCandidate,
    TellRule,
)
from common.constants import (
    CADENCE_SLOT_FINAL,
    CADENCE_SLOTS,
    CADENCE_STRENGTH_MAX,
    CADENCE_STRENGTH_MIN,
    CADENCE_TYPES,
)

# ---------------------------------------------------------------------------
# Loading (defensive: assume the YAML is faulty)
# ---------------------------------------------------------------------------

_POLICY_CACHE: dict[str, CadencePolicy] = {}


def load_policy(path: Path) -> CadencePolicy:
    """Load and validate the cadence policy, caching by path."""
    key: str = str(path)
    if key in _POLICY_CACHE:
        return _POLICY_CACHE[key]

    assert path.exists(), f"Cadence policy not found: {path}"
    with path.open(encoding="ascii") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict), f"Cadence policy {path}: top level must be a mapping"

    for required in ("authentic", "by_position", "tells", "realisation"):
        assert required in data, f"Cadence policy {path}: missing top-level key {required!r}"
    assert "slots_by_model" not in data, (
        f"Cadence policy {path}: `slots_by_model` was RETIRED 2026-09-15 (#0375) -- no production code "
        f"read it; a slot is placed by cadence_planner.assign_slot (role and tension). Remove the table."
    )

    authentic: frozenset[str] = frozenset(str(t) for t in data["authentic"])
    by_position: dict[str, tuple[int, tuple[str, ...]]] = _parse_by_position(data["by_position"], path)
    tells: tuple[TellRule, ...] = _parse_tells(data["tells"], path)
    realisation: dict[str, tuple[RealisationCandidate, ...]] = _parse_realisation(data["realisation"], path)

    policy: CadencePolicy = CadencePolicy(
        authentic=authentic,
        by_position=by_position,
        tells=tells,
        realisation=realisation,
    )
    _cross_validate(policy=policy, path=path)
    _POLICY_CACHE[key] = policy
    return policy


def _parse_by_position(
    raw: object, path: Path,
) -> dict[str, tuple[int, tuple[str, ...]]]:
    assert isinstance(raw, dict), f"Cadence policy {path}: by_position must be a mapping"
    out: dict[str, tuple[int, tuple[str, ...]]] = {}
    for slot, entry in raw.items():
        assert slot in CADENCE_SLOTS, (
            f"Cadence policy {path}: unknown slot {slot!r}; known: {sorted(CADENCE_SLOTS)}"
        )
        assert isinstance(entry, dict) and "strength" in entry and "types" in entry, (
            f"Cadence policy {path}: slot {slot!r} needs {{strength, types}}"
        )
        strength: int = int(entry["strength"])
        assert CADENCE_STRENGTH_MIN <= strength <= CADENCE_STRENGTH_MAX, (
            f"Cadence policy {path}: slot {slot!r} strength {strength} out of "
            f"[{CADENCE_STRENGTH_MIN}, {CADENCE_STRENGTH_MAX}]"
        )
        types: tuple[str, ...] = tuple(str(t) for t in entry["types"])
        assert types, f"Cadence policy {path}: slot {slot!r} has no types"
        out[slot] = (strength, types)
    assert CADENCE_SLOT_FINAL in out, (
        f"Cadence policy {path}: by_position must define the {CADENCE_SLOT_FINAL!r} slot "
        f"(every piece closes on it)"
    )
    return out


def _parse_tells(raw: object, path: Path) -> tuple[TellRule, ...]:
    assert isinstance(raw, dict), f"Cadence policy {path}: tells must be a mapping"
    out: list[TellRule] = []
    for name, cond in raw.items():
        assert isinstance(cond, dict) and "min_strength" in cond, (
            f"Cadence policy {path}: tell {name!r} needs a min_strength"
        )
        out.append(TellRule(
            name=str(name),
            min_strength=int(cond["min_strength"]),
            requires_authentic=bool(cond.get("requires_authentic", False)),
            requires_triple=bool(cond.get("requires_triple", False)),
        ))
    return tuple(out)


def _parse_realisation(
    raw: object, path: Path,
) -> dict[str, tuple[RealisationCandidate, ...]]:
    assert isinstance(raw, dict), f"Cadence policy {path}: realisation must be a mapping"
    out: dict[str, tuple[RealisationCandidate, ...]] = {}
    for ctype, candidates in raw.items():
        assert isinstance(candidates, list) and candidates, (
            f"Cadence policy {path}: realisation {ctype!r} must be a non-empty list"
        )
        parsed: list[RealisationCandidate] = []
        for cand in candidates:
            assert isinstance(cand, dict) and "template" in cand, (
                f"Cadence policy {path}: realisation {ctype!r} candidate needs a template"
            )
            parsed.append(RealisationCandidate(
                template=str(cand["template"]),
                requires_tell=(str(cand["requires_tell"]) if "requires_tell" in cand else None),
                min_strength=int(cand.get("min_strength", CADENCE_STRENGTH_MIN)),
                requires_final=bool(cand.get("requires_final", False)),
                requires_major=bool(cand.get("requires_major", False)),
            ))
        out[str(ctype)] = tuple(parsed)
    return out


def _cross_validate(policy: CadencePolicy, path: Path) -> None:
    """Invariants that span tables: every type a slot can emit must be
    renderable and have a reachable default realisation; every required tell
    must be defined."""
    tell_names: frozenset[str] = frozenset(r.name for r in policy.tells)

    for slot, (_strength, types) in policy.by_position.items():
        for t in types:
            assert t in CADENCE_TYPES, (
                f"Cadence policy {path}: slot {slot!r} emits {t!r}, which is not a "
                f"renderable cadence type {sorted(CADENCE_TYPES)} -- wire it only after the "
                f"renderer supports it"
            )
            assert t in policy.realisation, (
                f"Cadence policy {path}: type {t!r} (emitted by slot {slot!r}) has no "
                f"realisation menu"
            )
            last: RealisationCandidate = policy.realisation[t][-1]
            assert (
                last.requires_tell is None
                and last.min_strength <= CADENCE_STRENGTH_MIN
                and not last.requires_final
                and not last.requires_major
            ), (
                f"Cadence policy {path}: realisation {t!r} last candidate must be the ungated "
                f"default (no requires_tell, min_strength {CADENCE_STRENGTH_MIN}, not "
                f"requires_final, not requires_major -- it is the always-reachable fallback in "
                f"either mode); got requires_tell={last.requires_tell!r}, "
                f"min_strength={last.min_strength}, requires_final={last.requires_final}, "
                f"requires_major={last.requires_major}"
            )

    for ctype, candidates in policy.realisation.items():
        for cand in candidates:
            assert cand.requires_tell is None or cand.requires_tell in tell_names, (
                f"Cadence policy {path}: realisation {ctype!r} requires undefined tell "
                f"{cand.requires_tell!r}; defined: {sorted(tell_names)}"
            )
