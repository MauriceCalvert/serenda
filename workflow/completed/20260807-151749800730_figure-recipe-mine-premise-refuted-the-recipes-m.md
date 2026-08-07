## 2026-08-07 (15:17) — Figure-recipe mine: premise refuted, the recipes measure the classifier (#0293)

Handed `workflow/prompts/figure_recipes_mine.md` to re-mine the `preludes` and `inventions`
figure recipes. **Its founding premise is refuted and the mining half was already complete**;
what the verification turned up instead is finding **#0293**, committed at `64008613`.

## The premise, checked before building on it

The prompt claimed the live overlay was mined pre-corpus-rebuild against retired `bach.db`
piece ids. It was not:

- `data/mined/preludes/provenance.json` and `data/mined/inventions/provenance.json` both read
  `"schema": "canonical"`, `"db_label": "canonical.db"`, derivations stamped 2026-08-03 -- i.e.
  after the rebuild.
- `data/grammars/device_schedule/figure_recipes.yaml` is byte-identical to the `preludes` mine;
  `inventions.yaml`'s `figures:` span is byte-identical to the `inventions` mine. Both promoted
  at `e98845fa`.
- Re-running `tools/analysis/mine_figure_recipes.py` over the committed discovery + decorated
  inputs reproduced both artefacts byte-identically (empty `git diff`).

So steps 2, 3 and 5 of the prompt (mine each slice, promote, each slice naming its own overlay)
were done before the prompt was written. The prompt was independently binned unbuilt by the
operator the same day. What remained live was steps 2-4's *reading*: the evidence JSON, and the
slice-vs-slice comparison.

## What that reading found -- #0293

Four measurements, all against `master`-current code:

1. **28-31% of `F.arpeggio` "runs" are fragments below `RUN_MIN`** (494 single-note runs in the
   preludes; 813/2850 short overall, 86/269 in the inventions). `figure_shapes._run_claim` groups
   by *residue* contiguity but `classify`'s emit loop regroups by *token* contiguity, splitting
   any claim whose indices are not adjacent in `toks`. `notes_per_run` therefore ships `p25 = 2`,
   below the `RUN_MIN = 3` that `realize_contract.assert_run_realizes` enforces -- the mine and
   the construction contract disagree about the same constant.
2. **26% of the preludes' `F.trill` is repeated notes.** `osc_mask` fires on
   `toks[i] == toks[i+2]`, trivially true of a repeated pitch; `osc_subtype` sends a partnerless
   run to `F.trill`; `axis_interval` returns 0. Shipped as `{2: 47, 1: 27, 0: 26}`.
3. **The `self_keep` gate cannot fail.** `detect_figures` *is* `figure_shapes.classify`, so the
   discovery labels and the miner's attribution come from one function. All eight figures return
   `recall=1.0`, `passes=true`, coverage 100%, residue 0 -- analytically, not empirically. So
   `passes` cannot serve as the ship/don't-ship filter it is documented to be. The note-level
   `confusion` table is the honest instrument (`F.arpeggio` claims 41% of the notes in its own
   cells; `F.suspension` 15%).
4. **The shape fields do not separate the two repertoires.** `F.scale direction` is
   `{down: 55, up: 45}` in *both* slices; `notes_per_run` is identical for
   scale/osc_axis/neighbour/turn; `contour` and `axis_interval` agree within 3 points across
   corpora 10x apart in size. Only `currency` differs (`{16: 47, 8: 41, 32: 12}` vs
   `{8: 67, 16: 33}`) -- and `currency` is the one field `classify` does not constrain beyond
   `denom >= 8`. **`currency` is the mine's only load-bearing output.**

Point 4 is the prompt's own step-4 falsification, and it sharpens **#0268** rather than
restating it: the shape fields carry no slice signal *to be* characteristic with.

## Prediction vs result, including the wrong one

Step 1 asked for a prediction that `F.arpeggio` currency would be dominated by running
semiquavers in a WTC prelude. Mined: `{16: 47, 8: 41, 32: 12}` -- 16 leads but does not
dominate. Recorded as half wrong. The prompt reads that as evidence of mis-segmentation; the
slice is all 96 preludes rather than the WTC running-16th subset, and #0293's evidence 1 is a
better-grounded explanation of the same smell, so the mis-segmentation inference was not taken.

## Sibling ladder task -- NOT done, deliberately

`#0291` is `wontfix` and archived under the "build vm and excise figuration" ruling, so the
octave-seam work the prompt paired with the mine is dead. Nothing ladder-shaped was written.
(For the record, the seam is genuinely unsolvable by tiling: any tiling ladder containing both
the root and the 7th wraps at a second, since `7 - 6 = 1`. Moot now.)

## Session hazard

The `figmine` worktree this ran in was merged to `master` and pruned by a paired session
mid-measurement, leaving an orphaned `serenda-wt\figmine\workflow\findings\` folder. Nothing was
lost -- the mine deliverables were unchanged -- but the finding had to be recovered from
scratchpad into a fresh `s/fig293` worktree.

## Outstanding

- Nothing carried; the outstanding list is empty.
- `serenda-wt\figmine` remains as an empty-folder remnant awaiting removal.
- `s/fig293` awaits prune approval now the ff has landed.
