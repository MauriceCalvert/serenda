## 2026-07-11 (17:11) — Gesture-stream P4 step 1: turns-taking CONVERSATION (active bass) (finding #118)

Operator: P3 approved, "straight into P4 on this branch, active bass (CONVERSATION) first". Chose
approach A (turns-taking gesture bass) after I surfaced the doctrinal gap: Bach's raw conversation table
says the two voices move TOGETHER (both run / both sustain), and a gesture both-run PARALLELS -- so a
parallel-safe active bass must trade the figure (curated away from the raw data, legit under "corpus =
curated data").

WHAT: the running figure now TRADES HANDS. GestureStreamPlan gains per-bar `bass_leads`; the model's
_lead_schedule has the BASS answer (take the figure) at each 4-bar phrase end, the melody leading the
rest. The realiser (figuration_gesture) swaps per bar: the FIGURE voice traces its own tonal contour at
the active rhythm, the OTHER voice HOLDS a root -> always oblique -> never a parallel arpeggio. When the
bass leads it figures in its low band and the melody holds high (voice 0 stays above voice 1, L004).

RESULT (compose --genre gesture_stream --home-key C --seed 42): 32 bars, 273 notes, 0 errors. The bass
takes an ACTIVE figure at phrase ends 8/12/16/20/24 (6-16 notes) while the melody holds -- a real call-
and-response; at the sparse ends (4,28,32) both breathe. lawcheck clean; 28 gesture tests (added a
figure-trade fixture); prelude no regression. Rendered D:\Downloads\gesture_stream\ (harpsichord).

STILL OPEN: the bass is active only ~5/32 bars (mostly still a held root -- _PHRASE_BARS knob could give
more airtime); a busy low bass figure may read muddy (LH seated -6 dB). The bass uses its own tonal
CONTOUR but the melody's rhythm (not its own rhythm stream). imitation/subject = P4 full, deferred.
Ear-gated -- awaiting verdict.
