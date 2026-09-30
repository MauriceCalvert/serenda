## 2026-09-30 (13:45) — tail degrees -- the inverted skeleton's degree fix screened and refused under E011; defect recorded, carrier seed design note

Lane tail-degrees (docs/Tier4_Specs/episode_planner_v2.md section 2.1, the step-6 defect record).

Root cause confirmed: extract_paired_skeleton negates an inverted head's levels and keeps the
upright degrees, so chord_resolving_tail, the figure snap/mirror and chord completion read degrees
that do not sound (duetto Dm/1003 bar 6: aims at degree 1, sounds degree 4). Upright zones and every
other skeleton transform keep the invariant (library 7069/7069 lines).

The cure (degrees read from the negated levels, PairedSkeleton asserting the invariant) was built,
tested (must-reject/must-accept fixtures, 5 of 7 failing on the old code) and screened on duetti and
inventions, seeds 1000-1019 in D, Dm, Am, C at master 84b1672fe: 146 pieces, 190 tail choices in 77
pieces aim at the wrong note (24/190 land on a chord tone; every corrected one does). It moved 128
pieces and 12.5% of notes, no new errors, same 14 refusals -- but 85% of the movement is the
certified carriers' rhythm re-draw (render_certified_exchange._slice_token hashes the degree tuple),
13% repetitions flipping carrier/solver because of it, 0 upright moves; the cure's own reach is 110
notes (0.1%), at most 1.76%. Measured, not heard: E011 refuses it. Supervisor decision under the
operator's delegation: code change discarded, record corrected (the "half the population" claim
was wrong), reopen when a listener names such a tail, and decouple the carrier seed from the
skeleton degrees in the same change as the degree fix so the re-draw is deliberate and Bob-judged.
