---
id: 0188
slug: treatment-to-transform-is-engine-unification-not-rename
severity: low
disposition: wontfix
scope: src
rules: [A002, A007]
blocked_by: []
---

# `treatment → transform` is the engine-unification, NOT a standalone rename

The last open rename.md §B item (`treatment → transform`) **cannot be executed as a
mechanical term rename** — unlike ensemble→consort (0181), forces→instrumentation (0182),
ambitus→compass (0183), section→span (0184), and verb→figure (0185), which were all
name-only and byte-identical.

## Why it is blocked (concrete)

**`transform` is already a distinct, live concept.** The material-transform OPERATION
exists under that exact name:

- `src/episode/rhythm_transform_apply.py::apply_transform`, `rhythm_transform_types.py::TransformSpec`
- `src/subject_generator/transform_catalogue.py::apply_transform` (augment / diminish / invert /
  retrograde / fragment — the `transform(material, kind) -> material` of vocabulary.md §7)
- ~30 further identifiers: `Transform`, `TransformResult`, `TransformSpec`, `apply_transform`,
  `_get_transform`, `build_transform_schedules`, `cell_transforms`, `cs_transform`,
  `follower_transform`, …

**`treatment` is a SEPARATE concept** — the voice-configuration recipe (`TREATMENT_VOCABULARY`
= {statement, imitation, stretto, inversion, augmentation, diminution, fragmentation,
dialogue_invert}; `EntrySpec.treatment`). Only four of its eight members are material
transforms; `statement` / `imitation` / `stretto` / `dialogue_invert` are voice-config /
timing recipes, not `material -> material`.

**Six files use BOTH** `treatment` and `transform` today
(`common/domain_plan.py`, `episode/figure_select.py`, `figuration/gait_renderer_dev_span.py`,
`subject_generator/objective_transform_counts.py`, `subject_checker_voices.py`,
`subject_stretto.py`). A blind `treatment -> transform` sweep would collide two distinct
concepts *within the same file* (e.g. `Treatment` -> `Transform` onto the existing
`Transform`; `apply`/schedule helpers clashing) and produce broken or ambiguous code.

This is precisely what `vocabulary.md` §7 encodes — "a **treatment** is a recipe that
**assigns** a transform" — and what rename.md §B states: these decisions "land WITH the
engine-unification work, not as a standalone rename (they change structure, not just names)."

## Disposition

**wontfix as a rename.** The correct work is the A002 one-engine unification: merge the
treatment-recipe machinery into the transform-op machinery, reclassifying each treatment
(the four true transforms fold into `transform`; the voice-config recipes need their own
home — a "treatment" that assigns a transform, or a distinct recipe term). That is a design
task (see `prelude-unification-design-diagnosis` thread), tracked there, not here. Also
noted: `verb` is dropped and the mined/device-ISA tokens are now `figure`s (0185); the
figure ⟷ transform split is the other half of the same unification.

With this, **all of rename.md §A and the verb half of §B are landed** (0180–0185);
`treatment -> transform` is the one item that is design-coupled, not a rename.
