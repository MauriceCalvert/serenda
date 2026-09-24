## 2026-09-24 (09:39) — Violin V1 steps 4-6, Bob's read (3 of 4 FIT, rule not met) and the operator's release

The solo violin prelude's V1 is built, read and RELEASED (`docs/Tier3_Design/violin_prelude.md` §11.15). It was
built in `serenda-wt/violin-prelude` (`s/violin-prelude`) and is uncommitted at the time of writing.

**Steps 4-6 (logged one by one on 2026-09-23/24).**
- Step 4 is the frame plan: the rule files, the drawn and placed frame, and the exact plan census (14 placements,
  505,924 walks).
- Step 5 is the passage surface: the figures, re-fits, opening, summit and last bar, the `passage` engine, and the
  exact surface census (563,216 realisations).
- Step 6 is the genre, `gm_program: 40`, the valve and the pre-registration (B 1004, G 1006, B-flat 1000,
  B minor 1003).
- Each pair was composed ONCE: 0 errors, and every fixed bar came out as predicted.

**Bob's blind read.** He rated 3 of 4 FIT.

| Piece | Verdict |
|---|---|
| G | NOT FIT, top fault "NOTHING PULLS" |
| B minor | FIT |
| B-flat | FIT |
| B | FIT |

The top fault in 3 of 4 reads is the mechanical one-figure-per-passage surface, with bars copied exactly.

**The §11.13 release rule was NOT met.**
- Condition 1 fails: 24 of the 26 predicted credits. G's summit and B-flat's key stated are missing.
- Count note: Chaz's verdict line and the render README say "26 of 28". His own per-piece ledger has 26 items and
  24 credits, and §11.15 records 24 of 26.
- The "Bob names a Bach source" stop fired in 4 of 4. It came through the read's "does it remind you of a specific
  piece?" question. In two reads he said nothing is quoted, and the §6.6 anti-copy gate passed on all four.
- Condition 2 holds.

**THE OPERATOR'S RELEASE (2026-09-24).** He heard the four renders in `d:\downloads\serenda\OURS_violin_v1\`
(re-humanised with violin/baroque, target vpo_ks, intensity 0.4; reaper_render with consort
violin_unaccompanied; 93 bpm) and ruled, verbatim: "all 4 are astounding. commit,merge,ff.prune all".
- His ear overrules the unmet rule, and V1 lands.
- The four pieces are the TASTE BASELINE.
- The 24 credited sentences are entered in §8's ledger as "no credited sentence lost".

**Close-out (Chaz's release review, F1-F5).** No violin note moved.
- **F1:** every `frame.yaml` section states `timing` and `applied`, and the loader refuses one that omits either
  (L031). Must-reject fixtures: a section missing either key, and a section naming no timing.
- **F2:** the five copies of `_PITCH_CLASSES = 12` import `common.domain_model_parts.PITCH_CLASSES`. The dominant
  index is one definition, `solo_line_frame_walk.DOMINANT_INDEX` (A007).
- **F3:** the passage engine asserts grain x `base_subdivision` = 1. Must-reject fixture: a brief at twice the
  subdivision. The test briefs now state the genre's subdivision.
- **F4:** the three docstrings now say the engine composes the genre that names it.
- **F5:** the status line and the §11.10 step-6 note record the read and the release.

**Decisions under the /goal delegation ("make sensible decisions yourself", 2026-09-23).**
- **(D-b)** From now on Bob is asked about COPYING, not resemblance: the same notes, or the same passage plan bar
  for bar, with the piece and the bars named. The hard stop fires only on a named copy, and §6.6 stays the
  measured check.
- **(D-c)** Five records the build had tagged Q15 are relabelled: `anchors.pin_opening`, `pin.degrees`,
  `pin.near`, `other` and `refit.other`. Q15's ruling quotes none of them. They now carry `door: provisional,
  ruled: goal-2026-09-23`, and both rulings headers quote the delegation. Their values are unchanged, and they
  stay provisional until V2 measures them.
- **(D-d)** The next stage is V2, the passage tables on the certified DB. It is aimed at D1 (the mechanical
  surface) and carries D2 (hollow octave pin bars) and D6 (B-flat's key). It must keep what the operator heard.

**Also recorded:**
- D1-D8 with their locations, as the V2 work list.
- Design gap D8: §11.12 fault 6 did not name BWV 1007/1 for the G slot, whose statement puts the tonic pedal on
  open G3. §11.12 now has a post-read note.

**Verification** (predicted in writing first, `scratchpad/build/close/prediction_close.txt`):
- **Targeted tests:** the 10 frame and passage files, the engines, quality and walk tests, the valve, and the cello
  grammar test: 395 passed, 8 skipped, 1 failed. The failure is the known cello stamp red
  (`cello_prelude_grammar_test::check_every_cited_mine_carries_the_promoted_corpus_stamp`).
- **Plan and surface censuses and the registered bars:** exact and unchanged.
- **Cello identity** (C, D, B-flat, Dm, seed 1000, `after_close` against `after_rebase`): `.note`, `.mid` and
  `.trace` byte-identical, and each `.brief` has 74 fields with 0 differing.
- **Checks:** `lawcheck --new-only` exits 0, and so does the full lawcheck on the non-test files. `validate.py`
  is OK.
- **Size (M008):** `frame_rules` 45, `frame_keys` 40, `frame_walk` 42, `passage_engine` 36.

The render README in `d:\downloads\serenda\OURS_violin_v1\` predates the release and still says "not released
yet".
