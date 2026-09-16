## 2026-09-05 (18:07) — #0352 fixed: a retrieval stratum sampled pitches, not notes

`compose --genre invention --home-key C --seed 1000` closed with the lower voice striking C3
**28 times** — 26 consecutive 32nds — into the final. 0 errors, invisible to every checker.

## Root cause: a stratum was a per-attack pitch SAMPLE, not a note

The 2-voice retrieved close is the outer *strata frame*. `finals_geometry.verticals` deliberately
samples every **sounding** pitch at each attack (held notes included — that is what stops a
sustaining voice being dropped into a false unison), and `strata_lines` then emitted **one note per
sample**. A pitch a source voice HOLDS across k attacks was sampled k times and came out as **k
re-attacks**. Bach's held tonic pedal under a running upper line became a machine-gun.

This also explains the finding's own puzzle — 28 on 2-voice, 1–2 on 3-voice. The `n >= 3` draw uses
`voice_lines` (the true per-actuator voices with their real durations); only the `n == 2` frame went
through the lossy sampling. **The asymmetry WAS the defect.**

Measured on the committed library (537 finals): **4854 of 16700 two-voice strata attacks (29.1%)
were re-articulated holds**; 72/537 finals carried a lower-line same-pitch run >= 8 (max 32), 36/537
an upper-line one (max 24). The invention was the median outcome, not a corner case.

## The fix, at source — identity, not pitch equality

- `finals_geometry.identified_verticals(window)`: verticals whose sounding entries are
  `(midi, note_id)`, sorted `(-midi, note_id)` so ties are deterministic (A005). `verticals()` is now
  that with identities projected away — one window, one truth, stored artefact byte-identical.
- `finals_geometry.strata_from_window(window, n)` replaces `strata_lines(vert, n)`: same geometry,
  but consecutive samples of ONE note rejoin into one note whose span is their total.
- `cadence_retrieval._lines` reduces the entry's true `voices`, not the stored `verticals` —
  verified: `voices` reconstructs `verticals` **exactly for 536 of 537** finals (the one difference
  is the miner's 6-dp rounding), so **no re-mine is needed** to adopt it.
- `tools/extract_bach_finals.py` gates on `strata_from_window` too, so the miner's legality check
  (#0343) judges the same lines the draw will sound.

The test is the note's IDENTITY, never pitch equality — which is what makes this a fix rather than a
blind coalescer. Of the library's 108 long runs, **37 are genuine Bach re-attacks and survive
untouched**; only the 71 real holds rejoin. `tests/cadence_finals_geometry_test.py` ships the
must-reject pair: a held bass must come back as ONE note, a four-times-struck bass as FOUR.

## Confirming compose (predicted, then run once)

`invention C/1000`: lower-voice longest same-pitch run **28 -> 2**, upper 5 -> 2, notes 701 -> 672,
37 bars / **0 errors** / same 2 pre-existing body warnings. **Body bars 1–35 BYTE-IDENTICAL**; the
SAME final is drawn with the same pitch sequence — only the holds stop being restruck, and the upper
line's one genuine re-attack (bar 36 beat 2.12) correctly survives. The close's lower voice is now a
whole-note C3 into the final C3: Bach's held bass. `duetto G/1000` (the other 2-voice genre): 0
errors, longest close run 2.

## One measured, deliberate consequence

Rejoining changes what `_no_unwarranted_chromatic` sees (a chromatic that was "followed by itself"
now shows its real resolution), so **21 finals newly clear that gate** and **42 of 600 draw
combinations change** (7%; 558 unchanged). All changes sit on the SLOWER surfaces (subdivision 1/8,
1/4); the running 1/16 surfaces the invention/duetto/prelude use are unchanged. One combination —
major 12/8, subdivision 1/16, variant 0 — went from **NO SURVIVOR** (an L030 hard compose failure)
to a valid draw, so the fix also removes a latent crash.

Not re-mined: the library still carries the old flattened gate's DROP set, so the pool may be
conservatively small (never invalid). Re-mining needs `canonical.db` / the main checkout — the same
prerequisite #0347 carries, and it should ride with it.

Gates: lawcheck clean on all four edited files; 139 cadence/close tests pass;
`docs/Tier3_Design/unified_close.md` reconciled in the same commit. A/B for the ear at
`d:\downloads\serenda\close_ab` (invention A_before / B_after, plus the duetto). Worktree
`s/findings-canon-wontfix`. **Ear gate outstanding — the close of every 2-voice piece changes.**
