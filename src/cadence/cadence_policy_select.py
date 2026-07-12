"""Cadence-policy decisions (finding #0071).

Pure functions of the policy data and the planner's seeded draws: slot
assignment, slot -> (strength, type), type -> tells, and the realisation
template choice. Split out of `cadence_policy` for M008; the public names
are re-exported from `cadence.cadence_policy` so importers are unchanged.

The planner owns the seed (A005: RNG in the planner, determinism in the
executor).
"""

from pathlib import Path

import yaml

from cadence.cadence_policy_model import CadencePolicy, RealisationCandidate
from common.constants import (
    CADENCE_OPEN_TENSION,
    CADENCE_PEAK_TENSION,
    CADENCE_SLOT_DOUBLE_BAR,
    CADENCE_SLOT_FINAL,
    CADENCE_SLOT_PHRASE_ANTECEDENT,
    CADENCE_SLOT_PHRASE_EXTENSION,
    CADENCE_SLOT_SECTION_END,
)

_PHRYGIAN: str = "PHRYGIAN"

_METRES_CACHE: dict[str, dict[str, frozenset[str]]] = {}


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
    force_template: str | None = None,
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
    everywhere else.

    `force_template` lets a composition_model PIN its final gesture (the
    ritornello's grand tutti close is fixed grammar, not a seed-varied draw,
    finding #0148) -- but only among this type's legal candidates for the
    strength/metre/mode/slot, so a model can never smuggle in a template the
    policy would not itself draw. It suppresses the seeded pick, nothing else."""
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

    final_avail: list[str] = (
        [c.template for c in policy.realisation[ctype]
         if c.requires_final and _passes(c)]
        if is_final else []
    )
    avail: list[str] = [
        c.template for c in policy.realisation[ctype]
        if not c.requires_final and _passes(c)
    ]

    if force_template is not None:
        legal: frozenset[str] = frozenset(final_avail) | frozenset(avail)
        assert force_template in legal, (
            f"forced cadence template {force_template!r} is not a legal {ctype} "
            f"candidate at strength {strength}, metre {metre_key} "
            f"(is_final={is_final}, is_minor={is_minor}); legal: {sorted(legal)}"
        )
        return force_template

    if final_avail:
        return final_avail[variant % len(final_avail)]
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
