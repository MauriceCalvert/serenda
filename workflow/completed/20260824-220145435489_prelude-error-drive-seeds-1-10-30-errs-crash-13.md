## 2026-08-24 (22:01) — Prelude error-drive seeds 1-10: 30 errs+crash -> 13, six seeds clean

Drove prelude checker errors down across seeds 1-10 (operator /goal). Inventory: 30 errors + 1 hard crash; seeds 5,6 already clean.

FIVE root causes found (each = an open finding), then fixed the tractable/normative ones and stopped at the ear-gated boundary.

LANDED (2 commits, integrated to master + maurice @7bc6e488):
- crash (seed 8): spun_parallel shadow reserved no ceiling headroom for the emission-time chromatic raise (F->F# over the LH compass); mirrored the figure voice's summit_headroom (#0207).
- A: MIN_SEVENTH_SPAN 1/2 -> 3/4. A single 3/4 or 6/8 bar spans 3/4 and slipped the 1/2 gate, drawing a 7th the sparse per-bar figuration could not voice (chord_not_stated on every 3/4 prelude). Device-schedule-scoped in effect. Durable onset-count gate belongs to #0328.
- B: masked_resolution gains the retrieved-gesture-interior exemption its 3 sibling checks already carry (dissonance/chord_stated/rooted_arrivals) -- verbatim Bach, kept live at the seam. +2 fixtures.
- D: forbid a non-tonic pedal as the walk's FIRST device (derived from recipes) -- an opening dominant pedal planted I over 5^ (finding 0320 two-voice case).
- #0316: retrieved final's TOP line seated in the soprano compass (not the whole gesture's min at the bass floor), removing the seam plummet (seed 1 F5->A2=32st). Resolved 0316.

RESULT: 30 errs+crash -> 13; seeds 1,2,4,5,6,10 error-clean; zero follow-on faults; targeted tests + lawcheck green; the 2 pre-existing red-on-master cadence tests (0317, 2/2-major no-fit-final) unchanged.

CORPUS-REFUTED and NOT done: a sequence-root checker exemption -- Bach sounds the root in locked parallel-6th spans 100% (23,470 windows), so it would mask a real defect.

DEFERRED (operator ruling, finding 0329): the residual 13 are all chord_not_stated root/quality-tone-missing in three thin-2-voice sub-cases (parallel-6th sequences, pedals, dominant-prep). sound-the-root (figure opens on root -> first-inversion 6ths) was PROVEN directionally (seed 7 6->0) but spawned a follow-on physical_leap on seed 1 (the figure register trajectory assumes the third-opening) -- reverted per way_of_working; the register reconciliation is design-first ear-gated work.
