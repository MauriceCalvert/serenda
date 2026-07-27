---
id: 0195
slug: four-disagreeing-duration-vocabularies
severity: medium
disposition: open
scope: src/theory, src/planner, docs/Tier4_Specs
rules: [L002, A007, L006]
blocked_by: []
---

# Four duration vocabularies exist and they disagree; the spec still names a dead canonical source

## Repro

Four independent declarations of "the legal note values" live in the tree, and they do
not agree on membership:

| site | contents |
|---|---|
| `src/theory/sg_constants_tables.py:113` `VALID_DURATIONS` | `{1/2, 3/8, 1/4, 3/16, 1/8, 1/16}` — the L006 source of truth |
| `src/planner/thematic_transform.py:22` `VALID_DURATIONS_SORTED` | 10 values, **additionally admits `1/32`, `3/32`, `3/4`, `1/1` — which L006 forbids** |
| `gestures/tools/midi_to_note.py:22` `VALID_DURATIONS` | 10 values; marked `# lawcheck: vendored` at line 9 |
| `docs/Tier4_Specs/music_math.md:45-48` | states a **fourth** set, and names `andante/shared/constants.py` as "canonical source" |

`thematic_transform.py` is not inert: it uses its wider set to gate augmentation and
diminution, and to snap durations at `:160` (`_nearest`). So the planner can legally
produce durations the L006 vocabulary forbids, without any checker firing.

The `music_math.md` reference is stale doc-drift — `andante` is not this project's
canonical source for anything.

## Impact

L002 / A007 violation with a live semantic consequence, not merely duplication: two
modules in the same engine disagree about what is legal, and the disagreement is
silent. A change to `VALID_DURATIONS` does not propagate to the planner.

## Fix

Fold `src/planner/thematic_transform.py:22` into a single shared declaration and have
the planner import it. The membership disagreement is a **decision that must be settled
explicitly** — either the planner's extra values are legal (and L006 / `VALID_DURATIONS`
must widen) or they are not (and the planner must stop emitting them). Do not paper over
it by taking the union.

Leave `gestures/tools/midi_to_note.py` alone if its `# lawcheck: vendored` opt-out is
deliberate. Correct `docs/Tier4_Specs/music_math.md:45`.

This is scheduled as step 3 of the requantisation project
(`docs/Tier3_Design/requantisation_spec.md` §5.2, §5.3, §8), which creates
`src/common/constants_duration.py` in any case. Filed separately because the
disagreement is a defect in its own right and predates that work.

The shared module is **`src/`-internal**: every one of the four sites is under `src/`,
is the vendored `gestures/tools/midi_to_note.py`, or is a doc, so settling this needs no
packaging or `sys.path` change. It is unrelated to the corpus-side duration work, which
stays inside `gestures/` (spec §5.1 Decision, §5.2b).

## Related doc drift found alongside (fix in the same sweep)

- `CLAUDE.md` and the memory index document the decoration chain as ending at
  `piececlass_build`. It omits `certify_build` (T7, landed at `3f7fed9`, already in
  HEAD) and the source-side `tools.bach_clean.build` step. The memory note
  "T7 certify remains" is stale.
- `tools/composition_guide/digests.json` quotes duration constants in generated prose
  and will go stale if they move.
