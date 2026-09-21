"""Compose a planned harmonic journey from the mined vocabulary (layers 1-2, v1).

Design: docs/Tier3_Design/harmonic_journey_spine.md S1.1/S1.2. Deterministic per seed
(A005: RNG in the planner, determinism in the executor). LIVE: `plan_journey` is called by
`composition_model.device_schedule_spine.spine_phase_keys`, so every compose whose schedule_type
ships a mined journey artifact plans its key journey here -- the prelude does, the invention does
not (`has_journey_spine` is the data-driven gate; operator ruling 2026-08-15 retired the
`use_journey_spine` flag). The journey's own `total_bars` is an INTERNAL budget: the spine
rescales these phase boundaries onto the piece length, which `piece_total_bars` still decides
(harmonic_journey_spine.md S4 wiring item 3 -- the journey setting the length -- is unbuilt).

**This is a FIRST CUT. The three marked choices are taste the operator will shape:**
  (T1) which backbone shape to draw (here: weighted by corpus count, mode-matched);
  (T2) which interior goals tonicise into key areas vs stay functional (here: every interior
       non-tonic tonicises, so the pivots have work; the opening/closing tonic stays home);
  (T3) the allocation of the phase budget (here: split by the mined station bar-proportions).
The alphabet and proportions ARE mined; only the composition policy above is provisional.
"""
from __future__ import annotations

import random

from planner.journey_goal_resolve import resolve_goal
from planner.journey_plan import HarmonicJourney, Phase, validate_journey
from planner.journey_vocabulary import Backbone, JourneyVocabulary
from theory.harmony_scale import parse_key

_JOURNEY_RNG_SALT: int = 0x101E
# The DENOMINATOR of the phase-proportion grid, in notional bars -- never a piece length.
# `device_schedule_spine.spine_phase_keys` calls this planner with the piece length ALREADY
# decided (`schedule_key_journey` takes `body_bars` from the walk and adds the appended close)
# and maps every phase start b to `round((b - 1) * piece_total_bars / journey.total_bars) + 1`,
# so only the RATIOS survive and this number is the resolution the mined station proportions
# are rounded to. A mechanism parameter, the fourth thing D018 does not reach.
#
# The blocker this comment used to record -- "the mine has size stats but not a per-piece
# bar-count population yet (S6)" -- was MEASURED FALSE on 2026-09-21 (#0385). The slice's own
# 20 movements, resolved by catalogue against the rebuilt corpus, give bar counts
# 15 16 18 18 18 19 19 19 20 20 26 27 28 28 29 33 34 35 35 39 (median_low 20, mean 24.8,
# p10 18, p90 35; `MAX(tKeyArea.bar_hi)` and `MAX(vNoteStrict.bar)` agree on 20 of 20). That
# population is recorded in harmonic_journey_spine.md S6 and is NOT drawn here: substituting it
# would change which rounding each phase boundary takes and nothing else, because the journey
# does not own the length. Making it a length is S4 wiring item 3, still unbuilt.
_TOTAL_BARS_MIN: int = 16
_TOTAL_BARS_MAX: int = 32
# degree -> functional station-type, read off the mine's station_degrees (tonic: I/iii/vi,
# predominant: ii/IV, dominant: V/vii). Grounded, not arbitrary.
_STATION_OF_DEGREE: dict[int, str] = {
    1: "tonic", 2: "predominant", 3: "tonic", 4: "predominant",
    5: "dominant", 6: "tonic", 7: "dominant",
}
_MAX_BACKBONE_PHASES: int = 9   # skip the long unique itineraries; draw a reusable short shape

# Diatonic excursion tokens per home mode (the non-tonic areas a prelude visits), for the
# `alphabet` mode. Weighted by the mined key-area dwell so iv/vi/III appear at their measured
# rate -- the mine's own recommendation over replaying I->V->I-dominated backbones (S6).
_MAJOR_EXCURSIONS: tuple[str, ...] = ("V", "vi", "IV", "ii", "iii")
_MINOR_EXCURSIONS: tuple[str, ...] = ("III", "v", "iv", "VII", "VI")
_MIN_INTERIOR: int = 2          # coarsened structural excursion count (not the mine's fine ~13)
_MAX_INTERIOR: int = 4

_MODES: frozenset[str] = frozenset({"backbone", "alphabet"})


def plan_journey(
    *, vocabulary: JourneyVocabulary, seed: int, home_key: str, mode: str = "backbone",
) -> HarmonicJourney:
    """A validated `HarmonicJourney` composed from the mined vocabulary, deterministic in `seed`.

    `mode` (T1): `backbone` replays a mode-matched mined shape (default; honest Bach itineraries,
    but I->V->I-dominated); `alphabet` composes I -> [areas drawn from the dwell alphabet] -> I,
    so iv/vi/III appear at their measured rate (the mine's recommendation, more varied). Operator's
    ear picks between them."""
    assert mode in _MODES, f"unknown journey mode {mode!r}; known: {sorted(_MODES)}"
    rng: random.Random = random.Random(seed + _JOURNEY_RNG_SALT)
    _, home_mode = parse_key(home_key)

    tokens: tuple[str, ...] = (
        _compose_from_alphabet(vocabulary=vocabulary, home_mode=home_mode, rng=rng)
        if mode == "alphabet"
        else _draw_backbone(vocabulary=vocabulary, home_mode=home_mode, rng=rng)
    )
    goals = [
        resolve_goal(home_key=home_key, token=tok, tonicises=_tonicises(tok=tok, index=i, n=len(tokens)))
        for i, tok in enumerate(tokens)
    ]
    bars: list[int] = _allocate_bars(goals=goals, vocabulary=vocabulary, rng=rng)

    phases: list[Phase] = []
    start: int = 1
    for goal, span in zip(goals, bars):
        phases.append(Phase(goal=goal, start_bar=start, bars=span))
        start += span
    journey = HarmonicJourney(home_key=home_key, phases=tuple(phases))
    validate_journey(journey)
    return journey


def _draw_backbone(
    *, vocabulary: JourneyVocabulary, home_mode: str, rng: random.Random,
) -> tuple[str, ...]:
    """(T1) A short reusable backbone whose tonic case matches the home mode, drawn weighted by
    corpus count. Falls back to the minimal I -> V -> I if the mine offers no mode-matched short
    shape (a guarantee the planner always has a valid skeleton)."""
    tonic: str = "I" if home_mode == "major" else "i"
    dominant: str = "V" if home_mode == "major" else "v"
    candidates: list[Backbone] = [
        b for b in vocabulary.backbones
        if 3 <= len(b.tokens) <= _MAX_BACKBONE_PHASES
        and b.tokens[0] == tonic and b.tokens[-1] == tonic
    ]
    if not candidates:
        return (tonic, dominant, tonic)
    weights: list[int] = [b.count for b in candidates]
    return rng.choices(candidates, weights=weights, k=1)[0].tokens


def _compose_from_alphabet(
    *, vocabulary: JourneyVocabulary, home_mode: str, rng: random.Random,
) -> tuple[str, ...]:
    """Compose an itinerary I -> [diatonic excursions drawn from the dwell alphabet] -> I. Each
    interior area is drawn from the home mode's diatonic non-tonic areas, weighted by the mined
    key-area dwell, so iv/vi/III visit at their measured rate rather than the backbone's I->V->I."""
    tonic: str = "I" if home_mode == "major" else "i"
    cands: tuple[str, ...] = (
        _MAJOR_EXCURSIONS if home_mode == "major" else _MINOR_EXCURSIONS
    )
    weights: list[float] = [max(vocabulary.key_area_dwell.get(t, 0.0), 0.001) for t in cands]
    n: int = rng.randint(_MIN_INTERIOR, _MAX_INTERIOR)
    interior: list[str] = [rng.choices(cands, weights=weights, k=1)[0] for _ in range(n)]
    return (tonic, *interior, tonic)


def _tonicises(*, tok: str, index: int, n: int) -> bool:
    """(T2) Interior non-tonic goals enter a key area; the opening and closing tonic stay home."""
    if index == 0 or index == n - 1:
        return False
    return tok not in ("I", "i")


def _allocate_bars(
    *, goals: list, vocabulary: JourneyVocabulary, rng: random.Random,
) -> list[int]:
    """(T3) Split the drawn grid budget across the phases by their station-types' mined
    bar-proportions, each phase at least one bar, summing to exactly that budget. The budget is
    a proportion DENOMINATOR, not a length -- see `_TOTAL_BARS_MIN`."""
    total: int = max(rng.randint(_TOTAL_BARS_MIN, _TOTAL_BARS_MAX), len(goals))
    weights: list[float] = [
        vocabulary.station_budget[_STATION_OF_DEGREE[g.degree]].median for g in goals
    ]
    return _apportion(total=total, weights=weights)


def _apportion(*, total: int, weights: list[float]) -> list[int]:
    """Largest-remainder (Hamilton) apportionment: each phase >= 1 bar, the parts summing
    to exactly `total`. Extra bars go to the largest fractional remainders; any overshoot
    from the >=1 floors is trimmed off the largest parts (never below 1)."""
    n: int = len(weights)
    assert total >= n >= 1, f"cannot give {n} phases >= 1 bar out of {total}"
    wsum: float = sum(weights)
    exact: list[float] = [total * w / wsum for w in weights]
    bars: list[int] = [max(1, int(e)) for e in exact]
    diff: int = total - sum(bars)
    if diff > 0:                                          # hand extra bars to top remainders
        ranked: list[int] = sorted(
            range(n), key=lambda i: exact[i] - int(exact[i]), reverse=True,
        )
        for i in ranked[:diff]:
            bars[i] += 1
    while diff < 0:                                       # trim overshoot off the largest parts
        i: int = max(range(n), key=lambda k: bars[k])
        bars[i] -= 1
        diff += 1
    return bars
