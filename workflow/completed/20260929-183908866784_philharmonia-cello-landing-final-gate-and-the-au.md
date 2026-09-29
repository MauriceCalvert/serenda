## 2026-09-29 (18:39) — Philharmonia cello landing, final gate and the audition renders for his veto

The last step of the Philharmonia cello landing before the ff (PLAN.md; the id map is phase 1's entry
20260929-153045968800). Branch s/cello-philharmonia at 3b7c86abd, master still 7a374ab19 (no rebase). No code changed.

**Final gate, targeted.** The union of the test files the six phases ran, rebuilt by their own rule (every test
file changed since master, every test file importing a module changed since master or naming a changed tool,
phase A's recorded list, phase B's and A's finders re-run on the tip) plus import_root and packaging: 178 files,
one pytest process each, 32 at a time, SERENDA_CORPUS pointed at the main checkout's corpus. 2849 passed, 0
failed, 1 skipped (repetition_test's real-Bach openings, main-checkout-only samples); that check was then run
against the main checkout's corpus/samples/bach read-only and passed on 1260 openings. lawcheck, full and
--new-only, on all 97 changed .py files: clean. M006: 30 added basenames, no collision. M008 measured directly
on the 59 changed non-test modules: every post-cutoff module within 80/30 (largest new: build_philharmonia_cello_patch
78, exordium_played_length 53, patch_calibration_io 65); two pre-cutoff modules grew past 80, exempt as M008 is not
retroactive -- humanisation/engine.py 70 -> 85 (phase A) and mix/instrument_mix.py 78 -> 88 (B and A). validate OK.

**Renders for his asynchronous timbre veto** (Bob reads notes; no note moved in this landing). Composed on the tip
in parallel, every checker at 0 errors (E010), rendered one REAPER at a time, each temperament-certified by its
consort before REAPER ran; delivered as the runbook S5 eight-file bundle, with one plain README
(CELLO_PHILHARMONIA_LANDING_README.txt), to d:/downloads/serenda/:
- OURS_cello_philharmonia_Fm_1006 (cello_prelude Fm 1006, --humanise cello/cantabile, cello_solo): 0 errors,
  295 notes; measure_temperament IN TEMPERAMENT, A4 415.02, rms 2.47 vs separation 3.35 (P read 2.46).
  Supersedes OURS_cello_philharmonia_P, moved to the Recycle Bin once the new folder was in place.
- OURS_cello_philharmonia_Dm_1006 (Dm 1006, same recipe): 0 errors, 295 notes; IN TEMPERAMENT, A4 414.59, rms 3.34
  vs 3.96. publish/009 is not touched.
- OURS_violin_cello_canon_fifth_1000 (canon_fifth C 1000): 0 errors, 14 warnings; the mix reads IN TEMPERAMENT
  (A4 415.11, rms 2.08); each voice alone UNDECIDED (the VPO violin tunes its own samples; the cello's reading in
  a two-voice render is not separable).
- OURS_sinfonia_wind_trio_1000 (sinfonia C 1000): 0 errors, 4 warnings; the mix IN TEMPERAMENT (415.03, 2.92);
  flute EQUAL (the known #0409/#0412 VPO-flute misreading), bass recorder IN TEMPERAMENT, bassoon UNDECIDED.
- OURS_violin_v1_B_1004_render_check (violin_prelude B 1004 composed, then the V1 recipe exactly as violin_prelude.md
  states it: humanise_midi --consort violin_unaccompanied --profile violin/baroque --intensity 0.4): 0 errors.
  Its .human.mid is 903e28bb..., byte-identical to master 7a374ab19's recorded recipe (--target vpo_ks, run from
  a master export). The released files themselves are no longer on disk (d:/downloads/serenda/OURS_violin_v1 is
  gone), so the V1 release tree d28d7e68c was exported and its own recipe run: .note and .mid identical, and its
  .human.mid differs from ours in exactly ONE message, the tick-0 program change (6 harpsichord then, 40 violin
  now) -- master's K9b (programs from the instrument), before this branch. Every note, velocity, CC and switch arm
  is identical. The mix reads UNDECIDED (VPO violin).
- OURS_prelude_harpsichord_C_1000 (prelude C 1000, harpsichord; the minuet is shelved): 0 errors, 2 warnings;
  the .mid's programs are already harpsichord (6, 6), so no override was needed. The mix reads IN TEMPERAMENT
  (414.68, 3.46); the left hand cannot be read (4 pitch classes with 8+ measurable notes, 6 needed) -- rendered
  alone to rule out silence, it sounds (raw peak -22.9 dBFS) and still cannot be read: a harpsichord bass, as the
  temperament_measure docstring says.
Every compose's .note/.mid/.human.mid equals phase A's screen output for the same seed. Loudness normalised to
-23 LUFS, peaks -7.9 to -12.6 dBFS. Scratch: output/landing/final/.
