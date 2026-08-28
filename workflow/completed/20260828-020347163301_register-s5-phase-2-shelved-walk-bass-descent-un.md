## 2026-08-28 (02:03) — register S5 Phase 2 SHELVED -- walk-bass descent unrealizable

Built the S5 Phase 2 lead-in gather WALK on worktree s/register-s5-phase2, verified against the
Phase-1 baseline (Bb 1-24, mechanical), and SHELVED it (operator ruling 2026-08-28). Code reverted
to the committed design @a3a53dad; finding recorded in register_authority_specs.md S13.11.

Three findings (full detail in S13.11):
1. Octave quantisation: the walk seat is a chord root at whole octaves, so "descend" is an octave
   JUMP, not the corpus-slope gradient the design imagined. A graded home is self-defeating (the S2
   continuity edge from the un-dropped early bars holds the last bar up). Proven at the DP.
2. Wrong target: the seam that governs flow is body-last-note -> the gesture's FIRST note, which
   opens HIGH on some seeds. Targeting the gather (where the gesture ends) widened the up-leap into a
   high opening -> physical_leap on seed 11. Re-targeted (operator ruling) to the gesture's seated
   OPENING bass (retrieved_seat_transpose, a light S6.3 read). Fixed the fault.
3. DECISIVE: the descent does not RENDER. Where safe (low-opening gestures 9/23/24) the pre-cadence
   bass is TACET (D.solo gathering) or figure-clearance-pinned (spun_seat._support_octave), so the
   planned seat is unrealizable; where it renders (bass sounds + clears) the gesture opens high and
   descending is counterproductive. Net: 3 seeds change the seat, 1 (seed 24) changes rendered notes
   by 2 lines, inaudible. Zero new faults; byte-identical on 23/24 seeds. The operator heard the
   identity.

The pre-cadence bass register is owned by the figure trajectory (S2-protected), the solo/gathering
(bass tacet), and the cadence gesture (Phase 1) -- not the support walk. Bob (isolated) named the real
ending defect: the final is a bare Bb-octave sixteenth, no held/broadened tonic (a non-arrival, a
cadence-gesture concern). Future "endings flow" work aims there. S6.3 stays deferred and is not needed
by this shelved path.

Mechanism note kept for the record: the descent must retarget home_seat (co-equal single term, D016),
NOT DPSpan.event_target (additive -> a second anchor, cannot move the node target). S13.10 item 1 is
corrected accordingly; the event field stays inert.
