"""Countersubject suspension contributors (Wave 4b, M008 split of
``cs_contributions``).

The three #0037/#0092 keep-live suspension blocks: ``_SuspensionReification``
(idx 1, writes ``st.rep_bool``), ``_StrongBeatConsonanceGate`` (idx 2,
core-seeded, reads ``rep_bool``, may abort), and ``_SuspensionRewardObj``
(idx 24, reads ``rep_bool``). idx 1 + idx 2 are inseparable co-producers
(``susp_cons_`` is born inside idx 2, gated on idx 1's ``rep_bool``).

Relocated VERBATIM from ``cs_contributions`` -- same ``model.*`` call sequence,
same var-creation order, same objective-append ordinal -- so the built CP-SAT
model is byte-identical. Imports ONLY the leaf ``solver_seam`` +
``harmony``/``metre``/``sg_constants``; never ``solver`` or ``countersubject``
(that would close the import cycle the seam breaks).
"""

from fractions import Fraction

from ortools.sat.python import cp_model

from theory.sg_constants import CONSONANT_INTERVAL_CLASSES
from theory.harmony import consonant_cs_degrees
from theory.metre import degree_sounding_at
from subject_generator.solver_seam import (
    ABORT,
    BuildState,
    FixedVoice,
    SolverContext,
)

class _SuspensionReification:
    """idx 1 ([CS], #0092 keep-live). Writes ``st.rep_bool``. The suspension
    reification block -- gated on at least one fixed voice + a suspension bonus,
    suspending against the SUBJECT (``fixed_voices[0]``). Co-producer with idx 2
    (``susp_cons_`` is born inside idx 2, gated on this block's ``rep_bool``)."""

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
        # reference voice: the held note is consonant against that voice at the
        # prep, dissonant when it moves, and resolves down by step. The
        # reference is the SUBJECT -- always fixed_voices[0] in every live CS
        # solve (subject+answer for CS1, subject+cs1 for CS2; generate.py). The
        # SECOND fixed voice (the answer, or cs1) is NOT the lean-against voice:
        # a dissonance that suspends against the subject must not be a bare
        # unprepared, UNRESOLVING clash against it. So while d[k] turns dissonant
        # against the subject, its step-down RESOLUTION is required consonant
        # against EVERY voice (the per-other-voice constraint below). The
        # suspension onset itself is NOT required consonant against the other
        # voice: where the other voice doubles the subject's degree (subject and
        # answer in unison/octaves at an invention's entries, including the
        # cadence tonic) the held dissonance is the SAME suspension against both
        # voices, licensed because it resolves down by step to a consonance
        # against both. That keeps the gesture a real suspension on the whole
        # texture, not a valid lean on one voice and an unresolving clang on the
        # other (the #0092 generalisation -- the former len==1 gate let this
        # block die the moment the CS solve grew its second fixed voice).
        susp_active: bool = len(ctx.counterpoint.fixed_voices) >= 1 and (
            ctx.counterpoint_weights.suspension_individual_bonus > 0
            or ctx.counterpoint_weights.suspension_chain_bonus > 0
        )
        prefix_n0: int = st.prefix_len
        susp_indices: list[int] = [
            k for k in ctx.melodic.strong_indices
            if susp_active and 1 <= k <= st.n - 2 and (k - 1) >= prefix_n0
        ]
        if susp_indices:
            subject_fv: FixedVoice = ctx.counterpoint.fixed_voices[0]
            other_fvs: list[FixedVoice] = list(ctx.counterpoint.fixed_voices[1:])
            for k in susp_indices:
                r: cp_model.IntVar = st.model.new_bool_var(name=f"susp_rep_{k}")
                st.model.add(st.d[k] == st.d[k - 1]).only_enforce_if(r)
                st.model.add(st.d[k] != st.d[k - 1]).only_enforce_if(r.negated())
                st.rep_bool[k] = r
                fv_deg_prep: int = degree_sounding_at(
                    position=st.onsets[k - 1], onsets=subject_fv.onsets, degrees=subject_fv.degrees,
                )
                fv_deg_susp: int = degree_sounding_at(
                    position=st.onsets[k], onsets=subject_fv.onsets, degrees=subject_fv.degrees,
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
                    position=st.onsets[k + 1], onsets=subject_fv.onsets, degrees=subject_fv.degrees,
                )
                resolve_consonant: list[tuple[int]] = [
                    (a,) for a in range(1, 8)
                    if (fv_deg_res - a) % 7 in CONSONANT_INTERVAL_CLASSES
                ]
                # The held degree (d[k]==d[k-1]) must be consonant where it is
                # struck and dissonant where it is held AGAINST THE SUBJECT; its
                # step-down resolution d[k+1] must land on a consonance against
                # the subject. All three fire only when the repeat actually fires.
                st.model.add_allowed_assignments([st.d[k]], prep_consonant).only_enforce_if(r)
                st.model.add_allowed_assignments([st.d[k]], susp_dissonant).only_enforce_if(r)
                st.model.add_allowed_assignments(
                    [st.d[k + 1]], resolve_consonant,
                ).only_enforce_if(r)
                # Against every OTHER fixed voice (the answer, or cs1) the
                # held suspension's RESOLUTION must land consonant. The lean is
                # against the subject; but a held degree dissonant against the
                # subject is, where the other voice happens to sound the same
                # degree (subject and answer move in unison/octaves at an
                # invention's entries), the SAME dissonance against the other
                # voice -- and that is a valid suspension against it too, BECAUSE
                # it resolves down by step to a consonance against every voice.
                # So the licence is: do not also demand consonance against the
                # other voice AT the suspension onset (that empties the cadence,
                # where subject and answer both sound the tonic and no held
                # dissonance could be consonant against the doubled voice); only
                # require the step-down resolution to be consonant against it.
                # A dissonance against the other voice that does NOT resolve
                # down to consonance is still excluded -- the resolution gate is
                # what keeps the held clash a prepared suspension on the whole
                # texture rather than an unprepared, unresolving clang.
                for other_fv in other_fvs:
                    other_deg_res: int = degree_sounding_at(
                        position=st.onsets[k + 1], onsets=other_fv.onsets, degrees=other_fv.degrees,
                    )
                    other_consonant_res: list[tuple[int]] = [
                        (a,) for a in range(1, 8)
                        if (other_deg_res - a) % 7 in CONSONANT_INTERVAL_CLASSES
                    ]
                    st.model.add_allowed_assignments(
                        [st.d[k + 1]], other_consonant_res,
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
