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
- `derive_tessitura_targets` (F5, §3.6) — the per-(voice, phrase) register
  target derived FROM the schedule's functions (lead → foreground; walking →
  low; filler → the inner gap between the outer voices; follower → near the
  lead). Downstream of the schedule (function determines tessitura, not the
  reverse). Pure; dispatched by a per-function deriver registry (A001), so a
  future function is a new deriver, not a new branch. The targets feed each
  realiser's `RealiseRequest.tessitura_target` (the executor's register-pull).

The schedule builder is the planner side; `derive_tessitura_targets` is wired
into the live consort solve in F4b. These are pure functions, exercised by
fixtures.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Callable

import yaml

from common.constants import (
    FILLER_FUNCTION,
    FOLLOWER_FUNCTION,
    FOUNDATION_FUNCTIONS,
    FUNCTIONS,
    FUNCTIONS_PATH,
    LEAD_FUNCTION,
    WALKING_FUNCTION,
)
from common.domain import FunctionSchedule


@dataclass(frozen=True)
class ScheduledFunctions:
    """A FunctionSchedule paired with the EXACT phrase spans it was drawn over
    (the contrapuntal-function model's render-time resolver, §3.2). The renderer
    holds one of these for a consort piece and asks `row_at(onset)` for the
    function row (one function per voice/slot) governing the phrase a repetition
    falls in. The 2-voice keyboard never builds one (it never reaches the joint
    solve), so the corpus stays byte-identical."""
    schedule: FunctionSchedule
    phrase_spans: tuple[tuple[Fraction, Fraction], ...]  # (start, end) per phrase

    def __post_init__(self) -> None:
        assert len(self.phrase_spans) == self.schedule.phrase_count, (
            f"ScheduledFunctions: {len(self.phrase_spans)} phrase spans but "
            f"{self.schedule.phrase_count} schedule rows -- they must align"
        )

    def row_at(self, onset: Fraction) -> tuple[str, ...]:
        """The function row (per voice/slot) for the phrase containing `onset`.
        Onsets at or past the last boundary resolve to the final phrase (a
        repetition's last attack may sit exactly on the piece end)."""
        for i, (start, end) in enumerate(self.phrase_spans):
            if start <= onset < end:
                return self.schedule.table[i]
        return self.schedule.table[-1]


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


# ---------------------------------------------------------------------------
# The tessitura pass (F5, §3.6) — register targets derived from the schedule
# ---------------------------------------------------------------------------

# Where in its own register band a voice aims, by function (§3.6): the lead sits
# high (foreground / prominent), the walking foundation low. Fractions of the
# band [low, high]; first-guess, ear-tuned in F6 (design §6). Module-private —
# a single-module planner placement concern (the constant-scoping ruling,
# 2026-06-24).
_LEAD_BAND_FRACTION: float = 0.8
_WALKING_BAND_FRACTION: float = 0.15


@dataclass(frozen=True)
class _TessituraContext:
    """Everything a per-function tessitura deriver reads to place one
    (voice, phrase) cell's register target (§3.6), in the realised
    diatonic-position frame (`base_pos + pl`, #0059)."""
    band: tuple[int, int]   # this voice's own realised register band (lo, hi)
    voice: int              # the voice's slot index (0 = top of the SATB ladder, FD-2)
    voice_count: int
    top_centre: float       # the highest-sounding band centre — the gap ceiling
    bottom_centre: float    # the lowest-sounding band centre — the gap floor
    lead_target: int        # this phrase's lead target (the follower defers to it)
    register_rank: int      # 0 = highest-sounding voice .. V-1 = lowest (by band centre)


def _band_target(band: tuple[int, int], fraction: float) -> int:
    """A register target `fraction` of the way up the band [lo, hi]."""
    lo, hi = band
    return round(lo + fraction * (hi - lo))


def _lead_target(ctx: _TessituraContext) -> int:
    """lead → foreground / prominent: high in its own band."""
    return _band_target(ctx.band, _LEAD_BAND_FRACTION)


def _walking_target(ctx: _TessituraContext) -> int:
    """walking → the moving harmonic floor: low in its own band."""
    return _band_target(ctx.band, _WALKING_BAND_FRACTION)


def _filler_target(ctx: _TessituraContext) -> int:
    """filler → the proportionate inner gap between the outer voices (§3.6): a
    voice at REGISTER rank r (0 = highest sounding) sits r/(V-1) of the way from
    the highest band centre to the lowest, clamped into its own band. The gap is
    keyed to the realised register, NOT the static slot, because a consort
    crosses freely (FD-12/#0103) — the "outer" voices are whichever sound highest
    and lowest, so the maths stay valid when a low instrument rides above an
    inner one. One inner voice lands at the midpoint; several fan out evenly. A
    filler whose band overlaps the lead's register is thereby pulled DOWN into
    the gap — the resolution of the #0079 'recorders sit too close' complaint."""
    lo, hi = ctx.band
    span: int = max(ctx.voice_count - 1, 1)
    frac: float = ctx.register_rank / span
    raw: float = ctx.top_centre + (ctx.bottom_centre - ctx.top_centre) * frac
    return max(lo, min(hi, round(raw)))


def _follower_target(ctx: _TessituraContext) -> int:
    """follower → near the lead: the lead's target, clamped into its own band
    (as close to the lead as its instrument allows)."""
    lo, hi = ctx.band
    return max(lo, min(hi, ctx.lead_target))


# Per-function target derivers (A001 / A003: dispatch on data, not an if-chain
# over function names — mirrors the executor's REALISERS registry). A function
# added to FUNCTIONS without a deriver here is a hard error at derive time (a
# test pins the registry to the vocabulary).
_TESSITURA_DERIVERS: dict[str, Callable[[_TessituraContext], int]] = {
    LEAD_FUNCTION: _lead_target,
    WALKING_FUNCTION: _walking_target,
    FILLER_FUNCTION: _filler_target,
    FOLLOWER_FUNCTION: _follower_target,
}


def derive_tessitura_targets(
    *,
    schedule: FunctionSchedule,
    bands: dict[int, tuple[int, int]],
) -> dict[tuple[int, int], int]:
    """Per-(voice, phrase) tessitura target derived from the schedule's function
    assignment (§3.6), in the realised diatonic-position frame (`base_pos + pl`,
    #0059) — the same frame the executor's register-pull reads. `bands` is each
    voice's own realised register band (lo, hi), built from its #0079-anchored
    base position and legal pl range (`tessitura_bands_from_anchors`), keyed by
    voice (= slot) index.

    The inner-gap maths key on the REALISED register, not the static slot: the
    "outer" voices are whichever bands sound highest and lowest, and an inner
    filler sits proportionately between them by its register rank. So a consort
    that crosses voices (FD-12/#0103 — a low instrument riding above an inner
    one) is handled, not rejected. The only input gates are coverage (every voice
    banded) and band validity (lo <= hi). Returns `{(voice, phrase): target}` for
    every cell."""
    voice_count: int = schedule.voice_count
    assert set(bands) == set(range(voice_count)), (
        f"bands must cover exactly voices [0, {voice_count}); got "
        f"{sorted(bands)} for a {voice_count}-voice schedule"
    )
    for v in range(voice_count):
        lo, hi = bands[v]
        assert lo <= hi, f"voice {v} band [{lo}, {hi}] is inverted (lo > hi)"
    centres: list[float] = [
        (bands[v][0] + bands[v][1]) / 2.0 for v in range(voice_count)
    ]
    top_centre: float = max(centres)
    bottom_centre: float = min(centres)
    # Register rank: 0 = highest-sounding band .. V-1 = lowest. Ties break by
    # voice index (deterministic). The gap fraction is by realised register, so
    # the derivation is robust to voice crossing (the slot order need not equal
    # the register order in a given rep).
    register_rank: dict[int, int] = {
        v: r for r, v in enumerate(
            sorted(range(voice_count), key=lambda i: (-centres[i], i))
        )
    }

    out: dict[tuple[int, int], int] = {}
    for p in range(schedule.phrase_count):
        lead_voice: int = schedule.lead_for(phrase_index=p)
        lead_target: int = _band_target(bands[lead_voice], _LEAD_BAND_FRACTION)
        for v in range(voice_count):
            func: str = schedule.function_for(voice=v, phrase_index=p)
            deriver: Callable[[_TessituraContext], int] | None = (
                _TESSITURA_DERIVERS.get(func)
            )
            assert deriver is not None, (
                f"no tessitura deriver for function {func!r}; the registry "
                f"covers {sorted(_TESSITURA_DERIVERS)} — the vocabulary is "
                f"{sorted(FUNCTIONS)} (A003 drift, §3.6)"
            )
            out[(v, p)] = deriver(_TessituraContext(
                band=bands[v], voice=v, voice_count=voice_count,
                top_centre=top_centre, bottom_centre=bottom_centre,
                lead_target=lead_target, register_rank=register_rank[v],
            ))
    return out


def tessitura_bands_from_anchors(
    *,
    base_pos: dict[int, int],
    pl_range: dict[int, tuple[int, int]],
) -> dict[int, tuple[int, int]]:
    """Build each voice's realised register band (the `base_pos + pl` frame the
    realiser pulls in, #0059) from its register anchor and legal pl range — the
    bridge `derive_tessitura_targets` consumes. The pl range is anchored against
    the instrument's planning band (#0079, `Scoring.voice_planning_band`)
    upstream when the planner chooses the octave, so this band inherits that
    frame: deriving the gap in the same frame the executor realises keeps
    tessitura and counterpoint commensurate. Keys are slot indices (0 = top)."""
    assert set(base_pos) == set(pl_range), (
        f"base_pos voices {sorted(base_pos)} and pl_range voices "
        f"{sorted(pl_range)} must match"
    )
    bands: dict[int, tuple[int, int]] = {}
    for v in base_pos:
        lo, hi = pl_range[v]
        assert lo <= hi, f"voice {v} pl_range [{lo}, {hi}] is inverted"
        bands[v] = (base_pos[v] + lo, base_pos[v] + hi)
    return bands
