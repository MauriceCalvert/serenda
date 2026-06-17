# Andante salvage — frozen reference

Copied 2026-06-10 from `D:\projects\Barok\barok\source\andante` (the
predecessor melody-generation project, which was not under version
control) before its retirement. **Everything here is frozen reference
(Tier6), not live data or live code.** On any overlap, Sérenda's own
`data/` and `src/` win.

## What is here and why

- `viterbi/` — the tuned Viterbi engine sources: `costs.py` (the 30+
  cost-term vocabulary with tuned constants — ground truth for the
  cost-term audit in workflow/todo.md), `pathfinder.py` (2nd-order DP),
  `corridors.py`, `pipeline.py`, `generate.py`, `mtypes.py`,
  `scale.py`, `test_brute.py` (brute-force verifier), `demo.py`.
  The extracted spec is docs/Tier4_Specs/viterbi_specs.md; this is the
  verbatim source behind it.
- `viterbi/bachsamples/` — the Bach two-voice corpus (BWV 772, 832,
  836, 838, 841 as .mid + .note + analysis notes) that
  docs/Tier3_Design/weight_learning.md's `bach.db` was to be built
  from. The DB never existed; this is the raw material.
  `viterbi/bach_compare.py` is the prototype corpus-evaluation tool.
- `data/` — Andante's full musical-knowledge YAML set. Highlights for
  Sérenda's roadmap:
  - `archetypes.yaml` — dramaturgical archetypes: rhetorical section
    proportions (exordium/narratio/confutatio/confirmatio/peroratio),
    full tension curves, key schemes, compatible affects. Richer than
    the tension_curves.yaml extract Sérenda kept; primary input
    candidate for the arc_planner build (v1_plan.md, order-of-work 4).
    Adoption into live data/ requires reconciling with the blessed
    affect->curve defaults (v1_plan.md ruling 4).
  - `figuration/rhythm_templates.yaml`, `figuration/cadential.yaml`,
    `figuration_profiles.yaml`, `figurations.yaml` — the figuration
    system the viterbi_design architecture names alongside the
    diminution table.
  - `arcs.yaml`, `energy.yaml`, `cpe_bach_rules.yaml`,
    `cadence_formulas.yaml` and the rest — unmined; kept whole rather
    than curated, because deletion of the source project is permanent.

## Already ported (do NOT re-import from here)

- The 28K diminution table: Sérenda's
  `data/figuration/diminutions.yaml` is the same Quantz/CPE Bach table,
  *extended* (69 figures vs 65 here) and split per-interval under
  `data/figuration/diminutions/`. The outstanding todo item is wiring
  it into episode_solver, not copying data.
- `bass_diminutions.yaml` likewise lives in Sérenda's `data/`.

## What was deliberately left behind in andante/

The `andante_engine/` itself (a different architecture: phrase
expanders, guards, realiser passes — superseded by Sérenda's
specification/realisation design), `docs/` (208 MB, media-heavy),
`photos/`, `htmlcov/`, `output/` artifacts, and tests. If andante/ is
deleted, those are gone; everything load-bearing for Sérenda's roadmap
is in this directory.
