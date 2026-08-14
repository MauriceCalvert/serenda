---
id: 0295
slug: t10-blocked-chromatic-panel-consumes-the-budget-engine
severity: high
disposition: implemented
scope: src/chromatic/panel_render.py, src/realizer/realize_authored.py, docs/Tier4_Specs/vm_implementation.md
rules: [M010, A007, D014]
blocked_by: []
---

## Resolution — 2026-08-14: option (2), migrate the probe to the VM (operator ruling)

`chromatic.panel_render.render_notes` no longer calls `render_figuration`; it renders each constant-key
region span through the VM `broken_chord` via `realizer.realize_authored.render_authored_arpeggio_span`,
which builds a one-span `ResolvedPlan` around an AUTHORED F.arpeggio recipe (the probe has no slice to
mine, so its currency/run-length are stated, not mined). The `figure_family` label (`arpeggio`/`chromatic`)
collapses — the VM has one arpeggiation primitive and the panel's chromaticism lives in the GRID — so it
survives only in the filename and `.json`. This required fixing **#0294** (the probe's minor-key dominants,
e.g. `V/Em chord_pcs [3,6,11]`, crashed the diatonic ladder); the ladder now snaps to the chord's real
pitch class. `tools/chromatic/generate.py` writes all 8 `.mid` through the VM; `tests/chromatic` 28 pass.
With the probe migrated, T10 deleted the budget engine.

# T10 is blocked: the chromatic-panel probe consumes the budget figure engine that T10 deletes

**The VM-migration excision (T10, `vm_implementation.md`) deletes `figuration_renderer.py` and the
budget figure family (`figuration_arpeggio*`, `figuration_chromatic`, `rhythm_budget`, ...). Its edit
list names every deletion and every repoint, but it MISSES one live consumer:
`src/chromatic/panel_render.py` calls `render_figuration(...)` and is driven by the live tool
`tools/chromatic/generate.py`.** Deleting the budget engine breaks the chromatic subsystem.

## The mechanism, read end to end

- `src/chromatic/panel_render.py:24` — `from figuration.figuration_renderer import render_figuration`.
- `render_notes` (`:130`) calls `render_figuration(..., figure_family=<family>)` once per constant-key
  span of a chromatic skeleton, to make it listenable (`chromatic_planner.md`, the M4 fantasia probe).
- `tools/chromatic/generate.py:57-64` drives it with `figure_family` in **`{"arpeggio", "chromatic"}`**
  — so the probe needs BOTH `_render_arpeggio_span` (arpeggio subset: `figuration_arpeggio` ×3 +
  `figuration_inner_fill` + `inner_fill_core` + `rhythm_budget`) AND `_render_chromatic_span`
  (`figuration_chromatic`, whose `spell_chord_tone` T2 already relocated, leaving the render half).
- `tests/chromatic/compose_test.py` exercises it at `figure_family="arpeggio"`.

After T10's deletions, `panel_render` fails to import, `tools/chromatic/generate.py` fails, and the
chromatic test fails. Invariant 3 (`vm_implementation.md` §3: "no `src/` module imports
`figuration.*`") cannot hold while `panel_render` sits on the deleted engine.

## Why this is a ruling, not a mechanical repoint

There is no clean repoint. The three exits are materially different and the operator has authored
views on the chromatic subsystem (`chromatic_planner.md`):

1. **Relocate the arpeggio+chromatic budget subset into `src/chromatic/`** (its sole surviving
   consumer). This is exactly the T12 principle already in the spec for the arioso surface
   ("relocate into its only consumer — one home, not two, A007-clean, pure import motion"). It keeps
   the tree green with byte-identical chromatic output. **Cost:** it keeps ~800-1000 lines of budget
   figure engine alive as chromatic-private, so there are still TWO figure engines — against the "one
   engine" intent of "excise figuration".
2. **Migrate the chromatic panel onto the VM realizer.** Honest to "one engine", but `realize_span`
   demands a mined `ResolvedPlan` + per-span recipe + `pedal_degree` the probe does not have, and a
   toy arpeggiator is forbidden (mined-grammar-is-the-only-way). Real re-engineering, with ear risk on
   a probe the operator tuned.
3. **Retire the chromatic probe (M010).** Honest to "one engine", but loses a documented subsystem
   with its own tool and per-layer tests.

## Disposition

**T10 (and therefore T12, which depends on it) is HELD pending an operator ruling among (1)/(2)/(3).**
The seven-genre note-making stack is otherwise ready for the excision (coverage complete through T9),
so the block is entirely this probe. Recommendation if a ruling is wanted cheaply: option (1), because
it is the spec's own already-ruled pattern and the least risky, with the "second engine" cost recorded
so it is a conscious choice rather than a silent one.
