---
id: 372
slug: render-surface-opt-in-cannot-be-taken
severity: medium
disposition: open
scope: surface.surface_render
rules: []
blocked_by: []
---

# The surface algebra's opt-in cannot be taken: `render_surface` asserts a head and an AriosoPlan no production planner draws

## Problem

The surface algebra has exactly one production entry. `PeriodicModel.render_model_body` hands a
figuration span to `render_surface` when the genre declares a `surface:` block
(`src/composition_model/periodic.py:322`). `render_surface` then asserts, before any family dispatch
(`src/surface/surface_render.py:55`):

```python
assert variant is not None and variant.head_name and spec.arioso_plan is not None, (...)
```

No production planner satisfies either half:

- `PeriodicModel` builds the only production `GaitVariant` (`periodic.py:252-259`) without
  `head_name`, which defaults to `""` (`src/common/domain_plan.py:191`). The comment above that
  default already says so: the planner that drew the head fields was deleted under
  vm_implementation.md D3, and every dance leaves them empty.
- Nothing in `src/` assigns `arioso_plan=`. The only spec carrying both fields is built by hand in
  `tests/surface_fixtures.py` (`head_name="sic"`, `arioso_plan=plan`).

The producer of both was `src/composition_model/periodic_arioso.py`, deleted with the D3 excision
(`eef62753`, 2026-08-07). So the first `surface:` block on any periodic genre raises AssertionError
before a note is rendered, whichever recipe it declares -- the assert precedes the register dispatch.

The surface tests cannot see this: they inject exactly the two fields production never sets, so
`surface_render_test` exercises an input the planner cannot produce.

## Why it is its own session

`workflow/todo.md` records the operator ruling of 2026-09-14 that unshelving the dance family must
resuscitate the surface algebra "in the same breath", and it described that as "a `surface:` block on
ONE dance plus an audition -- not a build". That plan throws on its first compose. Deciding what a
surface span's head and plan come from is a design question, not a patch, and it belongs to the
dance-unshelving session.

## Repro

Static, read from the code above; not yet run. To reproduce, from a worktree add a `surface:` block to
a periodic genre, e.g. `data/genres/bourree.yaml`:

```yaml
surface:
  register:       keyboard_4voice
  rhythm:         bourree
  deployment:     voice_led_cantabile
  accompaniment:  pulsing_triad
  voicing:        voice_led_veto
```

then `.venv\Scripts\python.exe tools\compose.py --genre bourree --home-key C --seed 1000 --out <dir>`.
Prediction: AssertionError at `surface_render.py:55`. The recipe keys come from the triage and are
unverified -- check each against the family tables in `src/surface/` first, so an unbound key does not
refuse at `_select` before the assert is reached.

## Fix sketch -- not settled

Establish first which recipe families actually READ the head and the plan. Then either the periodic
planner draws them for a surface span -- and a dance's head must come from a legitimate source (D020
names the subject generator for thematic material) -- or `render_surface` requires them only for the
families that consume them. Not a default head: that is a fallback.

## Provenance

Found 2026-09-15 by the `workflow/todo.md` triage that followed the 2026-09-14 uncompleted-work survey.
The survey's three surface entries stopped at "unreached in production" and did not notice the path
would throw if reached.
