"""The contrapuntal-function preference brain — the planner that draws a
seed-varied, legal, musical FunctionSchedule (the function/role layer of the
Texture axis, docs/Tier3_Design/contrapuntal_function_model.md §3.3).

Three separable parts, each unit-testable on its own:

1. `load_function_preferences` — the declarative rule data
   (data/texture/function_preferences.yaml, A003): weighted deltas keyed by
   plan-time signals, plus the bucketing thresholds.
2. signal extraction — `extract_phrase_signals` reads the per-phrase signals
   off the plan (harmonic-motion rate, harmony-static, cadential, tension);
   `entries_begin_map` reads which voice begins an entry in which phrase. The
   continuous signals are bucketed by the YAML thresholds.
3. the brain — `plan_function_schedule` runs a constrained sequence DP (the
   Viterbi shape, viterbi_design.md) over the legal per-phrase assignments:
   node scores from the per-cell rule deltas, transitions filtered by the
   §3.2 staggered-handoff hard constraint, the seed tiebreaking among optimal
   survivors (A005). The result is a FunctionSchedule validated against §3.2.

This module is the consort path's schedule source. The keyboard/duet path
keeps `function_schedule.default_function_schedule` (byte-identical). F2 keeps
this brain off the live render path (it is consumed in F4); these are pure
functions, exercised by fixtures one-per-rule-family.
"""
from __future__ import annotations

import itertools
import math
import random
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from common.constants import (
    FOUNDATION_FUNCTIONS,
    FUNCTIONS,
    FUNCTION_PREFERENCES_PATH,
    LEAD_FUNCTION,
)
from common.domain import DramaturgicArc, EntrySpec, FunctionSchedule, HarmonicGrid
from planner.arc_planner import tension_at
from planner.function_schedule import (
    default_function_schedule,
    redeal_violations,
    validate_function_schedule,
)

# Two scores within this of the best are a tie the seed breaks (A005). Kept
# tiny (exact ties only) for determinism clarity; a wider near-optimal band is
# an F6 tuning lever (design §6).
_TIE_EPS: float = 1e-9

# The signal vocabulary a rule's `when` clause may key on (§3.3). A rule that
# names anything outside this is an authoring error, caught at load.
SIGNAL_KEYS: frozenset[str] = frozenset({
    "harmonic_motion", "harmony_static", "is_cadential", "tension",
    "entry_begins", "foreground", "inner", "lowest_active",
    "led_prev", "adjacent_to_lead",
})
_MOTION_BANDS: frozenset[str] = frozenset({"high", "mid", "low"})
_TENSION_BANDS: frozenset[str] = frozenset({"high", "mid", "low"})


@dataclass(frozen=True)
class FunctionRule:
    """One soft preference rule: fires for a cell iff every (signal, value) in
    `when` matches the cell's signals, adding each `prefer` delta to that
    function's score."""
    when: tuple[tuple[str, object], ...]    # (signal_name, required_value)
    prefer: tuple[tuple[str, float], ...]   # (function_name, delta)


@dataclass(frozen=True)
class FunctionPreferences:
    """The loaded preference data (§3.3): the soft rules, the bucketing
    thresholds, and the lead-tenure knob."""
    rules: tuple[FunctionRule, ...]
    motion_high: float
    motion_low: float
    tension_high: float
    tension_low: float
    lead_tenure_target: int


def load_function_preferences(
    path: Path = FUNCTION_PREFERENCES_PATH,
) -> FunctionPreferences:
    """Parse data/texture/function_preferences.yaml (A003), validating that
    every rule keys only known signals (SIGNAL_KEYS) and prefers only known
    functions (FUNCTIONS) — a typo in either is caught here, not silently
    ignored at scoring time."""
    assert path.exists(), (
        f"function preference data missing: {path}. The Texture function "
        f"brain needs data/texture/function_preferences.yaml (§3.3)."
    )
    with path.open(encoding="utf-8") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict), f"{path}: top level must be a mapping"

    thresholds: object = data.get("thresholds", {})
    assert isinstance(thresholds, dict), f"{path}: 'thresholds' must be a mapping"
    motion: dict = _require_band(thresholds, "harmonic_motion", path)
    tension: dict = _require_band(thresholds, "tension", path)

    raw_rules: object = data.get("rules", [])
    assert isinstance(raw_rules, list) and raw_rules, (
        f"{path}: 'rules' must be a non-empty list"
    )
    rules: list[FunctionRule] = [_parse_rule(r, path) for r in raw_rules]

    sequence: object = data.get("sequence", {})
    assert isinstance(sequence, dict), f"{path}: 'sequence' must be a mapping"
    tenure: object = sequence.get("lead_tenure_target", 2)
    assert isinstance(tenure, int) and tenure >= 1, (
        f"{path}: sequence.lead_tenure_target must be an int >= 1, got {tenure!r}"
    )

    return FunctionPreferences(
        rules=tuple(rules),
        motion_high=float(motion["high"]),
        motion_low=float(motion["low"]),
        tension_high=float(tension["high"]),
        tension_low=float(tension["low"]),
        lead_tenure_target=int(tenure),
    )


def _require_band(thresholds: dict, name: str, path: Path) -> dict:
    band: object = thresholds.get(name)
    assert isinstance(band, dict) and "high" in band and "low" in band, (
        f"{path}: thresholds.{name} must declare 'high' and 'low' cut points"
    )
    assert float(band["low"]) < float(band["high"]), (
        f"{path}: thresholds.{name} low {band['low']} must be < high "
        f"{band['high']}"
    )
    return band


def _parse_rule(raw: object, path: Path) -> FunctionRule:
    assert isinstance(raw, dict) and "when" in raw and "prefer" in raw, (
        f"{path}: each rule must be a mapping with 'when' and 'prefer' keys, "
        f"got {raw!r}"
    )
    when: object = raw["when"]
    prefer: object = raw["prefer"]
    assert isinstance(when, dict) and when, f"{path}: rule 'when' must be a non-empty mapping"
    assert isinstance(prefer, dict) and prefer, f"{path}: rule 'prefer' must be a non-empty mapping"
    unknown_signals: set[str] = set(when) - SIGNAL_KEYS
    assert not unknown_signals, (
        f"{path}: rule keys on unknown signals {sorted(unknown_signals)}; "
        f"the vocabulary is {sorted(SIGNAL_KEYS)}"
    )
    unknown_funcs: set[str] = set(prefer) - set(FUNCTIONS)
    assert not unknown_funcs, (
        f"{path}: rule prefers unknown functions {sorted(unknown_funcs)}; "
        f"the vocabulary is {sorted(FUNCTIONS)}"
    )
    return FunctionRule(
        when=tuple(sorted(when.items())),
        prefer=tuple(sorted((str(k), float(v)) for k, v in prefer.items())),
    )


# ---------------------------------------------------------------------------
# Signal extraction off the plan
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PhraseSignals:
    """The per-phrase signals (same for every voice in the phrase). The
    voice-dependent signals (slot statics, entry_begins, led_prev,
    adjacent_to_lead) are derived per cell in the DP."""
    harmonic_motion: str   # "high" | "mid" | "low"
    harmony_static: bool
    is_cadential: bool
    tension: str           # "high" | "mid" | "low"


def _band(value: float, high: float, low: float) -> str:
    if value >= high:
        return "high"
    if value < low:
        return "low"
    return "mid"


def extract_phrase_signals(
    *,
    phrases: list[tuple[Fraction, Fraction, bool]],
    harmonic_grid: HarmonicGrid,
    arc: DramaturgicArc,
    bar_length: Fraction,
    prefs: FunctionPreferences,
) -> list[PhraseSignals]:
    """Derive the per-phrase signals from the plan. `phrases` is the phrase
    grid as (start, end, is_cadential) in whole-note units. Deterministic
    (no RNG): harmonic motion from the chord-change rate over the phrase's
    grid slots, tension from the mean arc tension over the phrase's bars."""
    assert bar_length > 0, f"bar_length must be positive, got {bar_length}"
    out: list[PhraseSignals] = []
    for start, end, is_cadential in phrases:
        assert start < end, f"phrase span [{start}, {end}) is empty"
        roots: list[int] = [
            s.root_pc for s in harmonic_grid.slots
            if s.end > start and s.start < end
        ]
        transitions: int = sum(
            1 for a, b in zip(roots, roots[1:]) if a != b
        )
        harmony_static: bool = transitions == 0
        duration_bars: float = float((end - start) / bar_length)
        rate: float = transitions / duration_bars if duration_bars > 0 else 0.0
        motion: str = _band(rate, prefs.motion_high, prefs.motion_low)
        tension: str = _band(
            _mean_tension(arc=arc, start=start, end=end, bar_length=bar_length),
            prefs.tension_high, prefs.tension_low,
        )
        out.append(PhraseSignals(
            harmonic_motion=motion,
            harmony_static=harmony_static,
            is_cadential=is_cadential,
            tension=tension,
        ))
    return out


def _mean_tension(
    *,
    arc: DramaturgicArc,
    start: Fraction,
    end: Fraction,
    bar_length: Fraction,
) -> float:
    """Mean DramaturgicArc tension over the bars the phrase spans (1-based,
    clamped to the curve)."""
    n_bars: int = len(arc.tension_curve)
    first_bar: int = int(start / bar_length) + 1
    last_bar: int = math.ceil(end / bar_length)
    bars: list[int] = [
        b for b in range(first_bar, last_bar + 1) if 1 <= b <= n_bars
    ]
    if not bars:
        return 0.0
    return sum(tension_at(arc=arc, bar=b) for b in bars) / len(bars)


def entries_begin_map(
    *,
    entries: list[EntrySpec],
    phrases: list[tuple[Fraction, Fraction, bool]],
    bar_length: Fraction,
) -> set[tuple[int, int]]:
    """The set of (phrase_index, voice) cells where a subject entry begins —
    an entry's onset (bar-1)*bar_length falling inside a phrase span flags that
    phrase's lead pull toward the entry's voice (§3.3 entry_begins)."""
    flags: set[tuple[int, int]] = set()
    for e in entries:
        onset: Fraction = (e.bar - 1) * bar_length
        for p, (start, end, _cad) in enumerate(phrases):
            if start <= onset < end:
                flags.add((p, e.lead_voice))
                break
    return flags


# ---------------------------------------------------------------------------
# The rule engine
# ---------------------------------------------------------------------------


def _slot_signals(voice: int, voice_count: int) -> dict[str, bool]:
    """The static slot predicates (FD-2): voice 0 is the foreground, voice
    voice_count-1 the lowest active slot, the rest inner."""
    return {
        "foreground": voice == 0,
        "lowest_active": voice == voice_count - 1,
        "inner": 0 < voice < voice_count - 1,
    }


def _cell_signals(
    *,
    voice: int,
    voice_count: int,
    phrase_index: int,
    signals: PhraseSignals,
    entry_begins: set[tuple[int, int]],
    cur_lead: int,
    led_prev: bool,
) -> dict[str, object]:
    """The full signal dict for one (voice, phrase) cell, given the current
    phrase's lead (for adjacency) and whether this voice led the previous
    phrase (the only cross-phrase signal)."""
    cell: dict[str, object] = {
        "harmonic_motion": signals.harmonic_motion,
        "harmony_static": signals.harmony_static,
        "is_cadential": signals.is_cadential,
        "tension": signals.tension,
        "entry_begins": (phrase_index, voice) in entry_begins,
        "led_prev": led_prev,
        "adjacent_to_lead": voice != cur_lead and abs(voice - cur_lead) == 1,
    }
    cell.update(_slot_signals(voice, voice_count))
    return cell


def _cell_delta(
    function: str,
    cell: dict[str, object],
    rules: tuple[FunctionRule, ...],
) -> float:
    """The summed preference delta for assigning `function` to a cell: every
    rule that prefers `function` and whose `when` fully matches the cell."""
    total: float = 0.0
    for rule in rules:
        prefer: dict[str, float] = dict(rule.prefer)
        if function not in prefer:
            continue
        if all(cell.get(k) == v for k, v in rule.when):
            total += prefer[function]
    return total


def _legal_states(
    voice_count: int,
    lowest_active_slot: int,
) -> list[tuple[str, ...]]:
    """The legal per-phrase assignments (§3.2): exactly one lead, and a
    foundation function in the lowest active slot. Enumerated in a
    deterministic order so the seed tiebreak is reproducible."""
    funcs: list[str] = sorted(FUNCTIONS)
    states: list[tuple[str, ...]] = []
    for assignment in itertools.product(funcs, repeat=voice_count):
        if assignment.count(LEAD_FUNCTION) != 1:
            continue
        if assignment[lowest_active_slot] not in FOUNDATION_FUNCTIONS:
            continue
        states.append(assignment)
    return states


# ---------------------------------------------------------------------------
# The constrained sequence DP (the brain)
# ---------------------------------------------------------------------------


def plan_function_schedule(
    *,
    voice_count: int,
    phrase_signals: list[PhraseSignals],
    entry_begins: set[tuple[int, int]],
    prefs: FunctionPreferences,
    rng: random.Random,
) -> FunctionSchedule:
    """Draw the seed-varied, legal, musical FunctionSchedule (§3.3). A
    constrained Viterbi over the legal per-phrase assignments: the per-phrase
    score is the summed cell deltas (with `led_prev` taken from the chosen
    predecessor); transitions are filtered by the §3.2 staggered-handoff hard
    constraint; the seed breaks ties among optimal survivors (A005). The
    result is validated against §3.2 before return."""
    assert voice_count >= 1, f"voice_count must be positive, got {voice_count}"
    n: int = len(phrase_signals)
    assert n >= 1, "need at least one phrase to schedule"
    lowest: int = voice_count - 1
    states: list[tuple[str, ...]] = _legal_states(voice_count, lowest)
    assert states, (
        f"no legal per-phrase state for voice_count={voice_count} — "
        f"exactly-one-lead + foundation is unsatisfiable"
    )

    def phrase_score(
        state: tuple[str, ...], phrase_index: int, prev: tuple[str, ...] | None,
    ) -> float:
        cur_lead: int = state.index(LEAD_FUNCTION)
        prev_lead: int | None = (
            prev.index(LEAD_FUNCTION) if prev is not None else None
        )
        total: float = 0.0
        for v in range(voice_count):
            cell = _cell_signals(
                voice=v, voice_count=voice_count, phrase_index=phrase_index,
                signals=phrase_signals[phrase_index], entry_begins=entry_begins,
                cur_lead=cur_lead, led_prev=(prev_lead == v),
            )
            total += _cell_delta(state[v], cell, prefs.rules)
        return total

    # Phrase 0: no predecessor, every legal state reachable.
    best: dict[tuple[str, ...], float] = {
        s: phrase_score(s, 0, None) for s in states
    }
    back: list[dict[tuple[str, ...], tuple[str, ...]]] = [{}]

    for p in range(1, n):
        new_best: dict[tuple[str, ...], float] = {}
        new_back: dict[tuple[str, ...], tuple[str, ...]] = {}
        for s in states:
            candidates: list[tuple[float, tuple[str, ...]]] = []
            for ps in states:
                if redeal_violations(prev=ps, cur=s, phrase=p):
                    continue  # hard staggered-handoff constraint (§3.2)
                candidates.append((best[ps] + phrase_score(s, p, ps), ps))
            if not candidates:
                continue  # unreachable this phrase (no legal predecessor)
            top: float = max(val for val, _ in candidates)
            tied: list[tuple[str, ...]] = sorted(
                ps for val, ps in candidates if abs(val - top) <= _TIE_EPS
            )
            new_best[s] = top
            new_back[s] = rng.choice(tied)
        assert new_best, (
            f"phrase {p}: no reachable legal state — the staggered constraint "
            f"left no path (should be impossible; staying put is always legal)"
        )
        best = new_best
        back.append(new_back)

    top_final: float = max(best.values())
    tied_final: list[tuple[str, ...]] = sorted(
        s for s, val in best.items() if abs(val - top_final) <= _TIE_EPS
    )
    state: tuple[str, ...] = rng.choice(tied_final)
    path: list[tuple[str, ...]] = [state]
    for p in range(n - 1, 0, -1):
        state = back[p][state]
        path.append(state)
    path.reverse()

    schedule: FunctionSchedule = FunctionSchedule(table=tuple(path))
    violations: list[str] = validate_function_schedule(
        schedule, lowest_active_slot=lowest, require_foundation=True,
    )
    assert not violations, (
        f"the function-schedule DP produced an illegal schedule: {violations}"
    )
    return schedule


def build_function_schedule(
    *,
    voice_count: int,
    is_consort: bool,
    phrases: list[tuple[Fraction, Fraction, bool]],
    harmonic_grid: HarmonicGrid,
    arc: DramaturgicArc,
    bar_length: Fraction,
    entries: list[EntrySpec],
    rng: random.Random,
) -> FunctionSchedule:
    """The driver-facing schedule builder (the F4b live-wiring seam). A CONSORT
    (voices on distinct bodies) draws the seed-varied preference schedule
    (`plan_function_schedule`); a keyboard / duet gets the inert default (the
    primary voice leads every phrase, the rest follow) -- it never reaches the
    joint solve, so its schedule is documentation only and the corpus stays
    byte-identical. `phrases` is the exact Fraction phrase grid
    (`driver._phrase_bounds`); the result is paired with it in a
    `ScheduledFunctions` by the caller for render-time row lookup."""
    assert phrases, "need at least one phrase to schedule"
    if not is_consort:
        return default_function_schedule(
            voice_count=voice_count, lead_per_phrase=[0] * len(phrases),
        )
    prefs: FunctionPreferences = load_function_preferences()
    signals: list[PhraseSignals] = extract_phrase_signals(
        phrases=phrases, harmonic_grid=harmonic_grid, arc=arc,
        bar_length=bar_length, prefs=prefs,
    )
    begins: set[tuple[int, int]] = entries_begin_map(
        entries=entries, phrases=phrases, bar_length=bar_length,
    )
    return plan_function_schedule(
        voice_count=voice_count, phrase_signals=signals,
        entry_begins=begins, prefs=prefs, rng=rng,
    )
