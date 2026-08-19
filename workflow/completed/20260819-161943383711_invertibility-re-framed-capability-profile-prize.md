## 2026-08-19 (16:19) — Invertibility re-framed: capability profile + prize query + intricacy ladder

Re-framed counterpoint invertibility from a linear "triple" prize to a capability
PROFILE, and redefined the prize. Recording/selection re-frame, not a solver rebuild.
Worktree s/invert-profile off master @bdddd56d.

UNIFY TO ONE SOURCE (operator ruling 2026-08-19). Invertibility is now measured ONCE,
on the solved pair's concrete pitches, by new counterpoint.certify.invertibility_profile
(realised inversion re-checked with check_piece per 7/9/11 in the pair's canonical key)
and STAMPED on GeneratedSubjectPair.invertible_at / inversion_shifts by pair_export. The
DCP layer READS it (DcpCertification.from_pair) instead of re-certifying. The vestigial
solve-mode scalar (LibraryEntry.invertibility, discarded by the bridge, never consumed)
is retired; library.fill_library now returns pairs, deduped by content. Verified: the
moved measurement reproduces the committed invertible_at/inversion_shifts on ALL 353 rows
of 4-4_1bar_bar, 0 mismatches.

PRIZE = {tenth & twelfth} & (>=1 stretto), octave DROPPED from the requirement (a measured
capability, not a handicap). is_prize -> 9 in certified and 11 in certified and stretto.

INTRICACY LADDER (opt-in): ResolvedBrief.intricacy (genre YAML / --intricacy, default
"ordinary"): ordinary any legal subject / rich {tenth&twelfth} / tour_de_force the prize.
DcpSubjectSource._select_row filters the seed-indexed draw to the rung -- the prize is a
QUERY over the committed rows, no re-sweep. common.constants.INTRICACY_LEVELS.

MEASURED YIELD (4-4_1bar_bar, 353 subjects), the stop-and-report gate: tenth&twelfth = 335
(95%); {10&12}&NOT octave = 22 (recovered by dropping the clamp); with-stretto = 20 (5.7%);
OLD prize (8&10&12)&stretto = 19; NEW prize (10&12)&stretto = 20 (+1). Vindicated at the
CAPABILITY level but the prize is STRETTO-bound -- stretto, not octave, is the scarce axis.
Widening it is stretto-as-a-solver-mode, out of scope.

GATE. Targeted tests green: counterpoint suite 47 (incl. new certify_test + rewritten
export_roundtrip), subject_dcp certify/search/report/entry + source 39, resolver/legacy
library 47. Confirming composes (invention, C, seed 1000, BLAS-capped): pinned
--subject prize_C_0_33 -> 35 bars 595 notes 13 errors (== the D3 baseline exactly),
bar-1 == [1,5,3,1,2,3,4,3,2,1,7,6] (MATCH). Unpinned --intricacy tour_de_force -> drew
prize_C_0_255 (invertible_at [8,10,12], stretto) and composed it. Behaviour-preserving on
notes: NOT ear-gated (unlike D3, which changes texture).

Docs: counterpoint_solver_legal_set.md S5/S7 corrected + new S12 (the re-frame + the yield).

OUTSTANDING (raise to operator, not a blocker): the committed 4-4_1bar_bar manifest's
prizes: span + prize_count tally were written under the OLD triple&stretto definition
(git_rev 8c6b1b97). The selector queries subjects: so it is unaffected, but a re-sweep +
re-promote would refresh the manifest's own prize labels (19 -> 20).

STATE-FIRST gap this leaves: the profile/query/ladder make the library SELECTABLE by
intricacy; they do not make a movement PERFORM it. Deploying the certified voice exchange
(inversion_shifts) and stretto in EPISODES is D3 -- the profile is its input. And the cert
is whole-pair; an episode voice-exchanges a FRAGMENT under a rhythm transform, so D3 must
re-certify the slice or restrict to whole statements.
