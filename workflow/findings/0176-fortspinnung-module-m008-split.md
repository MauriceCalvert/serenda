---
id: 176
slug: fortspinnung-module-m008-split
severity: low
disposition: implemented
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

## Resolution (2026-07-31)

Split as designed, and the two blocks turned out to be genuinely independent -- neither
references the other, and only FOUR names cross into the model, so the extraction is a move
with no re-plumbing.

| module | statements (cap 80) | holds |
|---|---|---|
| `fortspinnung.py` | 76 | `FortspinnungModel` and its own defaults |
| `fortspinnung_layout.py` | 61 | the sectioning cluster + the `_HEAD_*` / `_WHEEL_*` / swap constants |
| `fortspinnung_reseat.py` | 33 | `opening_verticals`, `closing_verticals`, `reseat_span_seam` |

The four crossing names become PUBLIC, matching the sibling convention
(`fortspinnung_subject_draw.draw_seatable_subject`): `fill_material`, `phase_spans`,
`closing_verticals`, `reseat_span_seam`. Everything else stays private to its module.

`_DOMINANT_DEGREE` was deleted rather than carried across -- a single occurrence in the whole
tree, its own definition. It documented that "the wheel DELIVERS the dominant to the
cadence", which `_WHEEL_STATIONS`' trailing 5 already says.

### The test battery had to move with it

Repointing the test's imports is a four-line edit, and it tripped exactly the trap
[#0216](0216-eight-tools-scripts-keep-dead-syspath-bootstraps.md) names as a class: touching
`fortspinnung_form_test.py` obliged compliance, and it was already at 107 statements. Rather
than cut it at statement 80 it was split along **the same seam as the source**, which is the
acceptance bar [#0210](0210-canonical-test-modules-exceed-m008.md) sets for its own two files:

* `fortspinnung_layout_test.py` -- 9 pure geometry checks, no compose, milliseconds;
* `fortspinnung_reseat_test.py` -- the 3 seam-reseat units;
* `fortspinnung_form_test.py` -- the 6 that need a real compose.

All three under the cap, **18 checks green**, and the fast geometry checks no longer sit
behind a 78-second compose.
