## 2026-09-17 (15:57) — Close-draw guarantee: body-currency surface filter, mode-aware metre draw, prelude 2/2 and 9/8, B3 attack rule

Trigger: `compose --genre prelude --affect klage --seed 34` threw "no Bach final fits mode=minor metre=2/4" (operator: fix A and B, robust, never again; address prelude.yaml's stated limitations).

B (surface): the running-final filter no longer compares the close window's median note with 1.5x the surface. Corpus: 135 of the 209 finals closing a 16th body sat above that ceiling (86 with an 8th median) -- Bach's broadened close -- and all nine minor 2/4 finals. Now: the SOURCE body runs in the piece's currency (mined `body_currency`, common.currency) and the STAMPED lines run at least that fast (judged in the walk; a window-wide close currency was tried and refuted -- 18 finals stamp 8th-or-slower lines while inner voices run). BWV 1041's quarter-note stamped close stays out; 56/588/905 (8th bodies) stay out.

A (prevention): the walks are generators shared by the draw and cadence.final_coverage.final_drawable; brief_resolver_metre.metre_palette filters by mode/surface/voice count; a declared metre with no close is refused at resolve. tests/close_coverage_guarantee_test.py holds every genre x affect x mode.

prelude.yaml: 2/2 and 9/8 unlocked (9/8 major only, by the filter; 9/8 metric-weight row added), 3/2/12/8 dead excludes dropped, inert subject_length_bars and development_journey_* removed (also toccata_prelude, prelude_arch), stale comments corrected.

B3 defect surfaced by the confirmations and fixed (operator: fix in branch): a transformed cell holding a note across a half-bar chord change left the window unattacked and crashed every second voice (relief breath; liquidation augmentation, BWV 922 in 2/4). One rule, theory.cell_attack, now read by the head draw, _rederive_cell and the relief gate.

Confirmed: 445 targeted tests; the operator's seed 34 composes (Em 6/8, BWV 997, 0 errors); C 9/8 s1002, C 2/2 s1000, invention/sinfonia A s1000 0 errors and note-identical across the B3 fix. Cm 2/4 s1001 now reaches engrave and refuses on a latent gather-pedal spelling fault (#0480). Blind Bob 0/5 FIT, body faults dominating (B3 follow-ons, #0415, parallel-sixth shadow); close-owned: seating/seam (#0417, #0399). Findings filed #0476-#0480. Uncommitted, awaiting operator.
