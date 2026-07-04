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

Split for M008 into cohesive siblings, re-exported here so importers are
unchanged:
    - `cadence_policy_model`  -- the frozen dataclasses
    - `cadence_policy_load`   -- defensive YAML loading and validation
    - `cadence_policy_select` -- the pure decision functions
"""

import logging

from cadence.cadence_policy_load import load_policy
from cadence.cadence_policy_model import (
    CadencePolicy,
    RealisationCandidate,
    TellRule,
)
from cadence.cadence_policy_select import (
    assign_slot,
    cadence_for_slot,
    cadence_tells,
    realise,
    slots_for_model,
)

__all__ = [
    "CadencePolicy",
    "RealisationCandidate",
    "TellRule",
    "assign_slot",
    "cadence_for_slot",
    "cadence_tells",
    "load_policy",
    "realise",
    "slots_for_model",
]

_logger: logging.Logger = logging.getLogger(__name__)
