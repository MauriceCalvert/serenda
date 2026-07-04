"""Countersubject parallel/stretto/contrary contributors (Wave 4b, M008 split
of ``cs_contributions``).

``_ParallelPerfectAvoidance`` (idx 11, Step 8 pairwise parallel-fifth
avoidance), ``_StrettoCompatibility`` (idx 12, Step 8b R6/PR-043), and
``_ContraryMotionObj`` (idx 22, contrary-motion reward).

Relocated VERBATIM from ``cs_contributions`` -- same ``model.*`` call sequence,
same var-creation order, same objective-append ordinal -- so the built CP-SAT
model is byte-identical. Imports ONLY the leaf ``solver_seam`` +
``harmony``/``metre``/``sg_constants``; never ``solver`` or ``countersubject``.
"""

from fractions import Fraction

from ortools.sat.python import cp_model

from theory.metre import degree_sounding_at
from subject_generator.solver_seam import (
    BuildState,
    FixedVoice,
    SolverContext,
    _build_parallel_forbidden_pairs,
)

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
