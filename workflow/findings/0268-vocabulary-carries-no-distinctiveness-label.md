---
id: 0268
slug: vocabulary-carries-no-distinctiveness-label
severity: medium
disposition: open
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
