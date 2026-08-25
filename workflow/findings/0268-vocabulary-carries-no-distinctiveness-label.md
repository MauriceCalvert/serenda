---
id: 0268
slug: vocabulary-carries-no-distinctiveness-label
severity: medium
disposition: implemented
scope: src/analysis/gesture, src/analysis/contract, docs/Tier3_Design/analysis_harness.md
rules: [E007]
blocked_by: []
---

# The distinctiveness label `analysis_harness.md` §6 makes a first-class output — and §12 makes part of the `banalyser` contract — has never been built, so a mined grammar can still quote one piece

## Problem

`analysis_harness.md` §6 specifies it:

> **Vocabulary carries a safety label.** The `VOCAB` schema gains a per-class
> **distinctiveness** field — `genre-general` (safe to reuse) vs `distinctive-to-one-witness`
> (a plagiarism hazard) — computed by TF-IDF over the set … Both prior analyses tripped on the
> witness's own contour; making distinctiveness a first-class output is what stops a mined
> grammar from quoting a single piece.

§12 repeats it as one of the four things the harness must give `banalyser`, and
`.claude/skills/banalyser/SKILL.md` promises it in the report: *"the vocabulary (with each
cell's generic-vs-dialect-vs-off-limits label)"*.

**It does not exist.** `grep -rn "distinctive" src/analysis/` finds it only in the workflow
prompts, where an AGENT is asked to judge it by eye. There is no TF-IDF, no per-class field on
the emitted grammar, and nothing computed over the set.

## Root cause

Never built. It is not a regression: the analysis_pipeline_completion plan lists it as stage 3
item 3 (*"It has never been built"*) and that item did not land with the rest of stage 3.

The corpus already holds the shape of the answer — `tCell` carries `df`, `tf` and `idf` over
movements, computed by the interpret pass — so the ingredient exists and is unread by the
gesture leg, which mines its own vocabulary from the slice's notes.

## Why it matters

This is the one tier the honesty gradient calls **genuinely extractable**, and the label is
what makes the extraction safe to use. Without it there is nothing between "this cell recurs"
and "this cell is Bach's fingerprint in one prelude", and the failure mode is the one both
prior analyses hit: a mined grammar that quotes its witness.

## Fix sketch

TF-IDF over the mined cells of the SLICE, with the document frequency taken over the slice's
movements. Emit a per-class label on the grammar document (a third value beside the two §6
names — a cell in every movement of a family is `genre-general`, one in a single movement is
`distinctive-to-one-witness`, and the band between them needs a name and a measured boundary).

Whether to read `tCell.idf` instead of recomputing is a real decision, not a detail: `tCell` is
a CORPUS-WIDE aggregate, so its idf answers "rare in Bach", while the label wants "rare in this
family". They are different questions and the second is the one §6 asks.

## Reject fixtures (E007)

* a cell present in every movement of a fixture slice must be labelled `genre-general`;
* a cell present in exactly one must be labelled `distinctive-to-one-witness`;
* **must not reject:** a slice of ONE movement, where every cell is trivially in one witness —
  the label must say so honestly rather than the miner refusing, and a checker that treats
  every single-movement slice as an error is useless.
* the boundary itself, both sides, so the band's threshold cannot change silently.

## Resolution

Implemented 2026-08-25 (findings-remainder pass). The distinctiveness label is built on the mined
**figure recipe** — §6's "the dimension the figure-mining pipeline lacked", and the artefact that
actually carries per-figure document frequency (`n.pieces`).

- **`analysis.device.figure_recipes.distinctiveness(*, df, total)`** returns the per-figure label
  from `df = n.pieces` (movements witnessing the figure) over `total` (the slice's mined-movement
  count, computed in `figure_mine.mine` as the pieces with a decoration): `df == 1` →
  `distinctive-to-one-witness` (the one-witness pole, regardless of slice size); `df / total >=
  GENRE_GENERAL_MIN_FRACTION` → `genre-general`; the band between → `dialect`. `df == 0`
  (insufficient-n / unwitnessed, e.g. `F.subject`) → no label. `figure_recipes.build` threads it
  onto every recipe, so `emit_yaml` serialises it.
- **The band boundary is a named, measured normative constant:** `GENRE_GENERAL_MIN_FRACTION =
  0.75`. It is not arbitrary — across the three mined slices (inventions N=15, preludes N=95,
  motion_preludes N=20) the per-figure `df/N` values fall in a core cluster (>= 0.85) and an
  occasional cluster (<= 0.66), with **0.66–0.85 empty**, so 0.75 sits in a real gap and no figure
  lands on the boundary. Justification and the cluster evidence are in the constant's docstring.
- **idf, not full tf-idf:** the safety question is presence over the family; a per-run `tf` weight
  does not change which of the three classes a figure is. Recorded in the constant's comment and
  §6.
- **The band NAME** is `dialect`, aligning §6's two poles (`genre-general` /
  `distinctive-to-one-witness`) with the three tiers the `banalyser` SKILL already names
  (generic / dialect / off-limits).

**Reject fixtures** (`tests/analysis/figure_distinctiveness_test.py`, 7 green): a figure in every
movement → `genre-general`; in exactly one → `distinctive-to-one-witness`; a **one-movement slice**
labels honestly (`distinctive-to-one-witness`), not a refusal (the must-not-reject case); the
boundary pinned both sides (df/total 0.75 → general, 0.74 → dialect, and an assert on the constant
so it cannot move silently); an unwitnessed figure → no label. Verified end to end on the real
`inventions` slice via `data/mined/inventions/` (no DB): the six core figures label `genre-general`,
`F.suspension` (8/15) and `V.turn` (5/15) label `dialect`, `F.subject` (0) is unlabelled.

**Note:** the committed `data/mined/*/figure_recipes.yaml` are frozen and do not yet carry the
field; the emitter now produces it, so the label lands on the next regeneration of each slice
(`tools/analysis/mine_figure_recipes.py`) — no artefact was regenerated here (freeze policy).
`analysis_harness.md` §6 updated to record the build.
