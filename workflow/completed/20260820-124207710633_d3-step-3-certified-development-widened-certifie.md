## 2026-08-20 (12:42) — D3 step-3: certified development widened + certifier severity fix (ear-approved hybrid)

D3 §15-step-3: widen certified development to every non-prep rep + fix the certifier.

Corrected two wrong root-causes by measurement:
- NOT "holding one voice creates unprepared dissonances" (§17): both-voices-moving
  carries the identical opening fault; the certified output matches the clean joint solve.
- NOT "position-blind certification" (§18): the real cause is a SEVERITY-standard mismatch.
  certify_slice used the strict SUBJECT gate (unprepared_dissonance + exposed_second hard),
  but episode reps are non-cadence, where check_piece treats those as WARNINGS. Fixed:
  seat_faults now derives from PIECE_ERROR_KINDS (§18b.1) -> unlocked ~49 seats/subject.

Cross-rep guard (§18b.2, operator-directed): the isolated seat is blind to (a) masked_resolution
where a candidate's last note leaps across a rep seam undercut by a nearer voice, and (b) a
literal_repeat when a SUPPORT voice loops its structural cell across a dense non-modulating bar.
render_certified_exchange now threads the accumulating episode notes and rejects any candidate
that increases the cross-rep masked_resolution + literal_repeat count vs the reps already placed
plus the forward seam.

Finding (§19): the certified development does NOT reduce the §16.4 clashes -- it fails exactly the
reps the joint solve fails (hard fragments whose structural counterpoint carries a masked/exposed
clash no diminution can remove; the certified path is locked to the literal subject/CS pitches).
No library subject certifies everywhere (min 1 clash, prize_C_0_236). So the pure §15(3) signal is
infeasible; landed as an additive HYBRID (certified where it seats + joint-solve fallthrough).

EAR-approved (fork i): prize_C_0_236 audition -- 49 certified seats, 1 residual masked_resolution
(bar 16 b4.75) the operator hears as fine. D3 kept on its SOUND. Datum: masked_resolution may
over-flag some ear-acceptable instances (future §16.4 refinement, not taken).

Tests green (95 across episode/certify/checker files). Nothing committed.
