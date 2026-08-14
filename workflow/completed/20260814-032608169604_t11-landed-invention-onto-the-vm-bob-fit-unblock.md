## 2026-08-14 (03:26) — T11 LANDED: invention onto the VM (Bob FIT), unblocked by note-neutral #0296 fix

Routed the invention onto the VM (invention.yaml: form: device_schedule, schedule_type: inventions,
realizer: vm, cell_source: subject_generator) and added `dialogue` to device_schedule.legal_idioms
(D.trade IS a dialogue; the resolver validates the genre idiom against the form). cell_source is the
subject_generator, NOT the prelude's mined (the invention's cell is a subject; no inventions_cells.yaml).

Seed 1000: 28 bars, 476 notes, 6 errors. Bob (blind, isolated, .note only) returned FIT: a genuine
two-part invention with the carrier-swap invertible counterpoint (T7's joined runner+companion, D.trade)
working — "behaves, not decoration" — a subject that develops, parallel-tenths invertible writing at
bar 13, an authentic circle-of-fifths cadence, a real registral arc. Non-sinking faults: parallel
twelfths bar 4, a chromatic patch, tessitura extremes, narrow rhythmic vocabulary.

INVARIANT 4 first failed (invention seed 1 hard-threw on the Q3 bug #0296). Per way-of-working ("the
blocker IS the change") I fixed #0296 note-neutrally: quality_invariants.check_no_repeated_quality was
a FALSE POSITIVE on a V/V -> V pair — both slots are forced-major by the B2 leading-tone contract and
never drawn, so the adjacency is compelled. Added a third Q3 exclusion (_is_applied_dominant_pair, a
slashed numeral) beside the two it had (unnameable, prolongation), with E007 fixtures both ways.

Verified: prelude/invention seed 1000 BYTE-IDENTICAL pre/post fix (Bob's verdict stands); all seven
genres compose at seed 1 (invariant 4); chord_quality_test 21 pass. T11 + #0296 integrated to master.
Render invention_C_1000 for the operator's ear.

REMAINING: #0294 still hard-throws on mixture seeds (prelude 3/7/1006, invention 1001) — the ladder
cannot spell a mixture chord the quality route draws; a separate deferred defect. And T10 is BLOCKED
on #0295 (chromatic-panel consumes the budget engine) — needs an operator ruling; T12 depends on it.
