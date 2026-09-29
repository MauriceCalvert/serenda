## 2026-09-29 (12:56) — Operator ratifications 2026-09-29: PT readings, bob.md line, M011; nvoice-s1 pruned

Operator ratifications of 2026-09-29, asked in chat at his request ("ask me questions"). They are written into the docs.

- The perceptual target's 2026-09-28 readings of the parts ruling (`nvoice_perceptual_target.md`) are now marked [proposed 2026-09-28 -> RATIFIED 2026-09-29]. They cover: crossing between separate players; fusion and collision as the faults between them; every part's lead turn; a planned co-run; the "Who judges" lines; S5's "Bob is the gate".
- `bob.md`'s FORMATION line and multi-voice rewrite: RATIFIED.
- M011's wording (`laws.md`) is RATIFIED as worded: engine code only, and the keyboards exempt from the swap test by name.
- Design S10.6 items 13 and 14 and the build plan's "left for him" paragraph are updated to match.

He also kept the stage order (the restatement, then M1-M4 and A3b, then T1-T3 and the keyboard formations).

Housekeeping on his word:
- `serenda-wt\nvoice-s1` is pruned, and its branch `s/nvoice-s1` (tip eb1b9396a, on master) is deleted. The worktree held UNCOMMITTED S2.3 work that the earlier harvest had only partly taken: 15 tracked files and 19 untracked files, including the mined texture grammar and companion rhythm. A complete snapshot was taken first, to `nvoice-parts\output\nvoice_parts\harvest\s2_3_full\`:
  - the tracked diff, verified by `git apply --check -R` against the live tree;
  - every untracked file, byte-compared;
  - the output folder, compared with `diff -r`.
- Published 007 was NOT changed. He approved updating its `.brief` from the renamed consort (sinfonia_trio -> wind_trio, 937cd3646) on my claim that no note would move. The claim was wrong. Composed from a corrected copy exactly as Q1 composes a bundle (the nvoice-parts tree, performed pass), 007 gives a different piece: 450 notes against the bundle's 539, nearly every note different. The fix would replace the published piece, not restore it, so it is left for his republish call (after Bob). The worktree guard also refuses edits under the main checkout's `publish/`.
