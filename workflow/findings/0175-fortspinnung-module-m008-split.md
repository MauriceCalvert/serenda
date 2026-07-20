---
id: 175
slug: fortspinnung-module-m008-split
severity: low
disposition: open
scope: composition_model/fortspinnung
rules: [M008]
blocked_by: []
---

# `composition_model/fortspinnung.py` exceeds the M008 module-size cap after the rework

## Repro

```
python workflow/tools/lawcheck/lawcheck_run.py src/composition_model/fortspinnung.py
# -> [M008] module has ~163 statements (M008 cap 80)
```

`fortspinnung.py` is a post-cutoff file (added 2026-07-13), so M008 applies. Its base
(1627b67) was under the cap; the `form: fortspinnung` rework
(`fortspinnung_rework.md` -- modulating journey + key-aligned carrier-swap sectioning +
per-section seam-reseat) roughly doubled it to ~163 statements by adding a cluster of
pure helper functions to the model module.

## Fix (deferred, focused refactor)

Extract the pure helpers into cohesive sibling modules so each is < 80 statements and the
model module holds only `FortspinnungModel`:

- `fortspinnung_layout.py` -- the sectioning cluster: `_tiled`, `_wheel_progression`,
  `_span`, `_fill_material`, `_wheel_placements`, `_swap_roles`, `_relief_index`,
  `_wheel_sections`, `_phase_spans` + the `_HEAD_*` / `_WHEEL_*` / `_MAX_SWAP_BARS` /
  `_MIN_TRADE_SPAN_BARS` constants.
- `fortspinnung_reseat.py` -- the carrier-swap seam-reseat: `_opening_verticals`,
  `_closing_verticals`, `_reseat_section_seam`.

Both are pure functions (A008), so the extraction is mechanical; the fortspinnung tests
(`fortspinnung_form_test.py`) cover the behaviour and gate the move. Deferred out of the
integration close-out (2026-07-20) to keep the shared-master merge low-risk; the function-
level M008 violation (`_reseat_section_seam`, 31 stmts) was fixed inline in that commit.
