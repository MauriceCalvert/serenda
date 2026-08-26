## 2026-08-23 (16:55) — Episode voice-crossing eliminated by construction; static-rep arpeggio chord-statement unlocked

Landed @5d1300e9 (master+maurice). Two coupled episode fixes + a clean merge with
concurrent master work.

(A) Temporal non-crossing by construction (operator ruling: not a static lane --
the Bach-faithful per-simultaneity invariant upper>=lower). A hard veto in
solve_episode_pair's DP prunes crossed verticals (contract-scoped enforce_no_cross,
False for consort); a clears_crossing gate on the certified arpeggio/exchange
paths; one emit-assert in render_finalise as the L030 proof gate. Deleted the
_seed_uncross accept-soft-crossing fallback. New falsifiable must-reject fixtures.

(B) Static-rep arpeggio chord-statement (#0314 wide-subject gap). _fit_octave was
MODULATING-only on a false "static already in range" premise; a wide subject
(prize_Am_985_00, ambitus a 7th) overshoots -> range fault -> arpeggio dropped ->
non-chord-stating exchange -> chord_not_stated. Fitting was skipped for fear a
re-placed variant "could cross" -- void now that (A) forbids crossing. Fit every
rep.

Merge: master #3ff19bbe added a complementary exchange chord-statement gate
(_states_grid_chords). Combined with (A)+(B): prize_Am_985_00 seed 1000 16 -> 0
errors (voice_crossing 10->0). #0321 (arpeggio seam-vs-statement residual) resolved
-- premise overturned, the exchange pool had a chord-stating seam-clean variant.

Verified: Am + C sweeps 1000-1004 all voice_crossing 0, no throws, errors <=
baseline. 402 episode-surface tests pass (3 pre-existing unrelated). Lawcheck clean.
Audition (seed 1000, error-clean) rendered to d:\downloads\serenda\invention_Am_985_00\
(flac harpsichord, reverb).
