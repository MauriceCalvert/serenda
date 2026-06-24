"""CP-SAT constraint solver for pitch sequences.

The solver's BODY is countersubject-AGNOSTIC (Wave 4b): the 7 CS-specific
contributors live in ``cs_contributions``, and the shared seam (the input
dataclasses, the ``ModelContribution`` protocol, ``BuildState``, ``ABORT``,
and the parallel-perfect helper) lives in the LEAF ``solver_seam``. This
module imports both, references the CS contributors in its ordered
``_CONTRIBUTORS`` list, and RE-EXPORTS every public seam name so existing
importers of ``subject_generator.solver`` resolve unchanged.

The import DAG is acyclic: ``solver_seam`` is a leaf (stdlib + cp_model +
harmony/metre/sg_constants); both ``solver`` and ``cs_contributions`` import
the seam; ``solver`` imports ``cs_contributions``; nothing imports ``solver``
back from the seam or ``cs_contributions``. ``countersubject`` keeps importing
``solve_pitch_sequence`` (and the re-exported dataclasses) from ``solver``.
"""

from fractions import Fraction

from ortools.sat.python import cp_model

from subject_generator.harmony import degree_distance
# Re-export the seam's public names from ``solver`` (Wave 4b): every existing
# importer does ``from subject_generator.solver import X`` -- keep X resolving.
from subject_generator.solver_seam import (
    ABORT,
    BuildState,
    CounterpointSpec,
    CounterpointWeights,
    FixedVoice,
    MelodicSpec,
    ModelContribution,
    ObjectiveWeights,
    RegisterBounds,
    SolverContext,
)
from subject_generator.cs_contributions import (
    _ContraryMotionObj,
    _ParallelPerfectAvoidance,
    _StrettoCompatibility,
    _StrongBeatConsonanceGate,
    _StrongBeatDissonanceObj,
    _SuspensionReification,
    _SuspensionRewardObj,
)

__all__ = [
    "ABORT",
    "BuildState",
    "CounterpointSpec",
    "CounterpointWeights",
    "FixedVoice",
    "MelodicSpec",
    "ModelContribution",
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

# ---------------------------------------------------------------------------
# Seam-hosted names (Wave 4b): the input dataclasses, the ModelContribution
# protocol, BuildState, the ABORT sentinel and the parallel-perfect helper now
# live in the leaf ``solver_seam`` (imported + re-exported above). The CS
# contributors live in ``cs_contributions`` (imported above). What remains here
# is the var-index spine, the core (CS-agnostic) contributors, the ordered
# ``_CONTRIBUTORS`` list, and the public ``solve_pitch_sequence`` driver.
# ---------------------------------------------------------------------------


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
# Core (CS-agnostic) contributors. Each ``emit`` is a verbatim move of the
# former inline block; the inline ``if <gate>:`` guard is the first statement
# (early-return when false). The 7 ``[CS]`` contributors (idx 1, 2, 11, 12, 22,
# 23, 24) live in ``cs_contributions`` (Wave 4b); they are imported above and
# slotted into ``_CONTRIBUTORS`` at their original emission positions, so the
# built model is byte-identical. The classes defined below are the core
# contributors at idx 0, 3, 4, 5, 6, 7, 8, 9, 10, 13, 14, 15, 16, 17, 18, 19,
# 20, 21.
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


# The ordered contributor list -- list index == emission order (spec sec 3).
# idx 1 (_SuspensionReification) and idx 2 (_StrongBeatConsonanceGate) are
# inseparable co-producers (susp_cons_ is born inside idx 2, gated on rep_bool
# from idx 1); they stay two entries. The `[CS]` entries (idx 1, 2, 11, 12, 22,
# 23, 24) are imported from ``cs_contributions`` (Wave 4b relocated them out of
# this module); the list ORDER is unchanged, so the built model is byte-identical.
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
