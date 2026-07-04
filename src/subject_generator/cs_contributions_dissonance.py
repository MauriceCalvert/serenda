"""Countersubject strong-beat dissonance-price contributor (Wave 4b, M008 split
of ``cs_contributions``).

``_StrongBeatDissonanceObj`` (idx 23, #0036/#0092 keep-live). Its ``emit``
inner per-class pricing loop is relocated into the private method
``_price_dissonance_classes`` for M008 (function-size cap) -- a pure extract:
same ``model.*`` call order and same ``objective_terms`` append, so the built
CP-SAT model is byte-identical. Imports ONLY the leaf ``solver_seam`` +
``metre``/``sg_constants``; never ``solver`` or ``countersubject``.
"""

from ortools.sat.python import cp_model

from theory.sg_constants import STRONG_BEAT_DISSONANCE_CLASS_WEIGHTS
from theory.metre import is_strong_beat_onset
from subject_generator.solver_seam import (
    BuildState,
    SolverContext,
)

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
                    self._price_dissonance_classes(
                        st=st,
                        vi=vi,
                        j=j,
                        k_sound=k_sound,
                        fv_attack_deg=fv_attack_deg,
                        resolves_down=resolves_down,
                        penalty=penalty,
                    )

    def _price_dissonance_classes(
        self,
        *,
        st: BuildState,
        vi: int,
        j: int,
        k_sound: int,
        fv_attack_deg: int,
        resolves_down: cp_model.IntVar | None,
        penalty: int,
    ) -> None:
        """Price each diatonic dissonance class the CS degree could form
        against the fixed-voice attack (moved verbatim from ``emit``'s inner
        loop -- same ``model.*`` order, same ``objective_terms`` append)."""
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
