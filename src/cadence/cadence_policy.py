"""Canonical cadence policy (finding #0071).

The single source of cadence decisions, loaded from data/cadences/policy.yaml
(A003 -- the slot/strength/type/tell tables are rules, so they are data). Three
orthogonal axes:

    1. structure -> slot      `assign_slot` (by is_final / is_medial / tension)
    2. slot -> (strength,type) `cadence_for_slot` (a seeded variant picks type)
    3. type+strength+metre->tells `cadence_tells`; the tells choose the
       realisation template via `realise`.

This replaces the old `cadence_type_for` tension table and the
tension-only `template_for`: the type now varies with the structural slot
(so non-imitative genres no longer collapse to all-PAC), and the
realisation varies with the tells and a seeded variant (so one type -- a
PAC -- realises as several different gestures across a piece and across
seeds), instead of three near-identical fixed formulas.

Everything here is a pure function of the policy data and its arguments;
the planner owns the seed (A005: RNG in the planner, determinism in the
executor). Spec: docs/Tier4_Specs/cadence_planner.md.
"""

import logging
from dataclasses import dataclass
from pathlib import Path

import yaml

from common.constants import (
    CADENCE_OPEN_TENSION,
    CADENCE_PEAK_TENSION,
    CADENCE_SLOT_DOUBLE_BAR,
    CADENCE_SLOT_FINAL,
    CADENCE_SLOT_PHRASE_ANTECEDENT,
    CADENCE_SLOT_PHRASE_EXTENSION,
    CADENCE_SLOT_SECTION_END,
    CADENCE_SLOTS,
    CADENCE_STRENGTH_MAX,
    CADENCE_STRENGTH_MIN,
    CADENCE_TYPES,
)

_logger: logging.Logger = logging.getLogger(__name__)

_PHRYGIAN: str = "PHRYGIAN"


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


# ---------------------------------------------------------------------------
# Loading (defensive: assume the YAML is faulty)
# ---------------------------------------------------------------------------

_POLICY_CACHE: dict[str, CadencePolicy] = {}
_METRES_CACHE: dict[str, dict[str, frozenset[str]]] = {}


def load_policy(path: Path) -> CadencePolicy:
    """Load and validate the cadence policy, caching by path."""
    key: str = str(path)
    if key in _POLICY_CACHE:
        return _POLICY_CACHE[key]

    assert path.exists(), f"Cadence policy not found: {path}"
    with path.open(encoding="ascii") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict), f"Cadence policy {path}: top level must be a mapping"

    for required in ("authentic", "by_position", "slots_by_model", "tells", "realisation"):
        assert required in data, f"Cadence policy {path}: missing top-level key {required!r}"

    authentic: frozenset[str] = frozenset(str(t) for t in data["authentic"])
    by_position: dict[str, tuple[int, tuple[str, ...]]] = _parse_by_position(data["by_position"], path)
    slots_by_model: dict[str, tuple[str, ...]] = _parse_slots_by_model(data["slots_by_model"], path)
    tells: tuple[TellRule, ...] = _parse_tells(data["tells"], path)
    realisation: dict[str, tuple[RealisationCandidate, ...]] = _parse_realisation(data["realisation"], path)

    policy: CadencePolicy = CadencePolicy(
        authentic=authentic,
        by_position=by_position,
        slots_by_model=slots_by_model,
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
    return out


def _parse_slots_by_model(raw: object, path: Path) -> dict[str, tuple[str, ...]]:
    assert isinstance(raw, dict), f"Cadence policy {path}: slots_by_model must be a mapping"
    out: dict[str, tuple[str, ...]] = {}
    for model, slots in raw.items():
        seq: tuple[str, ...] = tuple(str(s) for s in slots)
        for s in seq:
            assert s in CADENCE_SLOTS, (
                f"Cadence policy {path}: model {model!r} lists unknown slot {s!r}"
            )
        assert CADENCE_SLOT_FINAL in seq, (
            f"Cadence policy {path}: model {model!r} must expose the {CADENCE_SLOT_FINAL!r} "
            f"slot (every piece closes)"
        )
        out[str(model)] = seq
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
    """Invariants that span tables: every type a placed slot can emit must be
    renderable and have a reachable default realisation; every required tell
    must be defined."""
    tell_names: frozenset[str] = frozenset(r.name for r in policy.tells)

    placed_slots: set[str] = set()
    for slots in policy.slots_by_model.values():
        placed_slots.update(slots)

    for slot in placed_slots:
        assert slot in policy.by_position, (
            f"Cadence policy {path}: placed slot {slot!r} has no by_position entry"
        )
        _strength, types = policy.by_position[slot]
        for t in types:
            assert t in CADENCE_TYPES, (
                f"Cadence policy {path}: placed slot {slot!r} emits {t!r}, which is not a "
                f"renderable cadence type {sorted(CADENCE_TYPES)} -- wire it only after the "
                f"renderer supports it"
            )
            assert t in policy.realisation, (
                f"Cadence policy {path}: type {t!r} (placed via slot {slot!r}) has no "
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


# ---------------------------------------------------------------------------
# Decisions (pure functions of the policy + the planner's draws)
# ---------------------------------------------------------------------------


def slots_for_model(policy: CadencePolicy, model_name: str) -> tuple[str, ...]:
    """The structural slots this composition_model's form exposes."""
    assert model_name in policy.slots_by_model, (
        f"Cadence policy has no slots for model {model_name!r}; "
        f"known: {sorted(policy.slots_by_model)}"
    )
    return policy.slots_by_model[model_name]


def assign_slot(*, is_final: bool, is_medial: bool, tension: float) -> str:
    """Map a cadence's structural role to its slot. Role-based, not a direct
    type table: a peak-tension interior arrival refuses to close
    (phrase-extension), a low-tension one stays open (phrase-antecedent),
    the middle band closes authentically (section-end)."""
    if is_final:
        return CADENCE_SLOT_FINAL
    if is_medial:
        return CADENCE_SLOT_DOUBLE_BAR
    if tension >= CADENCE_PEAK_TENSION:
        return CADENCE_SLOT_PHRASE_EXTENSION
    if tension < CADENCE_OPEN_TENSION:
        return CADENCE_SLOT_PHRASE_ANTECEDENT
    return CADENCE_SLOT_SECTION_END


def cadence_for_slot(
    *, policy: CadencePolicy, slot: str, variant: int, is_minor: bool,
) -> tuple[int, str]:
    """(target strength, cadence type) for a slot. The seeded variant indexes
    the slot's permitted types; PHRYGIAN is filtered out in major keys."""
    assert slot in policy.by_position, (
        f"slot {slot!r} not in policy.by_position {sorted(policy.by_position)}"
    )
    strength, types = policy.by_position[slot]
    allowed: tuple[str, ...] = tuple(
        t for t in types if is_minor or t != _PHRYGIAN
    )
    assert allowed, (
        f"slot {slot!r} has no major-key cadence type (every slot needs a "
        f"non-PHRYGIAN option); types={types}"
    )
    ctype: str = allowed[variant % len(allowed)]
    return strength, ctype


def cadence_tells(
    *, policy: CadencePolicy, ctype: str, strength: int, is_triple: bool,
) -> tuple[str, ...]:
    """The period ornaments implied by a cadence's type, strength and metre."""
    out: list[str] = []
    for rule in policy.tells:
        if strength < rule.min_strength:
            continue
        if rule.requires_authentic and ctype not in policy.authentic:
            continue
        if rule.requires_triple and not is_triple:
            continue
        out.append(rule.name)
    return tuple(out)


def realise(
    *,
    policy: CadencePolicy,
    ctype: str,
    strength: int,
    tells: tuple[str, ...],
    metre: tuple[int, int],
    variant: int,
    templates_path: Path,
    is_final: bool,
    is_minor: bool,
) -> str:
    """Choose the realisation template: keep the candidates whose gates pass
    and whose template exists for the metre, then pick by the seeded variant.

    The FINAL close has its own gesture(s): a candidate marked `requires_final`
    is reachable ONLY at the final slot, and when the final has any such
    candidate available they are used to the exclusion of the interior menu --
    so the close lands stronger than (and different from) every interior joint
    (catalogue build, cadence_notes.md P1.2). When several requires_final
    candidates are available the seeded variant picks among them, so the final
    VARIES across seeds (P2.1). A `requires_major` candidate is filtered out in
    a minor key (the plain descent finale has no raised leading tone, so minor
    keeps the turn finale -- #0045). Interior cadences never draw a
    requires_final candidate. The ungated, non-final, mode-agnostic default
    (cross-validated as the last candidate) guarantees a non-empty result
    everywhere else."""
    assert ctype in policy.realisation, (
        f"no realisation menu for cadence type {ctype!r}; "
        f"known: {sorted(policy.realisation)}"
    )
    tellset: frozenset[str] = frozenset(tells)
    metre_key: str = f"{metre[0]}/{metre[1]}"
    metres: dict[str, frozenset[str]] = _template_metres(templates_path)

    def _passes(cand: RealisationCandidate) -> bool:
        if cand.requires_tell is not None and cand.requires_tell not in tellset:
            return False
        if strength < cand.min_strength:
            return False
        if cand.requires_major and is_minor:
            return False
        return metre_key in metres.get(cand.template, frozenset())

    if is_final:
        final_avail: list[str] = [
            c.template for c in policy.realisation[ctype]
            if c.requires_final and _passes(c)
        ]
        if final_avail:
            return final_avail[variant % len(final_avail)]

    avail: list[str] = [
        c.template for c in policy.realisation[ctype]
        if not c.requires_final and _passes(c)
    ]
    assert avail, (
        f"no realisation for {ctype!r} at strength {strength}, metre {metre_key}; "
        f"the policy's last candidate must be ungated and metre-complete"
    )
    return avail[variant % len(avail)]


def _template_metres(templates_path: Path) -> dict[str, frozenset[str]]:
    """template name -> the metre keys it defines, cached by path."""
    key: str = str(templates_path)
    if key in _METRES_CACHE:
        return _METRES_CACHE[key]
    assert templates_path.exists(), f"Cadence templates not found: {templates_path}"
    with templates_path.open(encoding="ascii") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict), f"Cadence templates {templates_path}: top level must be a mapping"
    out: dict[str, frozenset[str]] = {}
    for name, entry in data.items():
        assert isinstance(entry, dict), (
            f"Cadence templates {templates_path}: {name!r} must map metre -> spec"
        )
        out[str(name)] = frozenset(str(m) for m in entry)
    _METRES_CACHE[key] = out
    return out
