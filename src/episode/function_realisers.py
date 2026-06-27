"""The contrapuntal-function realiser family (the executor side of the Texture
function/role layer, docs/Tier3_Design/contrapuntal_function_model.md section
3.4, FD-9). Each function -- lead / follower / walking / filler -- has a
realiser that turns a per-voice problem into a `VoiceContribution`: an attack
grid, a per-cell pitch-level domain, and a per-transition melodic-cost oracle.
The realisers are dispatched by a `{function_name: realiser}` registry (A001 /
A003: no if-chain over function names), so a future function (`pedal`, FD-5) is
a new producer + a YAML profile, with no edit to the dispatch.

WHAT THIS IS, AND WHAT IT IS NOT (F3 staging)
---------------------------------------------
This is the F3 deliverable: the contract + the four realisers, built and
unit-tested, BYTE-IDENTICAL. It is deliberately NOT yet wired into the live
`solve_episode_joint` / `solve_episode_pair` DP -- that wiring is F4, where the
joint solve is reworked to walk a merged event timeline and CONSUME these
contributions (the design's degeneracy guard then proves the homogeneous-grid
path bit-identical to the pre-F4 solve). This mirrors how F1 (the schedule
object) and F2 (the preference brain) were staged off the live path and
consumed by a later phase. Consequently F3 touches no engraving-layer code, so
both byte-identity guards are trivially unchanged.

The lead / follower cost is NOT re-derived here: `ThematicCost` DELEGATES to the
existing single source of truth `solver_pair._voice_melodic_cost` (A007), fed
this voice's captured per-position arrays. It reproduces -- term for term, by
calling the same function -- the exact per-voice melodic cost
`solve_episode_joint` pays today (figure target honoured, anti-planing pull
omitted, exactly as the joint solve does). lead and follower share that
arithmetic; they diverge in grid / domain / tessitura (F4 / F5), not in this
per-transition cost (FD-9: they unify at the contributor altitude).

walking / filler carry a dedicated cost SHAPE (section 3.4) driven by a YAML
`cost` profile (data/texture/functions.yaml, A003): walking rewards a chord
tone on every attack plus directed stepwise motion; filler minimises motion and
completes the chord. Their grids stay HOMOGENEOUS (the shared rhythm grid) in
F3 -- the computed even-subdivision / sustained grids (FD-10) are turned on in
F4. The profile magnitudes are first-guess, ear-tuned in F6 (design section 6).

Determinism (A005): realisers are pure functions of the request -- no RNG. All
seed variation lives in the planner schedule (section 3.2 / 3.3).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, Callable, Protocol

import yaml

from common.constants import (
    FILLER_FUNCTION,
    FOLLOWER_FUNCTION,
    FUNCTIONS,
    FUNCTIONS_PATH,
    LEAD_FUNCTION,
    WALKING_FUNCTION,
)
from episode.solver_pair import PairVoiceInput, _joint_legal_anchor, _voice_melodic_cost
from episode.solver_types import (
    GridPosition,
    SolverConfig,
    _build_grid,
    _compute_contour_targets,
    _pl_to_degree,
)

if TYPE_CHECKING:
    from common.domain import HarmonicGrid


# ---------------------------------------------------------------------------
# The contribution a realiser produces (section 3.4)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class DomainCell:
    """The legal pitch levels at one attack cell, plus the soft-knot anchor it
    is pulled toward (None where the cell is free or a hard knot). The raw
    output of the shared `_joint_legal_anchor` builder, packaged per cell."""
    legal_pls: tuple[int, ...]
    anchor: int | None


class MelodicCostOracle(Protocol):
    """A voice's per-transition melodic (voice-internal) cost: the cost of the
    attack moving `prev_pl -> curr_pl` at grid cell `grid_index`, on a merged
    column of the given beat strength and phrase fraction. `prev_prev_pl` is
    None when the voice has no in-solve history yet (its first two attacks).
    The cross-voice vertical terms (parallels, spacing, crossing, dissonance)
    are NOT here -- they are the joint solve's function-agnostic responsibility
    (section 2, the ownership split)."""

    def __call__(
        self,
        *,
        grid_index: int,
        prev_prev_pl: int | None,
        prev_pl: int,
        curr_pl: int,
        beat: str,
        phrase_frac: float,
    ) -> float: ...


@dataclass(frozen=True)
class VoiceContribution:
    """One free voice's contribution to the joint solve (section 3.4): its
    attack `grid` (onset, duration cells), its per-cell pitch `domain`, its
    per-transition `cost` oracle, and the `grid_positions` the joint solve reads
    directly. The joint solve (F4) consumes K of these and owns the cross-voice
    vertical validity.

    `grid_positions` is the realiser's OWN built `GridPosition` list -- the
    SINGLE SOURCE the joint solve indexes for onsets, knots (seed / final pls),
    beat strength and the result resample. Carrying it (F4b) instead of having
    the solve rebuild it with `_build_grid` keeps the realiser's domain / cost
    (indexed to this grid) and the solve's grid provably the same object-graph
    (A007), which is mandatory once walking / filler emit a HETEROGENEOUS grid
    (FD-10) that differs from the voice's own `rhythm_grid`. For lead / follower
    the grid is the voice's `rhythm_grid` unchanged, so `grid_positions` equals
    what the solve built before -- byte-identical."""
    grid: tuple[tuple[Fraction, Fraction], ...]
    domain: tuple[DomainCell, ...]
    cost: MelodicCostOracle
    grid_positions: tuple[GridPosition, ...]


# ---------------------------------------------------------------------------
# The realise request (section 3.4, realised over the executor's per-voice
# problem bundle)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RealiseRequest:
    """A realiser's input. `voice` carries section 3.4's span (rhythm grid,
    knots, chord / leading-tone arrays) and slot (pl range, opening degree, base
    position, register side, contour, final pl, soft-knot window / pull, figure
    targets) as the established `PairVoiceInput` bundle the joint solve already
    speaks. `metre` / `mode` / `config` are the solve-level context, and
    `lead_material` is the FD-5 referential input the follower needs (the lead's
    recent motif). The OD-1 frozen prior voices are threaded by a later phase
    (F4b).

    `tessitura_target` (F5, design section 3.6) is the per-(voice, phrase)
    register target -- a realised diatonic position (`base_pos + pl` frame) the
    voice is softly pulled toward, derived from its contrapuntal function in the
    planner (`function_schedule.derive_tessitura_targets`). `None` (the
    keyboard / unscheduled path, and every F3/F4a call) leaves the register-pull
    INERT, so the contribution is byte-identical to the pre-F5 one. The consort
    path passes a target in F4b.

    `harmonic_grid` / `frame_key` (F4b) are the onset-addressable harmonic source
    a COMPUTED grid (walking / filler, FD-10) reads its per-cell chord tones and
    leading tone from -- at onsets that need not lie on the voice's own rhythm
    grid, so re-sampling `voice.chord_tones_per_beat` (itself this source sampled
    at the voice's own onsets) would inherit a stale chord across an in-gap
    harmonic change. `None` (the F3 cost-shape unit tests, and lead / follower
    whose grid is the voice's own) keeps the homogeneous shared grid; the live
    consort path always supplies them, so the foundation voices get their
    computed grids."""
    voice: PairVoiceInput
    metre: tuple[int, int]
    mode: str
    config: SolverConfig
    lead_material: object | None = None
    tessitura_target: int | None = None
    harmonic_grid: "HarmonicGrid | None" = None
    frame_key: str | None = None


# ---------------------------------------------------------------------------
# Tessitura register-pull (F5, design section 3.6)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RegisterPull:
    """The F5 tessitura pull (design section 3.6): a soft pull on a voice toward
    a target REALISED diatonic position (the `base_pos + pl` frame the joint
    solve realises spacing / crossing in, #0059). The target is derived from the
    voice's contrapuntal function in the planner
    (`function_schedule.derive_tessitura_targets`): lead -> foreground; walking
    -> low; filler -> the inner gap between the outer voices; follower -> near
    the lead. A voice realised off its target pays `weight` per diatonic step.
    Present only on the scheduled consort path (F4b); `None` elsewhere leaves
    the term inert (byte-identical)."""
    target: int     # the realised diatonic position to pull toward
    weight: float   # per-step pull cost; first-guess, ear-tuned in F6


# ---------------------------------------------------------------------------
# Cost oracles (one shape per function family)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _VoiceCostBase:
    """Context every melodic-cost oracle reads: the voice's opening degree (to
    map a pitch level to a diatonic degree), its per-cell chord-tone sets, its
    register anchor `base_pos` (to realise a pitch level as `base_pos + pl`,
    #0059), and its optional F5 tessitura `register_pull`. `register_pull` is
    `None` on the keyboard / unscheduled path, so `_register_cost` returns 0.0
    and the oracle is byte-identical to the pre-F5 cost (the F3/F4a guards)."""
    opening_degree: int
    chord_tones: tuple[frozenset[int] | None, ...]
    base_pos: int
    register_pull: RegisterPull | None

    def _degree(self, pl: int) -> int:
        return _pl_to_degree(pl=pl, opening_degree=self.opening_degree)

    def _register_cost(self, curr_pl: int) -> float:
        """The F5 tessitura pull (design section 3.6): `weight` per diatonic
        step the realised position `base_pos + curr_pl` lies from the target.
        INERT (0.0) when no target is set -- the keyboard / unscheduled path --
        so adding it keeps the contribution byte-identical (0.0 is the float
        additive identity)."""
        if self.register_pull is None:
            return 0.0
        realised: int = self.base_pos + curr_pl
        return self.register_pull.weight * abs(realised - self.register_pull.target)


@dataclass(frozen=True)
class ThematicCost(_VoiceCostBase):
    """lead / follower: the unified per-voice melodic cost (FD-9). It IS
    `solver_pair._voice_melodic_cost`, fed this voice's captured arrays, called
    exactly as `solve_episode_joint` calls it -- figure target honoured, the
    anti-planing pull omitted (the joint solve, this family's F4 consumer, does
    not pass it; it is a pair-solve-only term). So a voice realised as lead or
    follower pays, term for term, the cost it pays in today's joint solve:
    byte-identical."""
    mode: str
    config: SolverConfig
    leading_tone: tuple[int | None, ...]
    contour_targets: tuple[int, ...]
    figure_targets: tuple[int | None, ...] | None
    final_pl: int | None

    def __call__(
        self,
        *,
        grid_index: int,
        prev_prev_pl: int | None,
        prev_pl: int,
        curr_pl: int,
        beat: str,
        phrase_frac: float,
    ) -> float:
        figure_t: int | None = (
            self.figure_targets[grid_index]
            if self.figure_targets is not None else None
        )
        pp_deg: int | None = (
            self._degree(prev_prev_pl) if prev_prev_pl is not None else None
        )
        return _voice_melodic_cost(
            pp=prev_prev_pl,
            pv=prev_pl,
            cc=curr_pl,
            deg=self._degree(curr_pl),
            beat=beat,
            phrase_frac=phrase_frac,
            final_pl=self.final_pl,
            chord_tones=self.chord_tones[grid_index],
            lt_deg=self.leading_tone[grid_index],
            figure_t=figure_t,
            contour_t=self.contour_targets[grid_index],
            cfg=self.config,
            pp_deg=pp_deg,
            pv_deg=self._degree(prev_pl),
            mode=self.mode,
        ) + self._register_cost(curr_pl)


@dataclass(frozen=True)
class WalkingCostProfile:
    """The walking realiser's YAML cost weights (data/texture/functions.yaml).
    First-guess; ear-tuned in F6 (design section 6)."""
    chord_tone_attack: float
    static_penalty: float
    leap_penalty: float


@dataclass(frozen=True)
class WalkingCost(_VoiceCostBase):
    """walking: a chord tone on EVERY attack (the harmonic floor) plus directed
    stepwise motion -- a repeat is penalised (a walking line moves) and a leap
    is penalised per step beyond a single step (section 3.4). Built from the
    profile weights, not the thematic bricks."""
    profile: WalkingCostProfile

    def __call__(
        self,
        *,
        grid_index: int,
        prev_prev_pl: int | None,
        prev_pl: int,
        curr_pl: int,
        beat: str,
        phrase_frac: float,
    ) -> float:
        total: float = 0.0
        chord: frozenset[int] | None = self.chord_tones[grid_index]
        if chord is not None and self._degree(curr_pl) not in chord:
            total += self.profile.chord_tone_attack
        step: int = abs(curr_pl - prev_pl)
        if step == 0:
            total += self.profile.static_penalty
        elif step >= 2:
            total += self.profile.leap_penalty * (step - 1)
        return total + self._register_cost(curr_pl)


@dataclass(frozen=True)
class FillerCostProfile:
    """The filler realiser's YAML cost weights (data/texture/functions.yaml).
    First-guess; ear-tuned in F6 (design section 6)."""
    motion_penalty: float
    chord_completion: float


@dataclass(frozen=True)
class FillerCost(_VoiceCostBase):
    """filler: inner harmonic completion -- minimise motion (sustained inner
    glue) and complete the chord on attacks (section 3.4). A low filler under a
    static harmony is the pedal behaviour (FD-5)."""
    profile: FillerCostProfile

    def __call__(
        self,
        *,
        grid_index: int,
        prev_prev_pl: int | None,
        prev_pl: int,
        curr_pl: int,
        beat: str,
        phrase_frac: float,
    ) -> float:
        total: float = self.profile.motion_penalty * abs(curr_pl - prev_pl)
        chord: frozenset[int] | None = self.chord_tones[grid_index]
        if chord is not None and self._degree(curr_pl) not in chord:
            total += self.profile.chord_completion
        return total + self._register_cost(curr_pl)


# ---------------------------------------------------------------------------
# Cost-profile data (data/texture/functions.yaml, A003)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class FunctionCostProfiles:
    """The loaded walking / filler cost profiles. lead / follower carry no
    profile -- they reuse the shared melodic SSOT unchanged."""
    walking: WalkingCostProfile
    filler: FillerCostProfile


def _require_cost_block(funcs: dict, name: str, path: Path) -> dict:
    profile: object = funcs.get(name)
    assert isinstance(profile, dict), (
        f"{path}: function {name!r} is missing or not a mapping"
    )
    cost: object = profile.get("cost")
    assert isinstance(cost, dict), (
        f"{path}: function {name!r} must declare a 'cost' profile (a mapping of "
        f"named weights) for its realiser (FD-9 / section 3.4)"
    )
    return cost


def _require_weight(
    cost: dict, key: str, name: str, path: Path, *, positive: bool = False,
) -> float:
    assert key in cost, (
        f"{path}: {name!r} cost profile is missing the {key!r} weight"
    )
    value: float = float(cost[key])
    assert value >= 0.0, (
        f"{path}: {name!r} cost weight {key!r} must be non-negative "
        f"(it is a penalty), got {value}"
    )
    assert not positive or value > 0.0, (
        f"{path}: {name!r} cost weight {key!r} must be positive -- it is the "
        f"function's defining behaviour (section 3.4); got {value}"
    )
    return value


def load_function_cost_profiles(path: Path = FUNCTIONS_PATH) -> FunctionCostProfiles:
    """Parse the walking / filler `cost` profiles from data/texture/functions.yaml
    (A003). Asserts each required weight is present -- a profile missing a weight
    is rejected here, not silently zeroed at cost time (the falsifiable gate).
    The function-name <-> FUNCTIONS agreement is the planner loader's concern
    (`load_function_profiles`); this reads only the executor's `cost` blocks."""
    assert path.exists(), (
        f"function cost-profile data missing: {path}. The Texture realiser "
        f"family needs data/texture/functions.yaml (section 3.4)."
    )
    with path.open(encoding="utf-8") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict) and "functions" in data, (
        f"{path}: expected a mapping with a top-level 'functions' key"
    )
    funcs: object = data["functions"]
    assert isinstance(funcs, dict), f"{path}: 'functions' must be a mapping"

    w_cost: dict = _require_cost_block(funcs, WALKING_FUNCTION, path)
    f_cost: dict = _require_cost_block(funcs, FILLER_FUNCTION, path)
    walking: WalkingCostProfile = WalkingCostProfile(
        chord_tone_attack=_require_weight(
            w_cost, "chord_tone_attack", WALKING_FUNCTION, path, positive=True,
        ),
        static_penalty=_require_weight(w_cost, "static_penalty", WALKING_FUNCTION, path),
        leap_penalty=_require_weight(w_cost, "leap_penalty", WALKING_FUNCTION, path),
    )
    filler: FillerCostProfile = FillerCostProfile(
        motion_penalty=_require_weight(
            f_cost, "motion_penalty", FILLER_FUNCTION, path, positive=True,
        ),
        chord_completion=_require_weight(f_cost, "chord_completion", FILLER_FUNCTION, path),
    )
    return FunctionCostProfiles(walking=walking, filler=filler)


# ---------------------------------------------------------------------------
# Shared per-voice construction
# ---------------------------------------------------------------------------

# The F5 tessitura per-step pull weight (design section 3.6). Module-private:
# the register-pull is a single-module executor concern (the operator's
# constant-scoping ruling, 2026-06-24). First-guess magnitude -- the SHAPE (a
# linear pull toward the function-derived target) is fixed; the number is
# ear-tuned in F6 alongside the placement fractions and the walking/filler
# magnitudes (design section 6). Sane against the O(1-3) melodic/profile costs:
# a voice three steps off its target pays ~1.8, comparable to a chord-tone miss.
_TESSITURA_PULL_WEIGHT: float = 0.6


def _register_pull(tessitura_target: int | None) -> RegisterPull | None:
    """Build the F5 register-pull from a request's tessitura target, or `None`
    when the request carries no target (the keyboard / unscheduled path) -- which
    leaves the realiser's register term inert and the contribution
    byte-identical to the pre-F5 one (the equivalence + degeneracy guards)."""
    if tessitura_target is None:
        return None
    return RegisterPull(target=tessitura_target, weight=_TESSITURA_PULL_WEIGHT)


@dataclass(frozen=True)
class _VoiceSkeleton:
    """The grid / domain / chord-tone scaffolding every realiser shares,
    built the same way the joint solve builds it (so a thematic contribution's
    domain and chord-tone lookups match the joint solve's, byte-identical)."""
    grid_pos: tuple[GridPosition, ...]
    pl_low: int
    pl_high: int
    domain: tuple[DomainCell, ...]
    chord_tones: tuple[frozenset[int] | None, ...]


def _voice_skeleton(
    request: RealiseRequest,
    *,
    grid: list[tuple[Fraction, Fraction]],
    chord_tones: list[frozenset[int]] | None,
    leading_tone: list[int | None] | None,
) -> _VoiceSkeleton:
    """Build the grid_pos / domain / chord scaffolding on `grid` with the given
    per-cell harmonic context. For lead / follower `grid` is the voice's own
    `rhythm_grid` and the context is the voice's own arrays (the identity, so the
    skeleton matches the joint solve's pre-F4b build byte-for-byte). For walking /
    filler `grid` is the COMPUTED attack grid (FD-10) and the context is sourced
    from the harmonic grid at the computed onsets (`_foundation_grid`)."""
    v: PairVoiceInput = request.voice
    grid_pos: list[GridPosition] = _build_grid(
        rhythm_grid=grid, knots=v.knots, metre=request.metre,
        chord_tones_per_beat=chord_tones,
        leading_tone_per_beat=leading_tone,
    )
    # Widen the pl band to cover all knot pls -- the skeleton is authoritative,
    # exactly as the joint solve widens lows[i] / highs[i]. The band stays WIDE
    # (it covers the hard knots); the capability compass bound is applied to the
    # FREE enumeration in `_joint_legal_anchor` (#0111 Stage 2.1, cap_filter_pls).
    lo: int = min([v.pl_low] + [k.pitch_level for k in v.knots])
    hi: int = max([v.pl_high] + [k.pitch_level for k in v.knots])
    legals, anchors = _joint_legal_anchor(
        grid_pos, lo, hi, v.knot_window, v.knot_soft_last,
        v.comp_pl_low, v.comp_pl_high, v.allowed_pls,
    )
    domain: tuple[DomainCell, ...] = tuple(
        DomainCell(legal_pls=tuple(legals[i]), anchor=anchors[i])
        for i in range(len(grid_pos))
    )
    chord: tuple[frozenset[int] | None, ...] = tuple(
        gp.chord_tones for gp in grid_pos
    )
    return _VoiceSkeleton(
        grid_pos=tuple(grid_pos), pl_low=lo, pl_high=hi,
        domain=domain, chord_tones=chord,
    )


def _homogeneous_context(
    request: RealiseRequest,
) -> tuple[
    list[tuple[Fraction, Fraction]],
    list[frozenset[int]] | None,
    list[int | None] | None,
]:
    """The voice's own grid + harmonic arrays -- the identity context lead /
    follower (and the F3 cost-shape unit tests) realise on, leaving the grid the
    voice's `rhythm_grid` unchanged (byte-identical)."""
    v: PairVoiceInput = request.voice
    return list(v.rhythm_grid), v.chord_tones_per_beat, v.leading_tone_per_beat


def _foundation_grid(
    request: RealiseRequest, *, kind: str,
) -> tuple[
    list[tuple[Fraction, Fraction]],
    list[frozenset[int]] | None,
    list[int | None] | None,
]:
    """The COMPUTED attack grid + harmonic context for a foundation function
    (FD-10, D005: compute the rhythm from the harmonic budget). `kind` is
    'walking' (a steady pulse at the metre beat unit -- the moving floor) or
    'filler' (re-articulate only on a harmonic change, sustain between -- a low
    filler under a static harmony is the pedal, FD-5).

    Without a harmonic grid (the F3 cost-shape unit tests) there is no authority
    to compute or sample a heterogeneous grid against, so the homogeneous shared
    grid is emitted -- the cost SHAPE still applies, the grid does not change.

    The onset set ALWAYS unions in every knot onset and the first / last
    boundary, so no structural knot is dropped (an episode voice carries an
    interior knot per skeleton note -- `_build_grid` only pins a knot whose onset
    lands on a grid cell, and silently un-knots the rest) and the cross-rep seam
    anchors (seed / final) survive. A dropped knot is a hard error here, not a
    silent free-floating pitch."""
    v: PairVoiceInput = request.voice
    if request.harmonic_grid is None:
        return _homogeneous_context(request)
    assert request.frame_key is not None, (
        "a computed foundation grid needs frame_key alongside harmonic_grid "
        "(the harmonic context is read in the frame key, F4b / section 3.4)"
    )
    first: Fraction = v.rhythm_grid[0][0]
    last: Fraction = v.rhythm_grid[-1][0]
    span_end: Fraction = v.rhythm_grid[-1][0] + v.rhythm_grid[-1][1]
    raw: set[Fraction] = _foundation_onsets(
        kind=kind, request=request, first=first, last=last,
    )
    onsets: list[Fraction] = sorted(
        (raw | {k.onset for k in v.knots} | {first, last})
    )
    onsets = [o for o in onsets if first <= o <= last]
    knot_onsets: set[Fraction] = {k.onset for k in v.knots}
    missing: set[Fraction] = knot_onsets - set(onsets)
    assert not missing, (
        f"computed {kind} grid dropped knot onsets {sorted(missing)} -- a "
        f"structural pitch would float free (FD-10 union must cover every knot)"
    )
    assert onsets[0] == first and onsets[-1] == last, (
        f"computed {kind} grid must open on {first} and close on {last} (the "
        f"seam anchors); got [{onsets[0]}, {onsets[-1]}]"
    )
    grid: list[tuple[Fraction, Fraction]] = [
        (o, (onsets[i + 1] if i + 1 < len(onsets) else span_end) - o)
        for i, o in enumerate(onsets)
    ]
    from planner.harmonic_planner import (  # local: avoid a module-load cycle
        chord_context_at_onsets,
        leading_tone_context_at_onsets,
    )
    chord: list[frozenset[int]] = chord_context_at_onsets(
        harmonic_grid=request.harmonic_grid, frame_key=request.frame_key,
        onsets=onsets,
    )
    lt: list[int | None] = leading_tone_context_at_onsets(
        harmonic_grid=request.harmonic_grid, frame_key=request.frame_key,
        onsets=onsets,
    )
    assert len(chord) == len(grid) == len(lt), (
        f"computed {kind} context length {len(chord)}/{len(lt)} != grid "
        f"{len(grid)} -- the per-cell arrays must align with the attack grid"
    )
    return grid, chord, lt


def _foundation_onsets(
    *, kind: str, request: RealiseRequest, first: Fraction, last: Fraction,
) -> set[Fraction]:
    """The function-specific attack onsets over [first, last) BEFORE the knot /
    boundary union: walking subdivides at the metre beat unit, PHASE-LOCKED to
    the span start (`first + n*beat`, not the absolute bar grid -- so an upbeat
    span still walks evenly from its own opening); filler re-articulates at each
    harmonic change within the span (sustained between). The first-guess beat
    subdivision is ear-tuned in F6 (design section 6). The dispatch is over the
    two foundation kinds this private helper serves, not the full vocabulary."""
    if kind == WALKING_FUNCTION:
        beat: Fraction = Fraction(1, request.metre[1])
        out: set[Fraction] = set()
        o: Fraction = first
        while o < last:
            out.add(o)
            o += beat
        return out
    assert kind == FILLER_FUNCTION, (
        f"_foundation_onsets serves only walking / filler, got {kind!r}"
    )
    assert request.harmonic_grid is not None  # _foundation_grid guarantees it
    return {
        s.start for s in request.harmonic_grid.slots
        if first < s.start < last
    }


def _final_pl(voice: PairVoiceInput, grid_pos: tuple[GridPosition, ...]) -> int | None:
    """The phrase-position target the melodic cost steers toward at cadence,
    computed exactly as the joint solve's `finals[i]`: a soft last knot is
    steered by its pull (not pinned), else the explicit final pl, else the last
    knot's skeleton pl."""
    if voice.knot_soft_last and voice.knot_window > 0:
        return None
    if voice.final_pl is not None:
        return voice.final_pl
    return grid_pos[-1].knot_pl


# ---------------------------------------------------------------------------
# The realisers (section 3.4)
# ---------------------------------------------------------------------------


def _thematic_contribution(
    request: RealiseRequest, *, require_lead_material: bool,
) -> VoiceContribution:
    """lead / follower share this builder: same grid, domain, and per-transition
    melodic cost (`ThematicCost` over `_voice_melodic_cost`). The follower
    additionally requires `lead_material` -- the FD-5 referential input (the
    lead's recent motif). In F3 the input is required by the contract but does
    not yet alter the cost (the imitation dialect is F6, design section 6), so
    the follower cost stays byte-identical to today's per-voice cost."""
    v: PairVoiceInput = request.voice
    assert not require_lead_material or request.lead_material is not None, (
        "the follower carries thematic material REFERENTIALLY -- it needs the "
        "lead's recent motif as input (FD-5 / section 3.4); pass lead_material"
    )
    # A thematic voice keeps the voice's OWN grid (F4b): its figure / contour
    # arrays are index-aligned to rhythm_grid, so the computed-grid path (FD-10)
    # is walking / filler only. The figure-driven lead grid (section 3.4) is an
    # F6 refinement; pin the homogeneous grid here so the index-keyed cost reads
    # stay valid and the contribution stays byte-identical.
    grid, chord_ctx, lt_ctx = _homogeneous_context(request)
    skel: _VoiceSkeleton = _voice_skeleton(
        request, grid=grid, chord_tones=chord_ctx, leading_tone=lt_ctx,
    )
    contour: list[int] = _compute_contour_targets(
        grid=list(skel.grid_pos), pl_low=skel.pl_low, pl_high=skel.pl_high,
        contour_apex=v.contour_apex, contour_apex_pos=v.contour_apex_pos,
    )
    leading_tone: tuple[int | None, ...] = tuple(
        gp.leading_tone_degree for gp in skel.grid_pos
    )
    figure: tuple[int | None, ...] | None = (
        tuple(v.figure_targets) if v.figure_targets is not None else None
    )
    assert len(contour) == len(skel.grid_pos), "contour misaligned with the grid"
    assert figure is None or len(figure) == len(skel.grid_pos), (
        "figure_targets misaligned with the grid (thematic stays homogeneous)"
    )
    cost: ThematicCost = ThematicCost(
        opening_degree=v.opening_degree,
        chord_tones=skel.chord_tones,
        base_pos=v.base_pos,
        register_pull=_register_pull(request.tessitura_target),
        mode=request.mode,
        config=request.config,
        leading_tone=leading_tone,
        contour_targets=tuple(contour),
        figure_targets=figure,
        final_pl=_final_pl(v, skel.grid_pos),
    )
    contribution: VoiceContribution = VoiceContribution(
        grid=tuple(v.rhythm_grid), domain=skel.domain, cost=cost,
        grid_positions=skel.grid_pos,
    )
    assert contribution.grid == tuple(v.rhythm_grid), (
        "a thematic (lead / follower) contribution must keep the voice's own "
        "rhythm_grid in F4b (the computed grid is walking / filler only)"
    )
    return contribution


def _make_lead(request: RealiseRequest) -> VoiceContribution:
    """The EPISODE lead (co-equal motivic foreground), distinct from a voice
    STATING the subject (that is OD-1 frozen context, not a function). It
    carries its own thematic material, so no `lead_material` is required. The
    figure-driven grid, widest melodic freedom and foreground tessitura the
    design assigns the lead are F4 / F5 refinements; in F3 the lead and follower
    contributions coincide except for the follower's referential-input
    requirement (FD-9: they unify at the contributor altitude)."""
    return _thematic_contribution(request, require_lead_material=False)


def _make_follower(request: RealiseRequest) -> VoiceContribution:
    """The follower: defers to the lead and answers it referentially. Requires
    `lead_material` (FD-5) -- without the lead's motif as input it degrades to
    inert deference, the lifeless case the model exists to cure."""
    return _thematic_contribution(request, require_lead_material=True)


def _foundation_skeleton(
    request: RealiseRequest, *, kind: str,
) -> tuple[list[tuple[Fraction, Fraction]], _VoiceSkeleton]:
    """The COMPUTED grid (FD-10) + its skeleton for a foundation function,
    shared by walking and filler (they diverge only in the cost shape). Returns
    the grid (to publish as the contribution's grid) and the skeleton (domain /
    grid_positions / chord)."""
    grid, chord_ctx, lt_ctx = _foundation_grid(request, kind=kind)
    skel: _VoiceSkeleton = _voice_skeleton(
        request, grid=grid, chord_tones=chord_ctx, leading_tone=lt_ctx,
    )
    return grid, skel


def _make_walking(request: RealiseRequest) -> VoiceContribution:
    """The walking foundation: a moving harmonic floor. F4b computes a steady
    grid at the metre beat unit (FD-10, D005) when a harmonic grid is supplied;
    without one it emits the homogeneous shared grid (the cost shape still
    applies). The cost rewards a chord tone on every attack plus directed step
    motion."""
    v: PairVoiceInput = request.voice
    grid, skel = _foundation_skeleton(request, kind=WALKING_FUNCTION)
    profile: WalkingCostProfile = load_function_cost_profiles().walking
    cost: WalkingCost = WalkingCost(
        opening_degree=v.opening_degree, chord_tones=skel.chord_tones,
        base_pos=v.base_pos, register_pull=_register_pull(request.tessitura_target),
        profile=profile,
    )
    return VoiceContribution(
        grid=tuple(grid), domain=skel.domain, cost=cost,
        grid_positions=skel.grid_pos,
    )


def _make_filler(request: RealiseRequest) -> VoiceContribution:
    """The filler: inner harmonic completion. F4b computes a sparse / sustained
    grid that re-articulates only on a harmonic change (FD-10) when a harmonic
    grid is supplied; without one it emits the homogeneous shared grid. A low
    filler under a static harmony re-articulates nowhere -- one sustained note,
    the pedal behaviour (FD-5). The cost minimises motion and completes the
    chord."""
    v: PairVoiceInput = request.voice
    grid, skel = _foundation_skeleton(request, kind=FILLER_FUNCTION)
    profile: FillerCostProfile = load_function_cost_profiles().filler
    cost: FillerCost = FillerCost(
        opening_degree=v.opening_degree, chord_tones=skel.chord_tones,
        base_pos=v.base_pos, register_pull=_register_pull(request.tessitura_target),
        profile=profile,
    )
    return VoiceContribution(
        grid=tuple(grid), domain=skel.domain, cost=cost,
        grid_positions=skel.grid_pos,
    )


# ---------------------------------------------------------------------------
# The registry (A001 / A003: dispatch on data, no if-chain over names)
# ---------------------------------------------------------------------------

Realiser = Callable[[RealiseRequest], VoiceContribution]

REALISERS: dict[str, Realiser] = {
    LEAD_FUNCTION: _make_lead,
    FOLLOWER_FUNCTION: _make_follower,
    WALKING_FUNCTION: _make_walking,
    FILLER_FUNCTION: _make_filler,
}


def realise(*, function: str, request: RealiseRequest) -> VoiceContribution:
    """Dispatch to the realiser for `function` (the registry key, = the voice's
    scheduled FunctionSchedule entry). A function with no realiser is a hard
    error -- the registry must cover the whole FUNCTIONS vocabulary (a test
    pins it)."""
    realiser: Realiser | None = REALISERS.get(function)
    assert realiser is not None, (
        f"no realiser for function {function!r}; the registry covers "
        f"{sorted(REALISERS)} -- the vocabulary is {sorted(FUNCTIONS)} "
        f"(A003 drift, FD-5 / section 3.4)"
    )
    return realiser(request)
