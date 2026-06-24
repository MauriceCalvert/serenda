"""Leaf seam shared by ``solver`` and ``cs_contributions`` (Wave 4b).

WHY THIS MODULE EXISTS
----------------------
``countersubject.py`` already imports ``solve_pitch_sequence`` from
``solver.py``. So the relocated countersubject contributors cannot live in
``countersubject.py`` (``solver.py`` would import them back, closing an import
cycle). This module is the LEAF that breaks the cycle: it holds every name the
CS contributors share with the solver -- the input dataclasses, the
``ModelContribution`` protocol, the mutable ``BuildState`` scratch, the
``ABORT`` sentinel, and the parallel-perfect forbidden-pairs helper -- and it
imports ONLY stdlib, ortools, and the leaf ``harmony``/``metre``/``sg_constants``
modules. It never imports ``solver``, ``countersubject``, or ``cs_contributions``.

The import DAG is therefore acyclic::

    solver_seam        (leaf: stdlib + cp_model)
      ^      ^
      |      |
    solver   cs_contributions
      ^          ^
      |          |
      +----------+
            |
    solver imports the 7 CS contributors from cs_contributions and
    RE-EXPORTS every public seam name, so existing importers of
    ``subject_generator.solver`` resolve unchanged.

``solver.py`` re-exports every public name defined here (``FixedVoice``,
``ObjectiveWeights``, ``CounterpointWeights``, ``MelodicSpec``,
``RegisterBounds``, ``CounterpointSpec``, ``SolverContext``, ``BuildState``,
``ModelContribution``, ``ABORT``) so ``countersubject.py``, ``generate.py``,
``continuation.py`` and every test that does ``from subject_generator.solver
import X`` keeps resolving the same name.
"""

import dataclasses
from fractions import Fraction
from typing import Protocol

from ortools.sat.python import cp_model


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
# Dataclasses (the solver's inputs; read by both the core and the CS path)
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
# ModelContribution protocol + BuildState + ABORT sentinel (Wave 4a-2)
# ---------------------------------------------------------------------------
#
# ``solve_pitch_sequence`` builds one CP-SAT model as an ORDERED sequence of
# constraint/variable/objective-term emissions. CP-SAT byte-identity is the
# var-creation-index order plus the add_*/objective-append ordinal, so the
# model is reproducible only if that emission sequence never moves. Each former
# inline block is a ``ModelContribution`` whose ``emit`` is a VERBATIM move of
# the block body -- same ``model.*`` call sequence, same var-creation order --
# with the cross-block locals re-homed onto ``BuildState`` so no contributor
# recomputes a var at a drifted creation index. The driver runs the
# contributors in list order, so the wrap is emission-order-preserving by
# construction.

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


# ---------------------------------------------------------------------------
# Parallel-perfect forbidden-pairs helper (shared by idx 11 + idx 12)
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
