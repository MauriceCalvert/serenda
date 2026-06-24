"""CP-SAT constraint solver for pitch sequences."""

import dataclasses
from fractions import Fraction
from typing import Protocol

from ortools.sat.python import cp_model

from subject_generator.sg_constants import (
    CONSONANT_INTERVAL_CLASSES,
    STRONG_BEAT_DISSONANCE_CLASS_WEIGHTS,
)
from subject_generator.harmony import (
    consonant_cs_degrees,
    degree_distance,
)
from subject_generator.metre import degree_sounding_at, is_strong_beat_onset

__all__ = [
    "CounterpointSpec",
    "CounterpointWeights",
    "FixedVoice",
    "MelodicSpec",
    "ObjectiveWeights",
    "RegisterBounds",
    "SolverContext",
    "solve_pitch_sequence",
]


# ---------------------------------------------------------------------------
# Module-level derived lookup tables
# ---------------------------------------------------------------------------

_WEAK_COST_TUPLES: list[tuple[int, int, int]] = [
    (a, b, abs(degree_distance(d1=a, d2=b)))
    for a in range(1, 8) for b in range(1, 8)
]

_NON_ASCENDING_PAIRS: list[tuple[int, int]] = [
    (a, b)
    for a in range(1, 8) for b in range(1, 8)
    if degree_distance(d1=a, d2=b) <= 0
]

_STEP_PAIRS: frozenset[tuple[int, int]] = frozenset(
    (a, b) for a in range(1, 8) for b in range(1, 8)
    if abs(degree_distance(d1=a, d2=b)) == 1
)

_NON_STEP_PAIRS: list[tuple[int, int]] = [
    (a, b) for a in range(1, 8) for b in range(1, 8)
    if (a, b) not in _STEP_PAIRS
]

_VALID_PAIRS_BY_INTERVAL: dict[int, list[tuple[int, int]]] = {
    interval: [
        (a, b) for a in range(1, 8) for b in range(1, 8)
        if (b - a) == interval or (b - a + 7) == interval or (b - a - 7) == interval
    ]
    for interval in range(-6, 7)
}

# The DEGREE-CLASS (mod 7) perfect-interval set: unison/octave (0) and fifth
# (4 diatonic steps). This is the deliberately weaker pre-realisation predicate
# (#0087): it operates on degree classes, not realised MIDI, so it cannot see
# the sustain-masked common offsets the checker's MIDI authority
# (piece_checker.is_parallel_perfect_pair) catches. The fork is intentional;
# the only requirement (#0087) is that its perfect-class literal be named, not
# re-typed inline. Module-private by reach: only _build_parallel_forbidden_pairs
# uses it.
_PERFECT_DEGREE_CLASSES: frozenset[int] = frozenset({0, 4})


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class FixedVoice:
    degrees: list[int]
    durations: list[Fraction]
    onsets: list[Fraction]
    distance: int
    consonance_only: bool = False
    # #0028 ask 1: the voice's explicit pitch-level contour. When present,
    # the solver couples the solved voice against this voice at the
    # REALISED pitch level over the union of common offsets (not just the
    # solved voice's strong-beat attacks, %7) -- catching a solved-voice
    # attack during a sustained note and the realised octave. Empty keeps
    # the legacy degree-class strong-beat coupling only (byte-identical).
    pitch_levels: list[int] = dataclasses.field(default_factory=list)


@dataclasses.dataclass(frozen=True)
class ObjectiveWeights:
    """Subject-melodic objective weights, read on EVERY solve (subject and CS
    alike). The counterpoint-only weights (contrary motion, suspension bonuses,
    strong-beat dissonance price) live on ``CounterpointWeights`` -- they are
    read only behind a ``fixed_voices``/suspension gate, so they have no home
    here. ``line_span_*`` STAYS: block H is voice-agnostic (no ``fixed_voices``
    gate), so its weights are core, not CS."""

    figure_weight: int
    ascending_bonus: int
    span_bonus: int = 0
    leap_bonus: int = 0
    span_excess_penalty: int = 0
    span_soft_limit: int = 10
    stepwise_bonus: int = 0
    # #0027 Move 4: line span (the two voices' coupling width) as a
    # RELAXABLE texture cost rather than a hard post-hoc reject -- the
    # solve prefers a line within the soft target, widening only when a
    # sanctioned gesture cannot be kept coupled. 0 = no term (the cost is
    # off; the solve is unchanged).
    line_span_excess_penalty: int = 0
    line_span_soft_target: int = 13
    # Direction-continuity reward (#0088): bonus per consecutive interval pair
    # that shares melodic direction, penalising zigzag lines. Threaded through
    # the weights dataclass like every sibling objective term rather than left
    # inline in the model build; the default reproduces the frozen value.
    continuity_weight: int = 40


@dataclasses.dataclass(frozen=True)
class CounterpointWeights:
    """The counterpoint-only objective weights -- read only behind a
    ``fixed_voices`` (contrary motion, strong-beat dissonance) or suspension
    (the two suspension bonuses) gate. The subject path passes a default
    ``CounterpointWeights()`` (all 0); each CS contributor hits its
    ``if weight > 0`` gate and emits nothing, so re-homing these values out of
    ``ObjectiveWeights`` is model-invisible (the proto carries no field names;
    the same 0 reaches the same gate)."""

    # Reward per strong-beat contrary move against a fixed voice (CS only).
    contrary_motion_bonus: int = 0
    # #0036: price (do not constrain) an unprepared strong-beat dissonance at a
    # fixed-voice attack landing DURING a CS sustain -- the common offset
    # Step 2's attack-only consonance gate cannot see (D013). 0 = no term. CS
    # only.
    strong_beat_dissonance_penalty: int = 0
    # #0037 suspension bonuses (CS only, gated alongside a single fixed voice).
    suspension_individual_bonus: int = 0
    suspension_chain_bonus: int = 0


@dataclasses.dataclass(frozen=True)
class MelodicSpec:
    """The subject-melodic core read on every solve (subject and CS alike).

    These fields describe the melodic-rhythmic shape the solver realises:
    the mode, metre, rhythm, beat classification, junction context, contour,
    and the leap/recurrence caps. The countersubject path reads several of
    them too (``strong_indices``, ``metre``, ``durations``, ``zone_onset``,
    ``harmonic_slots``) -- that read is ONE-DIRECTIONAL: the CS-specific terms
    depend on this core, never the reverse, mirroring the section-2 inversion
    in the decomposition design.

    ``inversion_distances`` lives here, NOT in ``CounterpointSpec``: it is read
    by ``consonant_cs_degrees`` on every strong beat even with zero fixed
    voices (the tonic-chord seed), so it is part of the strong-beat-consonance
    core, not a CS-only field (decomposition sec 7.2).
    """

    mode: str
    metre: tuple[int, int]
    harmonic_slots: list[str]
    inversion_distances: list[int]
    durations: list[Fraction]
    zone_onset: Fraction
    strong_indices: list[int]
    weak_indices: list[int]
    kopfmotiv_intervals: tuple[int, ...] | None
    zone_tag: str
    closing_degrees: frozenset[int] | None
    tonic_max_recurrence: int
    max_leap_diatonic: int
    contour: str
    prefix_degrees: list[int] | None = None
    preceding_degree: int | None = None


@dataclasses.dataclass(frozen=True)
class RegisterBounds:
    """Register/tessitura constraints: span, descent floor, and pitch-level
    bounds. All optional -- their absence means the corresponding constraint
    is not emitted."""

    max_span_diatonic: int | None = None
    max_descent_diatonic: int | None = None
    initial_pitch_level: int = 0
    global_pl_bounds: tuple[int, int] | None = None
    tessitura_pl_bounds: tuple[int, int] | None = None


@dataclasses.dataclass(frozen=True)
class CounterpointSpec:
    """The genuinely CS-only fields -- read only when ``fixed_voices`` is
    non-empty (or, for ``suspension_types``, alongside the CS suspension
    bonuses). The subject path leaves these at their empty defaults, so every
    CS-gated block is inert there."""

    fixed_voices: list[FixedVoice] = dataclasses.field(default_factory=list)
    suspension_types: frozenset[str] = dataclasses.field(default_factory=frozenset)
    variable_intervals: frozenset[int] = dataclasses.field(default_factory=frozenset)
    stretto_offsets: list[Fraction] | None = None


@dataclasses.dataclass(frozen=True)
class SolverContext:
    """Container grouping the solver's inputs into named sub-objects.

    The solver reads ``ctx.melodic.<field>``, ``ctx.register.<field>`` and
    ``ctx.counterpoint.<field>``; ``objective_weights``,
    ``counterpoint_weights`` and ``time_limit_ms`` are infrastructure and stay
    top-level (decomposition sec 7.2; M004). The CS contributors read
    ``ctx.counterpoint_weights.<f>``; the core melodic terms read
    ``ctx.objective_weights.<f>``.
    """

    melodic: MelodicSpec
    register: RegisterBounds
    counterpoint: CounterpointSpec
    objective_weights: ObjectiveWeights
    counterpoint_weights: CounterpointWeights
    time_limit_ms: int


# ---------------------------------------------------------------------------
# ModelContribution protocol + BuildState (Wave 4a-2)
# ---------------------------------------------------------------------------
#
# ``solve_pitch_sequence`` builds one CP-SAT model as an ORDERED sequence of
# constraint/variable/objective-term emissions. CP-SAT byte-identity is the
# var-creation-index order plus the add_*/objective-append ordinal, so the
# model is reproducible only if that emission sequence never moves. Wave 4a-2
# wraps each former inline block as a ``ModelContribution`` whose ``emit`` is a
# VERBATIM move of the block body -- same ``model.*`` call sequence, same
# var-creation order -- with the cross-block locals re-homed onto ``BuildState``
# so no contributor recomputes a var at a drifted creation index. The driver
# runs the contributors in list order, so the wrap is emission-order-preserving
# by construction. Nothing relocates to another module this wave (that is 4b).

# Sentinel set on ``BuildState.aborted`` in place of the inline ``return None``
# that Step 2 used when a strong-beat consonance gate empties. The driver reads
# it after each ``emit`` and returns None, preserving the original early-out.
ABORT: bool = True


@dataclasses.dataclass
class BuildState:
    """Mutable scratch threaded through the contributors in emission order.

    INTENTIONALLY NOT frozen (L022's exemption: "Mutable state is permitted ...
    in local function variables"). ``BuildState`` is the local accumulator of a
    single ``solve_pitch_sequence`` call -- it never crosses a call boundary as
    a shared object; ``emit`` mutates it in place so each ``add_*`` keeps its
    exact append ordinal (batching would reorder). It carries the COMPLETE
    cross-block locals: omitting any would force a contributor to recompute it,
    creating a CP-SAT var at a drifted creation index and breaking byte
    identity (spec sec 2).

    Lifecycle of the late-bound fields (created by the contributor that owns
    them; ``None`` until then):
      * ``pl``          -- list, created by ``_PitchLevels`` (idx 6)
      * ``span_tuples`` -- list, created by ``_Pl0Anchor`` (idx 7)
      * ``pl_min``/``pl_max``/``span_lo``/``span_hi`` -- created by
        ``_SpanBlock`` (idx 10) only when ``n >= 2``; ``pl_min``/``pl_max`` are
        read by the span-excess penalty (idx 17) by IDENTITY, ``span_lo``/
        ``span_hi`` by the line-span cost (idx 18); both pairs are DISTINCT
        ``cp_model.IntVar`` handles and are NEVER recomputed.
      * ``rep_bool``    -- dict, written by ``_SuspensionReification`` (idx 1),
        read by idx 2 (susp_cons gate), idx 8, idx 14, idx 24.
    """

    # --- var-index spine (drawn by _build_core_spine) ---
    model: cp_model.CpModel
    n: int
    onsets: list[Fraction]
    prefix_len: int
    max_span: int
    pl_lb: int
    pl_ub: int
    d: list[cp_model.IntVar]
    # --- late-bound, owned by the contributor noted in the docstring ---
    objective_terms: list[cp_model.LinearExpr]
    rep_bool: dict[int, cp_model.IntVar]
    aborted: bool = False
    pl: list[cp_model.IntVar] | None = None
    span_tuples: list[tuple[int, int, int, int]] | None = None
    pl_min: cp_model.IntVar | None = None
    pl_max: cp_model.IntVar | None = None
    span_lo: cp_model.IntVar | None = None
    span_hi: cp_model.IntVar | None = None


class ModelContribution(Protocol):
    """One ordered model-build step. ``emit`` is a verbatim move of the former
    inline block: it appends to ``st.model`` / ``st.objective_terms`` in
    emission order, reads/writes its cross-block locals via ``st.<field>``, and
    keeps its inline gate as the FIRST statement (early-return when the gate is
    false -- gates never move to the driver). A block that aborts mid-build sets
    ``st.aborted = ABORT`` instead of returning None."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        ...


def _build_core_spine(ctx: SolverContext, n: int) -> BuildState:
    """Draw the var-index spine that the contributors build on, then return the
    ``BuildState`` they thread.

    The spine is NOT a contributor: it owns the model object and creates the
    only variables that precede contributor idx 0 (the ``d_*`` degree vars at
    creation indices 0..n-1). Relocating any of it into the contributor list
    would renumber every later creation index and break byte identity, so it
    stays the dedicated prologue (spec sec 2/3). It also fixes the prefix
    degrees and pre-computes the pure-Python locals every later block reads --
    ``onsets``, ``prefix_len``, ``max_span``, ``pl_lb``/``pl_ub`` -- none of
    which create a CP-SAT var, so computing them here (rather than at their
    former inline positions) is model-invisible while keeping the contributors
    from recomputing them.
    """
    model: cp_model.CpModel = cp_model.CpModel()

    # Step 1: Variables
    d: list[cp_model.IntVar] = [
        model.new_int_var(lb=1, ub=7, name=f"d_{i}") for i in range(n)
    ]

    # Fix prefix degrees (kopfmotiv positions when CS body is solved together)
    if ctx.melodic.prefix_degrees is not None:
        for k in range(min(len(ctx.melodic.prefix_degrees), n)):
            model.add(d[k] == ctx.melodic.prefix_degrees[k])

    # Pre-compute onsets
    onsets: list[Fraction] = []
    pos: Fraction = ctx.melodic.zone_onset
    for dur in ctx.melodic.durations:
        onsets.append(pos)
        pos += dur

    # The prefix length read by the suspension, weak-budget, prefix-transition
    # and repeat-ban blocks (the former in-block ``prefix_n0``/``prefix_len``
    # are this same value; published once here so no block recomputes it).
    prefix_len: int = len(ctx.melodic.prefix_degrees) if ctx.melodic.prefix_degrees is not None else 0

    # Register span/tessitura bounds read by the pitch-level track and the
    # span/line-span blocks (no var creation here).
    max_span: int = ctx.register.max_span_diatonic if ctx.register.max_span_diatonic is not None else 14
    if ctx.register.tessitura_pl_bounds is not None:
        pl_lb: int = ctx.register.tessitura_pl_bounds[0]
        pl_ub: int = ctx.register.tessitura_pl_bounds[1]
    else:
        pl_lb = -max_span
        pl_ub = max_span

    return BuildState(
        model=model,
        n=n,
        onsets=onsets,
        prefix_len=prefix_len,
        max_span=max_span,
        pl_lb=pl_lb,
        pl_ub=pl_ub,
        d=d,
        objective_terms=[],
        rep_bool={},
    )


# ---------------------------------------------------------------------------
# Contributors (idx 0..24, emission order). Each ``emit`` is a verbatim move of
# the former inline block; the inline ``if <gate>:`` guard is the first
# statement (early-return when false). ``[CS]`` blocks relocate to
# countersubject.py in 4b; this wave keeps them inline here.
# ---------------------------------------------------------------------------


class _JunctionD0:
    """idx 0 (core). Step 1a: junction constraint -- step away from the
    preceding zone's last degree. Adds a constraint only (no var)."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Step 1a: Junction constraint — step away from preceding zone's last
        # degree.  Excludes distance 0 (repetition) so the fort must begin
        # with melodic movement, not a repeated pitch.  Uses bidirectional
        # intervals: any degree reachable within max_leap in either direction.
        if ctx.melodic.preceding_degree is not None:
            allowed_junction: list[int] = []
            for a in range(1, 8):
                if a == ctx.melodic.preceding_degree:
                    continue
                raw: int = a - ctx.melodic.preceding_degree
                dirs: tuple[int, int] = _both_directions(raw=raw)
                if any(abs(dd) <= ctx.melodic.max_leap_diatonic for dd in dirs):
                    allowed_junction.append(a)
            assert len(allowed_junction) > 0, (
                f"No degrees reachable from preceding_degree={ctx.melodic.preceding_degree} "
                f"within max_leap_diatonic={ctx.melodic.max_leap_diatonic} (excluding repetition)"
            )
            st.model.add_allowed_assignments(
                [st.d[0]], [(a,) for a in allowed_junction],
            )


class _SuspensionReification:
    """idx 1 ([CS], #0092 keep-live). Writes ``st.rep_bool``. The suspension
    reification block -- gated on a single fixed voice + a suspension bonus.
    Co-producer with idx 2 (``susp_cons_`` is born inside idx 2, gated on this
    block's ``rep_bool``)."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # #0037: suspension reification (CS only, gated on the suspension
        # weights). A real suspension is a note HELD into a strong beat where
        # it turns dissonant, then resolving DOWN by step; the realiser ties
        # the held equal-pitch pair (_tie_suspensions) into one sustained note
        # the R015 checker accepts. The held shape d[k]==d[k-1] is otherwise
        # forbidden three ways -- the adjacent-repeat ban, the a==b-free span
        # table, and Step 2's consonance gate -- so the pre-#0037 suspension
        # reward (pl[k]==pl[k-1]) could never reify and was dead. This block
        # opens each of those EXACTLY at a sanctioned suspension index and
        # nowhere else: a held repeat is admitted only as a prepared
        # (consonant at the prep onset) dissonance (the fixed voice has moved
        # underneath the held degree) that resolves down by step. When the
        # suspension weights are 0 (the subject path) susp_indices is empty
        # and every downstream guard is unchanged -- byte-identical to v8.
        # A suspension is a relationship between the solved voice and ONE
        # other voice: the held note is consonant against that voice at the
        # prep, dissonant when it moves, and resolves down. Reifying it
        # against a single fixed voice cannot keep it prepared/resolving
        # against a SECOND fixed voice, so a multi-fixed-voice solve (the
        # fugue's CS2, against subject + CS1) would emit a dissonance that is
        # a valid suspension against one voice and an unprepared clash against
        # the other. Restrict the feature to the single-fixed-voice case (the
        # 2-voice CS-vs-subject solve this finding targets, v1 scope); the
        # multi-voice suspension is deferred. len != 1 -> byte-identical.
        susp_active: bool = len(ctx.counterpoint.fixed_voices) == 1 and (
            ctx.counterpoint_weights.suspension_individual_bonus > 0
            or ctx.counterpoint_weights.suspension_chain_bonus > 0
        )
        prefix_n0: int = st.prefix_len
        susp_indices: list[int] = [
            k for k in ctx.melodic.strong_indices
            if susp_active and 1 <= k <= st.n - 2 and (k - 1) >= prefix_n0
        ]
        if susp_indices:
            fv_s: FixedVoice = ctx.counterpoint.fixed_voices[0]
            for k in susp_indices:
                r: cp_model.IntVar = st.model.new_bool_var(name=f"susp_rep_{k}")
                st.model.add(st.d[k] == st.d[k - 1]).only_enforce_if(r)
                st.model.add(st.d[k] != st.d[k - 1]).only_enforce_if(r.negated())
                st.rep_bool[k] = r
                fv_deg_prep: int = degree_sounding_at(
                    position=st.onsets[k - 1], onsets=fv_s.onsets, degrees=fv_s.degrees,
                )
                fv_deg_susp: int = degree_sounding_at(
                    position=st.onsets[k], onsets=fv_s.onsets, degrees=fv_s.degrees,
                )
                prep_consonant: list[tuple[int]] = [
                    (a,) for a in range(1, 8)
                    if (fv_deg_prep - a) % 7 in CONSONANT_INTERVAL_CLASSES
                ]
                susp_dissonant: list[tuple[int]] = [
                    (a,) for a in range(1, 8)
                    if (fv_deg_susp - a) % 7 not in CONSONANT_INTERVAL_CLASSES
                ]
                fv_deg_res: int = degree_sounding_at(
                    position=st.onsets[k + 1], onsets=fv_s.onsets, degrees=fv_s.degrees,
                )
                resolve_consonant: list[tuple[int]] = [
                    (a,) for a in range(1, 8)
                    if (fv_deg_res - a) % 7 in CONSONANT_INTERVAL_CLASSES
                ]
                # The held degree (d[k]==d[k-1]) must be consonant where it is
                # struck and dissonant where it is held; its step-down
                # resolution d[k+1] must land on a consonance. All three fire
                # only when the repeat actually fires.
                st.model.add_allowed_assignments([st.d[k]], prep_consonant).only_enforce_if(r)
                st.model.add_allowed_assignments([st.d[k]], susp_dissonant).only_enforce_if(r)
                st.model.add_allowed_assignments(
                    [st.d[k + 1]], resolve_consonant,
                ).only_enforce_if(r)


class _StrongBeatConsonanceGate:
    """idx 2 ([CS], core-seeded -- always fires). Step 2: strong-beat
    consonance, reading ``st.rep_bool`` (idx 1). Block B/C04 stays INLINE here
    (no ordinal of its own). May abort (sets ``st.aborted``). ``susp_cons_`` is
    born here, gated on idx 1's ``rep_bool``."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Step 2: Strong-beat consonance (C03 seed + per-voice R015), via the
        # shared predicate harmony.consonant_cs_degrees so the CS solve and the
        # #0056 dud filter agree exactly. The predicate seeds with the tonic
        # chord-membership set and applies the R014 relaxation -- yielding that
        # seed to per-voice consonance when the two conflict, instead of
        # reporting a false clang (the old inline gate failed the solve here,
        # manufacturing the #0056 double-counterpoint "duds").
        for k in ctx.melodic.strong_indices:
            onset_k: Fraction = st.onsets[k]
            fixed_at_k: list[tuple[int, int, bool]] = [
                (
                    degree_sounding_at(
                        position=onset_k, onsets=fv.onsets, degrees=fv.degrees,
                    ),
                    fv.distance,
                    fv.consonance_only,
                )
                for fv in ctx.counterpoint.fixed_voices
            ]
            allowed: list[int] = list(consonant_cs_degrees(
                fixed=fixed_at_k,
                inversion_distances=ctx.melodic.inversion_distances,
                mode=ctx.melodic.mode,
            ))
            # C04: Exclude variable intervals on strong beats (hard).
            if ctx.counterpoint.variable_intervals and ctx.counterpoint.fixed_voices:
                fv0: FixedVoice = ctx.counterpoint.fixed_voices[0]
                fv0_deg: int = degree_sounding_at(
                    position=onset_k,
                    onsets=fv0.onsets,
                    degrees=fv0.degrees,
                )
                non_variable: list[int] = [
                    a for a in allowed
                    if (fv0_deg - a) % 7 not in ctx.counterpoint.variable_intervals
                ]
                if non_variable:
                    allowed = non_variable
            if k in st.rep_bool:
                # #0037: a sanctioned suspension may hold a dissonance here.
                # Require d[k] consonant OR the held-repeat bool -- the repeat
                # carries its own prepared/dissonant/resolving validity. An
                # empty consonant set does not abort: the suspension is the
                # remaining feasible option.
                cons_k: cp_model.IntVar = st.model.new_bool_var(name=f"susp_cons_{k}")
                allowed_set: set[int] = set(allowed)
                st.model.add_allowed_assignments(
                    [st.d[k], cons_k],
                    [(a, 1) for a in allowed]
                    + [(a, 0) for a in range(1, 8) if a not in allowed_set],
                )
                st.model.add_bool_or([cons_k, st.rep_bool[k]])
                continue
            if not allowed:
                st.aborted = ABORT
                return
            st.model.add_allowed_assignments(
                [st.d[k]],
                [(a,) for a in allowed],
            )


class _WeakBeatBudget:
    """idx 3 (core). Step 3: weak-beat distance budget (C05)."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Step 3: Weak-beat distance budget (C05)
        # Total diatonic distance across all weak-beat steps may not exceed
        # n_weak + 5. Individual leaps are allowed; only the sum is capped.
        prefix_len: int = st.prefix_len
        weak_costs: list[cp_model.IntVar] = []
        for k in ctx.melodic.weak_indices:
            if k < prefix_len or k == 0:
                continue
            cost_k: cp_model.IntVar = st.model.new_int_var(
                lb=0, ub=6, name=f"wcost_{k}",
            )
            st.model.add_allowed_assignments(
                [st.d[k - 1], st.d[k], cost_k], _WEAK_COST_TUPLES,
            )
            weak_costs.append(cost_k)
        if weak_costs:
            budget: int = len(ctx.melodic.weak_indices) + 5
            st.model.add(sum(weak_costs) <= budget)


class _TonicRecurrence:
    """idx 4 (core). Step 4: tonic recurrence cap."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Step 4: Tonic recurrence
        if ctx.melodic.zone_tag != "kadenz" and ctx.melodic.tonic_max_recurrence < 99:
            tonic_bools: list[cp_model.IntVar] = []
            for k in range(st.n):
                is_tonic: cp_model.IntVar = st.model.new_bool_var(name=f"tonic_{k}")
                st.model.add(st.d[k] == 1).only_enforce_if(is_tonic)
                st.model.add(st.d[k] != 1).only_enforce_if(is_tonic.negated())
                tonic_bools.append(is_tonic)
            st.model.add(sum(tonic_bools) <= ctx.melodic.tonic_max_recurrence)


class _ClosingDegree:
    """idx 5 (core). Step 5: closing degree."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Step 5: Closing degree
        if ctx.melodic.closing_degrees is not None:
            st.model.add_allowed_assignments(
                [st.d[-1]],
                [(a,) for a in ctx.melodic.closing_degrees],
            )


class _PitchLevels:
    """idx 6 (core). Step 6+7+7b: pitch-level vars + junction pl[0]. Writes
    ``st.pl``."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Step 6+7+7b: Pitch-level tracking with bidirectional intervals.
        #
        # Each degree pair (a, b) has TWO valid diatonic intervals:
        #   raw = b - a          (e.g. 1->5 = +4, ascending fourth)
        #   alt = raw -/+ 7      (e.g. 1->5 = -3, descending third)
        # The solver picks the direction that satisfies contour + span + leap.
        # This replaces separate Step 6 (leap pairs) and Step 7 (contour pairs).
        pl: list[cp_model.IntVar] = [
            st.model.new_int_var(lb=st.pl_lb, ub=st.pl_ub, name=f"pl_{k}")
            for k in range(st.n)
        ]
        st.pl = pl

        # Junction: pl[0] from preceding zone (bidirectional).
        if ctx.melodic.preceding_degree is not None:
            junction_tuples: list[tuple[int, int]] = []
            for a in range(1, 8):
                raw: int = a - ctx.melodic.preceding_degree
                for dd in _both_directions(raw=raw):
                    if abs(dd) > ctx.melodic.max_leap_diatonic:
                        continue
                    jpl: int = ctx.register.initial_pitch_level + dd
                    if st.pl_lb <= jpl <= st.pl_ub:
                        junction_tuples.append((a, jpl))
            assert len(junction_tuples) > 0, (
                f"No valid junction pitch levels from preceding_degree="
                f"{ctx.melodic.preceding_degree} at initial_pitch_level={ctx.register.initial_pitch_level}"
            )
            st.model.add_allowed_assignments([st.d[0], pl[0]], junction_tuples)
        else:
            st.model.add(pl[0] == ctx.register.initial_pitch_level)


class _Pl0Anchor:
    """idx 7 (core). The bidirectional pl-transition table over all note pairs
    (the legacy 'pl0 anchor' span block). Writes ``st.span_tuples``."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        assert st.pl is not None
        pl: list[cp_model.IntVar] = st.pl
        # Bidirectional transition table: each (a, b) pair gets both directions,
        # filtered by max_leap_diatonic.
        span_tuples: list[tuple[int, int, int, int]] = []
        for a in range(1, 8):
            for b in range(1, 8):
                if a == b:
                    continue
                raw = b - a
                for dd in _both_directions(raw=raw):
                    if abs(dd) > ctx.melodic.max_leap_diatonic:
                        continue
                    for lv in range(st.pl_lb, st.pl_ub + 1):
                        nlv: int = lv + dd
                        if st.pl_lb <= nlv <= st.pl_ub:
                            span_tuples.append((a, b, lv, nlv))
        st.span_tuples = span_tuples


class _DegreePlCoupling:
    """idx 8 (core, reads ``st.span_tuples``/``st.rep_bool``/``st.prefix_len``).
    The per-transition degree<->pl coupling table, incl. the prefix-internal
    waiver and the suspension hold."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        assert st.pl is not None
        assert st.span_tuples is not None
        pl: list[cp_model.IntVar] = st.pl
        span_tuples: list[tuple[int, int, int, int]] = st.span_tuples
        prefix_len: int = st.prefix_len
        for k in range(st.n - 1):
            if k < prefix_len and k + 1 < prefix_len:
                # Prefix-internal transition: the degrees are fixed data
                # (the transformed CS kopfmotiv) whose intervals may
                # exceed this zone's leap cap, so the generic span table
                # cannot apply — but the pl track must still FOLLOW the
                # known degrees (#0021: unlinked prefix pls let the
                # objective park them on any shape, emitting degree/pl
                # mismatches that crashed the exordium's L025 writer).
                # Link pl to the known pair bidirectionally, cap waived.
                assert ctx.melodic.prefix_degrees is not None
                a_deg: int = ctx.melodic.prefix_degrees[k]
                b_deg: int = ctx.melodic.prefix_degrees[k + 1]
                deltas: tuple[int, int] | tuple[int] = (
                    (0,) if a_deg == b_deg
                    else _both_directions(raw=b_deg - a_deg)
                )
                prefix_tuples: list[tuple[int, int]] = [
                    (lv, lv + dd)
                    for dd in deltas
                    for lv in range(st.pl_lb, st.pl_ub + 1)
                    if st.pl_lb <= lv + dd <= st.pl_ub
                ]
                st.model.add_allowed_assignments(
                    [pl[k], pl[k + 1]], prefix_tuples,
                )
                continue
            # #0037: the transition INTO a sanctioned suspension index may be
            # a held repeat (same degree, same pitch level) -- the only way
            # d[k+1]==d[k] is allowed, and only with pl[k+1]==pl[k], so the
            # held note keeps its pitch. Every other transition is unchanged.
            tuples_here: list[tuple[int, int, int, int]] = span_tuples
            if (k + 1) in st.rep_bool:
                tuples_here = span_tuples + [
                    (a, a, lv, lv)
                    for a in range(1, 8)
                    for lv in range(st.pl_lb, st.pl_ub + 1)
                ]
            st.model.add_allowed_assignments(
                [st.d[k], st.d[k + 1], pl[k], pl[k + 1]], tuples_here,
            )


class _Contour:
    """idx 9 (core). Contour via pitch levels."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        assert st.pl is not None
        pl: list[cp_model.IntVar] = st.pl
        # Contour via pitch levels (replaces degree-pair classification).
        if ctx.melodic.zone_tag == "kadenz" and st.n >= 2:
            for k in range(st.n - 1):
                st.model.add(pl[k + 1] <= pl[k])
        elif ctx.melodic.zone_tag == "fortspinnung" and st.n >= 2:
            if ctx.melodic.contour == "ascending":
                st.model.add(pl[st.n - 1] >= pl[0])
            elif ctx.melodic.contour == "descending":
                st.model.add(pl[st.n - 1] <= pl[0])


class _SpanBlock:
    """idx 10 (core). Span constraint. Writes ``st.pl_min``/``st.pl_max`` and
    ``st.span_lo``/``st.span_hi`` (distinct IntVar handles, n >= 2 only)."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        assert st.pl is not None
        pl: list[cp_model.IntVar] = st.pl
        max_span: int = st.max_span
        # Span constraint.
        if st.n >= 2:
            pl_min: cp_model.IntVar = st.model.new_int_var(
                lb=st.pl_lb, ub=st.pl_ub, name="pl_min",
            )
            pl_max: cp_model.IntVar = st.model.new_int_var(
                lb=st.pl_lb, ub=st.pl_ub, name="pl_max",
            )
            st.model.add_min_equality(pl_min, pl)
            st.model.add_max_equality(pl_max, pl)
            if ctx.register.max_span_diatonic is not None:
                st.model.add(pl_max - pl_min <= max_span)

            if ctx.register.max_descent_diatonic is not None:
                st.model.add(pl_min >= -ctx.register.max_descent_diatonic)

            span_lo: cp_model.IntVar = pl_min
            span_hi: cp_model.IntVar = pl_max
            if ctx.register.global_pl_bounds is not None:
                prior_min, prior_max = ctx.register.global_pl_bounds
                eff_min: cp_model.IntVar = st.model.new_int_var(
                    lb=st.pl_lb, ub=st.pl_ub, name="eff_min",
                )
                eff_max: cp_model.IntVar = st.model.new_int_var(
                    lb=st.pl_lb, ub=st.pl_ub, name="eff_max",
                )
                st.model.add_min_equality(eff_min, [pl_min, st.model.new_constant(prior_min)])
                st.model.add_max_equality(eff_max, [pl_max, st.model.new_constant(prior_max)])
                st.model.add(eff_max - eff_min <= max_span)
                # The whole subject line (km+fort+kad) is the running global
                # span, so cost that, not this zone's local slice.
                span_lo = eff_min
                span_hi = eff_max
            st.pl_min = pl_min
            st.pl_max = pl_max
            st.span_lo = span_lo
            st.span_hi = span_hi


class _ParallelPerfectAvoidance:
    """idx 11 ([CS]). Step 8: pairwise parallel-fifth avoidance per fixed
    voice."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Step 8: Pairwise parallel-fifth avoidance (CS only)
        for fv in ctx.counterpoint.fixed_voices:
            prev_strong_k: int | None = None
            for k in ctx.melodic.strong_indices:
                if prev_strong_k is None:
                    prev_strong_k = k
                    continue
                fv_deg_prev: int = degree_sounding_at(
                    position=st.onsets[prev_strong_k],
                    onsets=fv.onsets,
                    degrees=fv.degrees,
                )
                fv_deg_curr: int = degree_sounding_at(
                    position=st.onsets[k],
                    onsets=fv.onsets,
                    degrees=fv.degrees,
                )
                forbidden: list[tuple[int, int]] = _build_parallel_forbidden_pairs(
                    fv_deg_prev=fv_deg_prev,
                    fv_deg_curr=fv_deg_curr,
                )
                if forbidden:
                    st.model.add_forbidden_assignments(
                        [st.d[prev_strong_k], st.d[k]],
                        forbidden,
                    )
                prev_strong_k = k


class _StrettoCompatibility:
    """idx 12 ([CS]). Step 8b: stretto compatibility (R6/PR-043)."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Step 8b: Stretto compatibility (R6/PR-043)
        # At each stretto offset, forbid parallel perfect intervals between the
        # CS and the incoming subject entry.
        if ctx.counterpoint.stretto_offsets and ctx.counterpoint.fixed_voices:
            fv_stretto: FixedVoice = ctx.counterpoint.fixed_voices[0]
            for s_offset in ctx.counterpoint.stretto_offsets:
                # Incoming subject starts at s_offset relative to CS start.
                # For each pair of consecutive CS note indices that overlap
                # with the incoming subject, forbid parallel 5ths/8ves.
                prev_k: int | None = None
                prev_incoming_deg: int | None = None
                for k in range(st.n):
                    shifted_pos: Fraction = st.onsets[k] - s_offset
                    if shifted_pos < Fraction(0):
                        continue
                    total_fv_dur: Fraction = sum(fv_stretto.durations)
                    if shifted_pos >= total_fv_dur:
                        continue
                    incoming_deg: int = degree_sounding_at(
                        position=shifted_pos,
                        onsets=fv_stretto.onsets,
                        degrees=fv_stretto.degrees,
                    )
                    if prev_k is not None and prev_incoming_deg is not None:
                        forbidden_stretto: list[tuple[int, int]] = _build_parallel_forbidden_pairs(
                            fv_deg_prev=prev_incoming_deg,
                            fv_deg_curr=incoming_deg,
                        )
                        if forbidden_stretto:
                            st.model.add_forbidden_assignments(
                                [st.d[prev_k], st.d[k]],
                                forbidden_stretto,
                            )
                    prev_k = k
                    prev_incoming_deg = incoming_deg

        # Step 8c (#0028): the realised-pitch D013 coupling is NOT a solver
        # constraint. Encoding it as a hard forbidden-set over-constrained the
        # CS solve to infeasibility for some gesture subjects that have
        # plenty of realised-clean CS (seed 2026 regressed: feasible -> no
        # feasible CS at all, gesture dropped). It is now enforced at
        # SELECTION time instead -- countersubject._solve_best_cs_safe solves
        # freely, then DECLINES any CS whose realised statement walk has a
        # D013 parallel (the check_piece authority) and picks best-by-score
        # among the clean survivors. A selection filter can never make a
        # clean-feasible CS disappear; a hard veto can. FixedVoice.pitch_levels
        # is retained because that filter reads it to realise the fixed voice.


class _FigurePlacement:
    """idx 13 (core). Step 9: figure placement (kopfmotiv cell + inversion).
    Appends to ``st.objective_terms``."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Figure placement
        if ctx.melodic.kopfmotiv_intervals is not None and len(ctx.melodic.kopfmotiv_intervals) > 0:
            cell_len: int = len(ctx.melodic.kopfmotiv_intervals) + 1
            for p in range(st.n - cell_len + 1):
                # Original intervals
                placed: cp_model.IntVar = st.model.new_bool_var(name=f"fig_{p}")
                for i in range(len(ctx.melodic.kopfmotiv_intervals)):
                    interval: int = ctx.melodic.kopfmotiv_intervals[i]
                    valid_pairs: list[tuple[int, int]] = _VALID_PAIRS_BY_INTERVAL.get(
                        interval, [],
                    )
                    if not valid_pairs:
                        st.model.add(placed == 0)
                        break
                    st.model.add_allowed_assignments(
                        [st.d[p + i], st.d[p + i + 1]],
                        valid_pairs,
                    ).only_enforce_if(placed)
                st.objective_terms.append(placed * ctx.objective_weights.figure_weight)

                # Inverted intervals
                placed_inv: cp_model.IntVar = st.model.new_bool_var(name=f"fig_inv_{p}")
                for i in range(len(ctx.melodic.kopfmotiv_intervals)):
                    interval_inv: int = -ctx.melodic.kopfmotiv_intervals[i]
                    valid_pairs_inv: list[tuple[int, int]] = _VALID_PAIRS_BY_INTERVAL.get(
                        interval_inv, [],
                    )
                    if not valid_pairs_inv:
                        st.model.add(placed_inv == 0)
                        break
                    st.model.add_allowed_assignments(
                        [st.d[p + i], st.d[p + i + 1]],
                        valid_pairs_inv,
                    ).only_enforce_if(placed_inv)
                st.objective_terms.append(placed_inv * ctx.objective_weights.figure_weight)


class _OscillationRepeatBans:
    """idx 14 (core, reads ``st.rep_bool``/``st.prefix_len``). Hard oscillation
    ban (k+2) + adjacent-repeat ban with the prefix/suspension exemptions."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Hard oscillation ban (D010: generators prevent) and repeated-degree
        # ban. The k+2 oscillation ban stays unconditional: _adjust_for_consonance
        # can legitimately leave a k+2 oscillation in a v8 CS prefix, and the
        # solver's rejection of it is load-bearing (output depends on it), so it
        # must not be carved out. The ADJACENT repeat ban is exempt for a
        # prefix-internal pair that already repeats in the fixed prefix: those
        # degrees are given data (the transformed CS kopfmotiv) and a hold-based
        # head legitimately repeats a degree (no_repeat is the adjacent-only
        # waivable interest gate, Phase S; mirrors the #0021 prefix carve-out).
        # The exemption fires only on an actual fixed adjacent repeat, which
        # _adjust_for_consonance's contour guard never produces in the v8 path,
        # so the v8 model is byte-identical (verified at Step 3, seeds 42/7/13/
        # 99/2026 at gesture_pool_bias 0 and 1.0).
        prefix_len: int = st.prefix_len
        for k in range(st.n - 2):
            st.model.add(st.d[k] != st.d[k + 2])
        for k in range(st.n - 1):
            if (k + 1 < prefix_len
                    and ctx.melodic.prefix_degrees[k] == ctx.melodic.prefix_degrees[k + 1]):
                continue
            # #0037: the held suspension transition (k -> k+1 into a sanctioned
            # suspension index) is the one place an adjacent repeat is allowed.
            # rep_bool[k+1] carries the prepared/dissonant/resolving validity,
            # so the repeat is a real suspension, never a free re-articulation.
            if (k + 1) in st.rep_bool:
                continue
            st.model.add(st.d[k] != st.d[k + 1])


class _AscendingBiasObj:
    """idx 15 (core). Ascending bias objective."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Ascending bias
        if ctx.objective_weights.ascending_bonus > 0:
            for k in range(st.n - 1):
                asc: cp_model.IntVar = st.model.new_bool_var(name=f"asc_{k}")
                st.model.add(st.d[k + 1] > st.d[k]).only_enforce_if(asc)
                st.model.add(st.d[k + 1] <= st.d[k]).only_enforce_if(asc.negated())
                st.objective_terms.append(asc * ctx.objective_weights.ascending_bonus)


class _SpanBonusObj:
    """idx 16 (core). Span bonus objective (d_max - d_min)."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Span bonus: reward d_max - d_min
        if ctx.objective_weights.span_bonus > 0 and st.n >= 2:
            d_max: cp_model.IntVar = st.model.new_int_var(
                lb=1, ub=7, name="d_max",
            )
            d_min: cp_model.IntVar = st.model.new_int_var(
                lb=1, ub=7, name="d_min",
            )
            st.model.add_max_equality(d_max, st.d)
            st.model.add_min_equality(d_min, st.d)
            st.objective_terms.append(
                (d_max - d_min) * ctx.objective_weights.span_bonus
            )


class _SpanExcessPenaltyObj:
    """idx 17 (core, reads ``st.pl_min``/``st.pl_max`` by identity). Soft span
    penalty beyond the soft limit."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Soft span penalty: penalise tessitura exceeding the soft limit.
        # Requires pl_max/pl_min from Step 7b (max_span_diatonic must be set).
        if (ctx.objective_weights.span_excess_penalty > 0
                and ctx.register.max_span_diatonic is not None and st.n >= 2):
            assert st.pl_min is not None and st.pl_max is not None
            actual_span_var: cp_model.IntVar = st.model.new_int_var(
                lb=0, ub=ctx.register.max_span_diatonic, name="actual_span",
            )
            st.model.add(actual_span_var == st.pl_max - st.pl_min)
            soft_lim: int = ctx.objective_weights.span_soft_limit
            excess_ub: int = max(0, ctx.register.max_span_diatonic - soft_lim)
            span_excess: cp_model.IntVar = st.model.new_int_var(
                lb=0, ub=excess_ub, name="span_excess",
            )
            st.model.add_max_equality(span_excess, [actual_span_var - soft_lim, st.model.new_constant(0)])
            st.objective_terms.append(-span_excess * ctx.objective_weights.span_excess_penalty)


class _LineSpanExcessObj:
    """idx 18 (core, reads ``st.span_lo``/``st.span_hi``). #0027 Move 4:
    line-span relaxable texture cost (block H, voice-agnostic)."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # #0027 Move 4: line span as a relaxable texture cost (R014). Penalise
        # the coupling width (the whole subject line via the global running
        # span when present, else this voice's own full span) beyond the soft
        # target so the solve prefers a coupled line, widening the hand only
        # when a sanctioned gesture genuinely cannot be kept narrow. Replaces
        # the hard post-hoc reject in generate()._attempt_pair (now demoted to
        # a safety ceiling). 0 weight = no term (the solve is unchanged).
        if ctx.objective_weights.line_span_excess_penalty > 0 and st.n >= 2:
            assert st.span_lo is not None and st.span_hi is not None
            line_target: int = ctx.objective_weights.line_span_soft_target
            line_excess_ub: int = max(0, (st.pl_ub - st.pl_lb) - line_target)
            if line_excess_ub > 0:
                line_excess: cp_model.IntVar = st.model.new_int_var(
                    lb=0, ub=line_excess_ub, name="line_span_excess",
                )
                st.model.add_max_equality(
                    line_excess,
                    [st.span_hi - st.span_lo - line_target, st.model.new_constant(0)],
                )
                st.objective_terms.append(
                    -line_excess * ctx.objective_weights.line_span_excess_penalty
                )


class _LeapBonusObj:
    """idx 19 (core). Leap bonus objective."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Leap bonus: reward non-stepwise intervals (abs diff > 1)
        if ctx.objective_weights.leap_bonus > 0 and st.n >= 2:
            for k in range(st.n - 1):
                is_leap: cp_model.IntVar = st.model.new_bool_var(name=f"leap_{k}")
                diff_var: cp_model.IntVar = st.model.new_int_var(
                    lb=-6, ub=6, name=f"diff_{k}",
                )
                abs_diff: cp_model.IntVar = st.model.new_int_var(
                    lb=0, ub=6, name=f"abs_diff_{k}",
                )
                st.model.add(diff_var == st.d[k + 1] - st.d[k])
                st.model.add_abs_equality(target=abs_diff, expr=diff_var)
                st.model.add(abs_diff > 1).only_enforce_if(is_leap)
                st.model.add(abs_diff <= 1).only_enforce_if(is_leap.negated())
                st.objective_terms.append(is_leap * ctx.objective_weights.leap_bonus)


class _StepwiseBonusObj:
    """idx 20 (core). Stepwise bonus objective."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Stepwise bonus: reward |degree_distance(d[k], d[k+1])| == 1
        if ctx.objective_weights.stepwise_bonus > 0 and st.n >= 2:
            for k in range(st.n - 1):
                is_step: cp_model.IntVar = st.model.new_bool_var(name=f"step_{k}")
                st.model.add_allowed_assignments(
                    [st.d[k], st.d[k + 1]], list(_STEP_PAIRS),
                ).only_enforce_if(is_step)
                st.model.add_allowed_assignments(
                    [st.d[k], st.d[k + 1]], _NON_STEP_PAIRS,
                ).only_enforce_if(is_step.negated())
                st.objective_terms.append(is_step * ctx.objective_weights.stepwise_bonus)


class _DirectionContinuityObj:
    """idx 21 (core). Direction-continuity reward (#0088)."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        assert st.pl is not None
        pl: list[cp_model.IntVar] = st.pl
        # Direction continuity: reward consecutive intervals sharing direction.
        # Penalises zigzag melodies where every note reverses direction.
        # Uses pitch levels (unambiguous direction) not degrees.
        if st.n >= 3:
            continuity_weight: int = ctx.objective_weights.continuity_weight
            for k in range(st.n - 2):
                # iv[k] = pl[k+1] - pl[k], iv[k+1] = pl[k+2] - pl[k+1]
                # Same direction if both positive or both negative.
                same_dir: cp_model.IntVar = st.model.new_bool_var(name=f"samedir_{k}")
                # both ascending: pl[k+1] > pl[k] AND pl[k+2] > pl[k+1]
                both_asc: cp_model.IntVar = st.model.new_bool_var(name=f"bothasc_{k}")
                st.model.add(pl[k + 1] > pl[k]).only_enforce_if(both_asc)
                st.model.add(pl[k + 2] > pl[k + 1]).only_enforce_if(both_asc)
                # both descending: pl[k+1] < pl[k] AND pl[k+2] < pl[k+1]
                both_desc: cp_model.IntVar = st.model.new_bool_var(name=f"bothdesc_{k}")
                st.model.add(pl[k + 1] < pl[k]).only_enforce_if(both_desc)
                st.model.add(pl[k + 2] < pl[k + 1]).only_enforce_if(both_desc)
                # same_dir = both_asc OR both_desc
                st.model.add_max_equality(same_dir, [both_asc, both_desc])
                st.objective_terms.append(same_dir * continuity_weight)


class _ContraryMotionObj:
    """idx 22 ([CS]). Contrary-motion reward against a fixed voice."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Contrary motion (CS only)
        if ctx.counterpoint.fixed_voices and ctx.counterpoint_weights.contrary_motion_bonus > 0:
            fv0: FixedVoice = ctx.counterpoint.fixed_voices[0]
            prev_fv_deg: int | None = None
            prev_strong_idx: int | None = None
            for k in ctx.melodic.strong_indices:
                fv_d: int = degree_sounding_at(
                    position=st.onsets[k],
                    onsets=fv0.onsets,
                    degrees=fv0.degrees,
                )
                if prev_fv_deg is not None and prev_strong_idx is not None:
                    fv_dir: int = fv_d - prev_fv_deg
                    if fv_dir != 0:
                        contrary: cp_model.IntVar = st.model.new_bool_var(
                            name=f"contrary_{k}",
                        )
                        if fv_dir > 0:
                            st.model.add(st.d[k] < st.d[prev_strong_idx]).only_enforce_if(contrary)
                            st.model.add(st.d[k] >= st.d[prev_strong_idx]).only_enforce_if(
                                contrary.negated()
                            )
                        else:
                            st.model.add(st.d[k] > st.d[prev_strong_idx]).only_enforce_if(contrary)
                            st.model.add(st.d[k] <= st.d[prev_strong_idx]).only_enforce_if(
                                contrary.negated()
                            )
                        st.objective_terms.append(
                            contrary * ctx.counterpoint_weights.contrary_motion_bonus
                        )
                prev_fv_deg = fv_d
                prev_strong_idx = k


class _StrongBeatDissonanceObj:
    """idx 23 ([CS], #0036 / #0092 keep-live). Unprepared strong-beat
    dissonance price block; ``sbd_*`` bools."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        assert st.pl is not None
        pl: list[cp_model.IntVar] = st.pl
        # Unprepared strong-beat dissonance price (CS only, #0036).
        # Step 2 forces every CS strong-beat ATTACK consonant, but a fixed
        # voice whose own attack lands on a strong beat WHILE a CS note
        # sustains shares a common offset that is not a CS attack -- the
        # D013 gap Step 2 cannot reach. Price that vertical, stratified by
        # diatonic interval class (seconds/sevenths above fourths), so the
        # solve has a gradient away from a clang when a consonant CS degree
        # is equally available. A sustained CS note may legitimately carry
        # the dissonance as a suspension; exempt the note that resolves DOWN
        # by step into its successor (R015's only justification for a
        # dissonance held into a strong beat -- it cannot be an accented
        # passing tone because it does not attack here). Operator direction
        # (#0036): price, not constrain -- a hard veto over a fixed-pitch
        # entry empties the feasible region (the #0032 precedent). Default
        # weight 0 adds no term, so the solve stays byte-identical to v8.
        if ctx.counterpoint.fixed_voices and ctx.counterpoint_weights.strong_beat_dissonance_penalty > 0:
            penalty: int = ctx.counterpoint_weights.strong_beat_dissonance_penalty
            for vi, fv in enumerate(ctx.counterpoint.fixed_voices):
                for j, fv_onset in enumerate(fv.onsets):
                    if not is_strong_beat_onset(onset=fv_onset, metre=ctx.melodic.metre):
                        continue
                    # CS note sounding at the fixed-voice attack.
                    k_sound: int | None = None
                    for k in range(st.n):
                        if st.onsets[k] <= fv_onset < st.onsets[k] + ctx.melodic.durations[k]:
                            k_sound = k
                            break
                    if k_sound is None:
                        continue
                    # A simultaneous CS attack is a CS strong index already
                    # governed by Step 2's hard consonance gate -- skip it.
                    if st.onsets[k_sound] == fv_onset:
                        continue
                    fv_attack_deg: int = fv.degrees[j]
                    # The CS note may resolve the dissonance downward by step
                    # (a suspension). pl is the realised pitch level, so a
                    # downward step is pl[k+1] == pl[k] - 1.
                    resolves_down: cp_model.IntVar | None = None
                    if k_sound + 1 < st.n:
                        resolves_down = st.model.new_bool_var(
                            name=f"sbd_res_{vi}_{j}_{k_sound}",
                        )
                        st.model.add(
                            pl[k_sound + 1] == pl[k_sound] - 1
                        ).only_enforce_if(resolves_down)
                        st.model.add(
                            pl[k_sound + 1] != pl[k_sound] - 1
                        ).only_enforce_if(resolves_down.negated())
                    for diss_class, class_weight in (
                        STRONG_BEAT_DISSONANCE_CLASS_WEIGHTS.items()
                    ):
                        # The single CS degree forming this interval class
                        # against the attacking fixed degree.
                        diss_deg: int = ((fv_attack_deg - diss_class - 1) % 7) + 1
                        is_diss: cp_model.IntVar = st.model.new_bool_var(
                            name=f"sbd_{vi}_{j}_{k_sound}_{diss_class}",
                        )
                        st.model.add(st.d[k_sound] == diss_deg).only_enforce_if(is_diss)
                        st.model.add(st.d[k_sound] != diss_deg).only_enforce_if(
                            is_diss.negated()
                        )
                        priced: cp_model.IntVar = st.model.new_bool_var(
                            name=f"sbd_pay_{vi}_{j}_{k_sound}_{diss_class}",
                        )
                        if resolves_down is None:
                            st.model.add(priced == is_diss)
                        else:
                            st.model.add_bool_and(
                                [is_diss, resolves_down.negated()]
                            ).only_enforce_if(priced)
                            st.model.add_bool_or(
                                [is_diss.negated(), resolves_down]
                            ).only_enforce_if(priced.negated())
                        st.objective_terms.append(
                            -priced * (penalty * class_weight)
                        )


class _SuspensionRewardObj:
    """idx 24 ([CS], #0037 / #0092 keep-live). Suspension reward + resolution;
    reads ``st.rep_bool``."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        assert st.pl is not None
        pl: list[cp_model.IntVar] = st.pl
        # Suspension reward + resolution (CS only, #0037). rep_bool[k] is the
        # held repeat reified above: a degree struck consonant at k-1 and held
        # into the strong beat k where the fixed voice has moved it into a
        # dissonance (Step 2 + the setup block). Require it to resolve DOWN by
        # step (pl, unambiguous direction) -- that completes the suspension --
        # then reward it. The realiser's _tie_suspensions merges the equal-
        # pitch (k-1, k) pair into the sustained note the R015 checker accepts,
        # so a rewarded suspension survives the CS realised-clean gate instead
        # of being declined as an unprepared re-articulation (the #0037 defect).
        # susp_indices is empty unless the suspension weights are nonzero, so
        # the subject path is byte-identical to v8.
        if st.rep_bool:
            susp_vars: list[tuple[int, cp_model.IntVar]] = []
            for k in sorted(st.rep_bool):
                st.model.add(pl[k + 1] == pl[k] - 1).only_enforce_if(st.rep_bool[k])
                susp_vars.append((k, st.rep_bool[k]))
                st.objective_terms.append(
                    st.rep_bool[k] * ctx.counterpoint_weights.suspension_individual_bonus
                )
            for (k1, s1), (k2, s2) in zip(susp_vars, susp_vars[1:]):
                chain: cp_model.IntVar = st.model.new_bool_var(name=f"susp_chain_{k1}_{k2}")
                st.model.add_bool_and([s1, s2]).only_enforce_if(chain)
                st.model.add_bool_or([s1.negated(), s2.negated()]).only_enforce_if(
                    chain.negated()
                )
                st.objective_terms.append(
                    chain * ctx.counterpoint_weights.suspension_chain_bonus
                )


# The ordered contributor list -- list index == emission order (spec sec 3).
# idx 1 (_SuspensionReification) and idx 2 (_StrongBeatConsonanceGate) are
# inseparable co-producers (susp_cons_ is born inside idx 2, gated on rep_bool
# from idx 1); they stay two entries. The `[CS]` entries relocate to
# countersubject.py in 4b; this wave keeps them inline here.
_CONTRIBUTORS: list[ModelContribution] = [
    _JunctionD0(),                  # 0  core
    _SuspensionReification(),       # 1  [CS] #0092 keep-live, writes rep_bool
    _StrongBeatConsonanceGate(),    # 2  [CS] core-seeded, reads rep_bool, may abort
    _WeakBeatBudget(),              # 3  core
    _TonicRecurrence(),             # 4  core
    _ClosingDegree(),               # 5  core
    _PitchLevels(),                 # 6  core, writes pl
    _Pl0Anchor(),                   # 7  core, writes span_tuples
    _DegreePlCoupling(),            # 8  core, reads span_tuples/rep_bool
    _Contour(),                     # 9  core
    _SpanBlock(),                   # 10 core, writes pl_min/pl_max/span_lo/span_hi
    _ParallelPerfectAvoidance(),    # 11 [CS]
    _StrettoCompatibility(),        # 12 [CS]
    _FigurePlacement(),             # 13 core
    _OscillationRepeatBans(),       # 14 core, reads rep_bool
    _AscendingBiasObj(),            # 15 core
    _SpanBonusObj(),                # 16 core
    _SpanExcessPenaltyObj(),        # 17 core, reads pl_min/pl_max by identity
    _LineSpanExcessObj(),           # 18 core, reads span_lo/span_hi
    _LeapBonusObj(),                # 19 core
    _StepwiseBonusObj(),            # 20 core
    _DirectionContinuityObj(),      # 21 core
    _ContraryMotionObj(),           # 22 [CS]
    _StrongBeatDissonanceObj(),     # 23 [CS] #0036 / #0092 keep-live
    _SuspensionRewardObj(),         # 24 [CS] #0037 / #0092 keep-live, reads rep_bool
]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def solve_pitch_sequence(
    ctx: SolverContext,
) -> tuple[list[int], list[int]] | None:
    """Build and solve a CP-SAT model. Return (degrees, pitch_levels) or None."""
    n: int = len(ctx.melodic.durations)
    assert n > 0, "Empty duration list"

    # Draw the var-index spine, then run the contributors in emission order.
    # ``emit`` mutates ``st`` in place so each ``add_*``/objective-append keeps
    # its exact ordinal (the only way the model stays byte-identical). A block
    # that aborts mid-build sets ``st.aborted``; the original early-return None
    # is reproduced here.
    st: BuildState = _build_core_spine(ctx=ctx, n=n)
    for contribution in _CONTRIBUTORS:
        contribution.emit(ctx=ctx, st=st)
        if st.aborted:
            return None

    if st.objective_terms:
        st.model.maximize(sum(st.objective_terms))

    # Step 10: Solve
    solver: cp_model.CpSolver = cp_model.CpSolver()
    # #0020 (v1_5 N1, OD-D): the budget is CP-SAT's DETERMINISTIC
    # time, not wall-clock — the same search effort on any machine
    # under any load, so same brief + seed returns the same incumbent
    # everywhere. (The wall-clock limit made borderline solves
    # load-dependent: seed 13 returned two different subjects from
    # the same code.) Units map 1:1 from the historical budget;
    # ctx.time_limit_ms is deterministic milliseconds since this
    # change. No wall-clock backstop — it would reintroduce the
    # nondeterminism in exactly the heavy cases.
    solver.parameters.max_deterministic_time = ctx.time_limit_ms / 1000
    solver.parameters.num_workers = 1  # single thread for determinism
    status: int = solver.solve(st.model)
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        degrees_out: list[int] = [solver.value(st.d[i]) for i in range(n)]
        assert st.pl is not None
        pls_out: list[int] = [solver.value(st.pl[i]) for i in range(n)]
        return degrees_out, pls_out
    return None


# ---------------------------------------------------------------------------
# Private helpers (alphabetical)
# ---------------------------------------------------------------------------


def _build_parallel_forbidden_pairs(
    fv_deg_prev: int,
    fv_deg_curr: int,
) -> list[tuple[int, int]]:
    """Return (a, b) pairs that create parallel perfect intervals (unison/fifth).

    Checks whether the CS pair (a, b) would move in parallel motion with
    the fixed voice moving from *fv_deg_prev* to *fv_deg_curr* while both
    steps land on the same perfect interval (unison or fifth).
    """
    dir_fv: int = fv_deg_curr - fv_deg_prev
    if dir_fv == 0:
        return []
    forbidden: list[tuple[int, int]] = []
    for a in range(1, 8):
        for b in range(1, 8):
            int_prev: int = (fv_deg_prev - a) % 7
            int_curr: int = (fv_deg_curr - b) % 7
            if int_prev != int_curr or int_prev not in _PERFECT_DEGREE_CLASSES:
                continue
            dir_cs: int = b - a
            if dir_cs != 0 and (dir_fv > 0) == (dir_cs > 0):
                forbidden.append((a, b))
    return forbidden


def _both_directions(raw: int) -> tuple[int, int]:
    """Return both diatonic interval options for a raw degree difference.

    E.g. raw=4 (1->5) returns (+4, -3): ascending fourth or descending third.
    raw=-3 (5->2) returns (-3, +4): descending third or ascending fourth.
    raw=0 returns (0, 0) but same-degree pairs are excluded upstream.
    """
    if raw > 0:
        return (raw, raw - 7)
    if raw < 0:
        return (raw, raw + 7)
    return (0, 0)
