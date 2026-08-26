## 2026-08-24 (16:50) — chord_not_stated gutted to root-and-quality-only (operator ruling); fork-1 resolved, duetto42 organ 0 errors

Operator ruling 2026-08-24: chord_not_stated was accreting per-span third exemptions
(retrieved, free-tail, a half-built episode one) because Bach omits the 2-voice third
11-18% (root 0%). He ruled the pile out -- "if Bach does it, so can we" -- so the third
is now omissible EVERYWHERE, as the perfect fifth already was.

LANDED efd610f8. check_chord_stated faults only on a missing ROOT, a quality-naming
dim/aug fifth, or a seventh; a bare fifth (root+fifth, third absent) is now stated. It
stays the one check that reads notes against the planned chord (without it the tonal
journey is unfalsifiable -- a V/V that plays tonic goes unnoticed), but no longer demands
the third. free_tail_spans stays on check_piece for the SEPARATE masked_resolution
exemption only (unchanged); the third needs no span, so the param left check_chord_stated.
_slot_stated (certified-development seat gate) deliberately still prefers a full triad
(the showcase holds a higher bar than the piece-gate) -- documented as such.

Resolves fork (1): duetto --consort organ --seed 42 -> 0 errors (was 4 chord_not_stated);
E010-clean, fit for the operator's audition. Checker-only relaxation, generation
unchanged (duetto 42 byte-identical at 854 notes). Cross-genre monotone improvement:
invention 1001 7->2, 1002 2->1; duetto organ 41 3->0, 43 9->4; no regressions. Docs:
piece_checker.md chord_not_stated section rewritten, finding 0314 free-tail exemption
marked superseded. Tests: harmony fixtures rewritten (bare fifth passes; rootless +
dim-fifth-missing are the must-reject fixtures). 127 checker tests pass; lawcheck clean.

FLAGGED, pre-existing on master (fail identically at HEAD 036c0a46, NOT from this change):
canon_invariant_test [42]/[13] (voice_unison in the canon render path -- #0325 detection
landed 66e381ca but the canon path lacks the unison-avoidance the episode paths got in
036c0a46), periodic_test::check_periodic_performs_once_no_reprises (a KeyError), and
figuration_trading_test::check_no_voice_crossing_in_any_trading_bar (voice crossing under
trading). These are red on master and want their own sessions -- the never-run-full-suite
policy let them slip in with #0325. The D008 duetto-organ-seed-40 crash task is running
separately.
