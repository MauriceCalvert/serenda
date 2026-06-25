"""The contrapuntal-function schedule — builder, validators, and the function
profile loader (the function/role layer of the Texture axis,
docs/Tier3_Design/contrapuntal_function_model.md §3.1-§3.2).

The schedule (`common.domain.FunctionSchedule`) assigns every voice a
contrapuntal function per phrase. It is drawn in the PLANNER (A005 — choosing
among legal tables is the decision) and replayed deterministically in the
executor. This module owns:

- `load_function_profiles` — the declarative per-function profile data
  (data/texture/functions.yaml, A003), validated against the normative
  vocabulary `FUNCTIONS` so data and constant cannot drift.
- `default_function_schedule` — the F1 DEFAULT strategy that reproduces
  today's assignment: the lead voice (from the entry/lead layer) leads each
  phrase, every other voice follows. No walking/filler — the legacy texture
  had no continuo-foundation role — so when the executor reads only the lead
  (F1 is inert) the output is byte-identical.
- `validate_function_schedule` — the CONTEXTUAL hard constraints (§3.2) that
  the universal `FunctionSchedule.__post_init__` invariants do not cover: a
  harmonic foundation present every phrase (consort-scoped), and no global
  re-deal between adjacent phrases (the staggered-handoff rule, FD-7). A
  falsifiable gate, returned as a list of violation messages (empty = legal).

F1 is inert: this module is not yet called from the live plan() path; the
consort path consumes it in F2.
"""
from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import yaml

from common.constants import (
    FOLLOWER_FUNCTION,
    FOUNDATION_FUNCTIONS,
    FUNCTIONS,
    FUNCTIONS_PATH,
    LEAD_FUNCTION,
)
from common.domain import FunctionSchedule


def load_function_profiles(path: Path = FUNCTIONS_PATH) -> dict[str, dict]:
    """The per-function profiles (realiser key + thematic flag) from
    data/texture/functions.yaml (A003). Asserts the profile keys are exactly
    the normative vocabulary `FUNCTIONS`, so the data and the constant cannot
    drift — a function added to one without the other is caught at load."""
    assert path.exists(), (
        f"function profile data missing: {path}. The Texture function layer "
        f"needs data/texture/functions.yaml (contrapuntal_function_model.md)."
    )
    with path.open(encoding="utf-8") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict) and "functions" in data, (
        f"{path}: expected a mapping with a top-level 'functions' key, "
        f"got {type(data).__name__}"
    )
    profiles: object = data["functions"]
    assert isinstance(profiles, dict), (
        f"{path}: 'functions' must be a mapping function-name -> profile"
    )
    names: set[str] = set(profiles)
    assert names == set(FUNCTIONS), (
        f"{path}: function profiles {sorted(names)} do not match the "
        f"normative vocabulary {sorted(FUNCTIONS)} — data and "
        f"common.constants.FUNCTIONS have drifted (A003)"
    )
    for name, profile in profiles.items():
        assert isinstance(profile, dict) and "realiser" in profile, (
            f"{path}: function {name!r} profile must declare a 'realiser' key"
        )
        assert "thematic" in profile, (
            f"{path}: function {name!r} profile must declare a 'thematic' flag"
        )
    return profiles


def default_function_schedule(
    *,
    voice_count: int,
    lead_per_phrase: Sequence[int],
) -> FunctionSchedule:
    """The F1 default (inert) schedule reproducing today's assignment: voice
    `lead_per_phrase[p]` leads phrase `p`, every other voice follows.

    `lead_per_phrase` is the lead voice for each phrase — the phrase-grid
    projection of the entry/lead layer (e.g. a `LeadSchedule` order replayed
    over the phrases). The resulting schedule's `lead_order()` reproduces it
    exactly, so the function layer subsumes the lead concept without changing
    what a lead-only executor reads (byte-identical, F1)."""
    assert voice_count > 0, f"voice_count must be positive, got {voice_count}"
    assert lead_per_phrase, "lead_per_phrase must have at least one phrase"
    for p, lead in enumerate(lead_per_phrase):
        assert 0 <= lead < voice_count, (
            f"lead_per_phrase[{p}] = {lead} is not a voice in "
            f"[0, {voice_count})"
        )
    table: tuple[tuple[str, ...], ...] = tuple(
        tuple(
            LEAD_FUNCTION if v == lead else FOLLOWER_FUNCTION
            for v in range(voice_count)
        )
        for lead in lead_per_phrase
    )
    return FunctionSchedule(table=table)


def validate_function_schedule(
    schedule: FunctionSchedule,
    *,
    lowest_active_slot: int,
    require_foundation: bool,
) -> list[str]:
    """The contextual §3.2 hard constraints, as a falsifiable gate. Returns a
    violation message per breach; an empty list means legal. (The universal
    invariants — rectangular, known functions, exactly one lead — are asserted
    in `FunctionSchedule.__post_init__` and never reach here.)

    - **foundation present** (when `require_foundation`): every phrase must
      hold a foundation function (walking / filler) in the lowest active slot
      — the #0081/#0079 consort-floor guard. `lowest_active_slot` is static
      (FD-2: the bottom of the SATB ladder = the highest voice index).
    - **no global re-deal** (always): between adjacent phrases, change is
      confined to a single lead handoff plus at most one other voice (FD-7).
      A wholesale re-shuffle is forbidden — it reads as a blocky sectional
      change rather than a conversational handoff."""
    assert 0 <= lowest_active_slot < schedule.voice_count, (
        f"lowest_active_slot {lowest_active_slot} is not a voice in "
        f"[0, {schedule.voice_count})"
    )
    violations: list[str] = []

    if require_foundation:
        for p in range(schedule.phrase_count):
            floor: str = schedule.function_for(
                voice=lowest_active_slot, phrase_index=p,
            )
            if floor not in FOUNDATION_FUNCTIONS:
                violations.append(
                    f"phrase {p}: lowest slot (voice {lowest_active_slot}) is "
                    f"{floor!r}, not a foundation function "
                    f"{sorted(FOUNDATION_FUNCTIONS)} — the consort loses its "
                    f"bass floor (#0081/#0079)"
                )

    for p in range(1, schedule.phrase_count):
        violations.extend(redeal_violations(
            prev=schedule.table[p - 1], cur=schedule.table[p], phrase=p,
        ))
    return violations


def redeal_violations(
    *,
    prev: tuple[str, ...],
    cur: tuple[str, ...],
    phrase: int,
) -> list[str]:
    """The staggered-handoff check for one phrase boundary (FD-7) — the single
    source of the §3.2 staggered rule, shared by `validate_function_schedule`
    (which reports it) and the preference DP (which filters transitions on it).
    A coordinated lead handoff (the lead leaving one voice and arriving at
    another) is ONE sanctioned event; outside it at most one further voice may
    change. More than that is a global re-deal."""
    changed: list[int] = [v for v in range(len(cur)) if prev[v] != cur[v]]
    old_lead: int = prev.index(LEAD_FUNCTION)
    new_lead: int = cur.index(LEAD_FUNCTION)
    handoff: set[int] = {old_lead, new_lead} if old_lead != new_lead else set()
    extra: list[int] = [v for v in changed if v not in handoff]
    if len(extra) <= 1:
        return []
    return [
        f"phrase {phrase - 1}->{phrase}: {len(extra)} voices change beyond "
        f"the lead handoff (voices {extra}) — a global re-deal, not a "
        f"staggered handoff (FD-7); at most one voice may change outside the "
        f"handoff"
    ]
