## 2026-07-15 (22:34) — Item 1: mined verb realization recipes (wtc_prelude)

Filled the generative grammar's skeletal `verbs:` recipes (was `{realize: <primitive>}`
only) with mined pitch/rhythm params, per grammar_yaml_schema.md verb-recipe. Analysis
deliverable only -- NOT wired into the live base_recipes.yaml (ear-gated). Branch
s/industrialise-analysis (worktree). Design in analysis/docs/verb_recipe_mining.md.

## Method (survived a 4-lens adversarial critique -> v2)
A per-cell PRECEDENCE PARTITION (verb_shapes.classify): every note of a voice-bar is
claimed by exactly one verb (suspension > hold > osc_axis > trill > turn > neighbour >
arpeggio > scale), so no note is double-attributed (v1's bug: the BWV846 frame was claimed
by both hold AND arpeggio). The model's discovery label scopes the bars/voice; the partition
isolates the notes. Only params FREE of each verb's predicate are mined; restated values
(pitch_source, censored currency) ship as evidence. New: V.osc_axis houses bariolage/broken-
third (wide-interval axis oscillation) that v1's |d|<=2 filters rejected. The partition IS
the item-3 DETECT verb layer (built item-3-ready).

## Modules (all lawcheck-clean: M008/L019/L016/L001/L022/A008)
decorated_read (pure .txt parser), device_bars.parse_voice_bars (voice-aware; parse_bars now
its projection -- a bug fix, old regex dropped bars on 'S:1,17 A:3'/'B2:'; committed-grammar
ripple measured ZERO), verb_run (predicates), verb_shapes(+_osc) (the partition), verb_measure,
verb_recipes, verb_gates, verb_mine (pure core), mine_verb_recipes (IO shell). 5 test files,
54 analysis tests pass (no regression).

## Result -- coverage 95%; cell-recall vs the model's labels
pass (>=0.60): suspension 1.00, hold 0.99, trill 0.93, osc_axis 0.84, scale 0.80.
below: arpeggio 0.58 (borderline; 26% -> osc_axis Alberti split, 28% short-run), neighbour
0.48, turn 0.43 (narrow-oscillation family confusion the critique predicted). subject excluded
(no shape-predicate). NOT tuned over the bar (E007) -- reported honestly.

## Bob (musical plausibility of the recipes -- no render, so no audio audition)
The mined params are textbook baroque: trill oscillates 1-2 semitones at 32nd/64th
(axis_interval {2:55,1:45}, currency {32:49,64:37}); arpeggio is arch-shaped 16ths, 100%
chord-tone; scale leans descending 58/42; bariolage spans a 4th-6th axis; suspension is
dissonant (chordtone 31%). No recipe is musically nonsensical. The one perceptual truth
behind the low turn/neighbour recall: they ARE one ornament family by ear, not three
separable gestures -- the classifier's confusion mirrors the perception.

## Chaz (architecture)
Single source of truth: the partition classifier is BOTH the item-1 attributor and the item-3
DETECT verb layer (A007). Pure core + IO shell (A008); parse_bars unified via parse_voice_bars
(L017); gates fixed a priori with per-filter near-boundary reject fixtures (E007). Source limit
handled honestly: the committed .txt carries no offset, so suspension falls back to the 's' flag
(evidence-only) and beat-valued span_beats is deferred to the DB path -- finding #0166 (D014).
span shipped as notes_per_run (exactly observable). currency emitted subdivision-relative
(pieces bimodal: 16th x31 / 8th x12) rather than a misleading pooled mean.

Deliverable: analysis/runs/wtc_prelude/verb_recipes.yaml + .evidence.json (gitignored,
regenerable via `python -m analysis.device.mine_verb_recipes`).
