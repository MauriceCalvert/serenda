---
id: 0184
slug: rename-atomic-section-to-span
severity: low
disposition: implemented
scope: src, data/cadences, docs
rules: [A007]
blocked_by: []
---

# Rename B: the code's atomic time-tile `section` → `span`

Per `d:\downloads\rename.md` §B and `vocabulary.md`: `vocabulary.md` §1 reserves
**Section** for the *rhetorical division*, but the code called its atomic planning tile
(one contiguous, single-key, single-type bar range that tiles the piece — `entry` /
`episode` / `cadence`) a "section" too. Operator **ratified `span`** for that tile
(2026-07-22), so the collision is resolved by renaming the code tile, not the canonical
Section.

Operator scope decision (2026-07-22): rename **everything including the annotation
layer** — the annotation A/B "section" marks are the atomic tile and become `span_marks`.
This is a design-coupled rename (rename.md §B), not one of the byte-neutral §A sweeps;
it was nonetheless verified byte-identical on the mechanical outputs (below).

## Resolution

Renamed the atomic-tile `section` concept to `span` across code, the cadence data key,
and docs; verified byte-identical on the mechanical outputs (details below).

### What changed (atomic tile → span)

- Types / methods: `PieceSection → PieceSpan`, `PlanSections → PlanSpans`,
  `build_sections → build_spans`, `_check_section_boundaries → _check_span_boundaries`,
  `section_type/keys/notes → span_*`, `trace_render_section → trace_render_span`,
  and the per-model/helper names (`draw_arioso_sections`, `_wheel_sections`,
  `render_continuous_section`, `_plan_sections`, `_build_pedal_sections`,
  `_reseat_section_seam`, `_assign_section_families`, …).
- Fault kind (R016): `"section_boundary" → "span_boundary"` (checker + `constants_piece`
  + tests + laws.md R016 text).
- Cadence slot (rename.md §B names it): `CADENCE_SLOT_SECTION_END`, the string
  `"section-end"`, and the `section-end:` key/values in `data/cadences/policy.yaml`
  → `span-end`.
- Annotation: `section_marks → span_marks`.
- Module files `git mv`: `piece_checker_sections.py`, `fortspinnung_sections.py`,
  `driver_sections.py`, `episode/section_builder.py`, `planner/entry_planner_sections.py`,
  and `exordium/exordium_section*.py` → `*span*`.
- Tier 1: `definitions.md` §17 rewritten (span is the ratified tile name; no more
  "pending ratification"), `laws.md` R016, `vocabulary.md` §8 (reserved-word note);
  atomic-tile identifiers aligned across 20 Tier 2–5 docs.

## What was deliberately NOT renamed

- The **Form** `sectional` / `SectionalModel` / `sectional.py` (a different axis).
- The stats-report emitters `_emit_{cells,vertical,summary,horizontal}_section` and the
  subject-writer "Section N" comments (document/report sections, English).
- `yaml_section` (a section of a YAML file), `intersection`.
- Doc-reference prose "spec section 2", "render_mix section 5.3" (guarded by a
  `section <digit>` lookahead), and bare-word "section" in design-doc prose.

## Verification

`compileall` clean. Targeted suites pass (checker 86, cadence 42, plus the broad
model/planner/annotation/exordium/episode run). Compose of `gavotte` and `invention`
(the latter multi-tile / A-B labelled) is **byte-identical** on `.note`, `.mid`,
`.trace`, `.ly` vs the `a46ab30` baseline (only the timestamped `.pdf` and the sanctioned
`.human.mid` render-time RNG differ). Relates to
[[0180-definitions-conflicts-vocabulary-hierarchy-forces]], A1 (0181), A2 (0182),
A3 (0183). `verb`/`treatment → transform` (rename.md §B) remain deferred to the
engine-unification work.
