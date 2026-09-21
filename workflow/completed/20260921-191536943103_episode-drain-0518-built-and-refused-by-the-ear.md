## 2026-09-21 (19:15) — Episode drain: #0518 built and refused by the ear, #0414 and #0439 measured

Three findings worked in `serenda-wt\f0518-epcert2` (`s/f0518-epcert2`, tip `c88dfe3f`). None
closed. One fix built, measured and reverted on a blind Bob refusal; two findings measured into
falsifiable shape. Details are in the findings themselves; this is the arc.

**#0518 -- built, measured, REFUSED, reverted, LEFT OPEN.**
The finding's premise held: `driver_pipeline` built the episode carrier's band endpoints out of
`all_notes`, which is `register_authority.md` S7's rejected alternative 5. The fix was built --
`driver_spans._planned_entry_seam`, reading the adjacent entries' planned lines (`EntrySpec.
octaves` + `entry_material_line.entry_line`) and deleting the two `all_notes` readers. The plan
states those seams EXACTLY: 184 of 184 closing seams and 112 of 112 opening seams, zero delta,
over twelve inventions. So the entry half is byte-inert.

Two facts killed the source the finding named. The register script covers only genres declaring a
`register_slice` -- duetto and sinfonia declare none and the duetto renders the same carrier -- and
the DP chain holds no cadence span at all, while 36 of 92 episodes run into one. Giving those 36
no departure (the only thing today's plan admits) was what the build did, and blind Bob caught it
on the error-clean invention C/1000: *"it gets its A5 by a jump of twenty-one semitones from the
C4 that ended bar 27. The peak is not reached. It is teleported to."* That seam is +9 on master and
+21 built; the OTHER cadence seam improved (+5 -> +2) and he praised that passage in the same
read, which is the sharper root: with no planned departure the episode lands wherever the previous
entry left it, so a cadence seam is a coin flip. A follow-on fault the ear named -- hard stop, and
the change is reverted.

Two numbers recorded so they are not re-derived. Band occupancy before/after: **24% -> 24%** of
episode notes outside the episode's own planned band (certified arpeggio 29% -> 30%). The
realised-feedback chase is NOT what puts a quarter of an episode's notes outside that band; that
share is #0515's target and #0515 stays blocked by 518. And the prediction held exactly: 0 bars
moved outside a cadence-followed episode in any of the twelve pieces, which is why the attribution
of Bob's bar-28 fault is certain rather than inferred.

**#0414 -- repro dead, mechanism measured, now blocked on #0518.**
`prize_C_22_56` is gone from the committed library and duetto C/1018 now refuses at plan time on
`development_walk`'s named L021 condition, so Bob's four passages cannot be re-heard. Nine other
duetti compose with 0 errors, so the genre is healthy. New `tools/probe_episode_seam_leap.py`
measures each episode's rep-0 seam leap by realiser: over ten duetti the certified exchange is 32
seams, median 5.0, **6 over an octave** (worst 79 -> 57), against the certified arpeggio's 60
seams, median 2.5, 1 over an octave. The arpeggio is the ONLY rep-0 realiser that reads the
episode's arrival register; the exchange seats at `EpisodeSpec.opening_octave` and the transform
reps at their own planner octaves, both predecessor-blind. The cure is a predecessor input to the
seat, which is #0518's interpolation -- and seating rep 0 from the arrival alone would put a cliff
INSIDE the episode where there is none. `blocked_by: [518]`.

**#0439 -- both named passages gone, one class located, one quantified, one departed.**
Class 1 (the hole) recurs, 6 instances, and **every one is a transform rep that is both fragmented
and diminished** (2 of 5 skeleton notes under `diminish_aggressive`, 3 of 7, 4 of 9) -- the
finding's own hypothesis, confirmed; the root is the fragmentation x transform product. Class 2
(the pivot) is now falsifiable: read against `plan.harmonic_grid`, three of six elided-pivot
half-bars sound 40-55% of their notes outside the chord the pivot exists to state, with the
checker silent at every one. Class 3 has left the episodes entirely -- 12 exposed-second bars over
fourteen pieces, 0 inside an episode.

**Also checked, clear:** the `solver_pair` position-0 DP seed fires nowhere on this pool (zero
`voice_crossing`, zero `voice_unison` across all twenty-two composed pieces). It stays #0472's.

Gates: lawcheck exit 0 with explicit paths, validate 489 findings valid, 67 targeted tests green.
Nothing committed to master; the worktree is unmerged and awaits the operator.
