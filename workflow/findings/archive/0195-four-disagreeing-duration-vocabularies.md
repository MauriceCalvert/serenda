---
id: 0195
slug: four-disagreeing-duration-vocabularies
severity: medium
disposition: implemented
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

## Resolution

**Settled by narrowing the planner, not by widening L006** (operator ruling 2026-07-27). The
membership decision turned out to be far less costly than the finding assumed, because three of
the four disputed values were already unreachable:

| value | reachable in composed music? | why |
|---|---|---|
| `1/32` | no | only from halving a 1/16, which `can_diminish` already refused |
| `3/32` | **yes** | halving a dotted quaver (3/16): it cleared the old `d >= 1/8` guard and was returned verbatim by the snap |
| `3/4` | no | only from doubling 3/8 — and `augment_cell` has no production caller; it is used only in tests |
| `1/1` | no | doubling 1/2, same dead path |

So the entire live disagreement was `3/32`, and that path could not compose either:
`output.score_source._validate` asserts every duration is a whole multiple of 1/16, so a dotted
quaver reaching the scheduler's diminution branch (`planner/derivation_scheduler.py:218`) crashed
the compose rather than composing an illegal 32nd. **No shipped music contained an out-of-L006
duration**, which is why narrowing was not an ear question.

That exposed the underlying defect: `can_diminish` claimed in its docstring to test grid-membership
of the halved value but actually tested `d >= 1/8` — necessary, not sufficient for dotted values.

### What changed

- **`src/common/constants_duration.py`** (new) declares `VALID_DURATIONS`, the single composition
  duration vocabulary, per spec §5.2. Re-exported from the `common.constants` facade.
- **`src/theory/sg_constants_tables.py`** no longer declares it; it imports the owning sibling and
  re-exports, so all sixteen `from theory.sg_constants import VALID_DURATIONS` sites resolve
  unchanged. The sibling is imported rather than the facade because that module is deliberately
  plain literals with no loader dependency.
- **`src/planner/thematic_transform.py:22`** — `VALID_DURATIONS_SORTED` deleted. It was never a
  legality vocabulary: its only consumer was `_nearest_valid_duration`, the snap used by `augment`
  and `diminish`, and the name appeared nowhere else in the tree.
- **The snap is gone entirely.** `_nearest_valid_duration` was a fixer function (*"any function
  that 'fixes' things is illegal; fix at source"*), and under a narrowed set it would have been
  actively harmful: 3/32 is equidistant from 1/16 and 1/8, so a tie broken by sort order would
  have "diminished" a dotted quaver at a 1:3 ratio, silently. It is replaced by `can_augment` /
  `can_diminish` predicates plus asserts in `augment` / `diminish`.
- **`src/planner/cell_transforms.py`** gains `can_augment` and delegates both predicates to
  `thematic_transform` (A007 — the constraint belongs to the vocabulary, not to the cell-shaped
  wrapper). The cell-level asserts are dropped, leaving one guard per transform.
- **`docs/Tier4_Specs/music_math.md:41-63`** corrected: the real six-value set, the real canonical
  source, and why the 1/16 floor and minim ceiling are where they are.

### Behavioural change

Exactly one, and it is not audible: a source cell carrying a dotted quaver now takes the
scheduler's `restate` branch instead of `diminish` (`derivation_scheduler.py:218-222` already
handles `drive == False`, and its own comment reads *"diminish when on-grid, else restate"* — the
stricter guard is what that comment always described). Previously that cell crashed the compose.

### Verification

`tests/cell_transforms_test.py` gains three reject fixtures and one acceptance fixture (E007 — a
validator that has never failed proves nothing):

- `check_diminish_refuses_dotted_quaver` — the #0195 case, asserting in-test both that the fixture
  clears the OLD `>= 1/8` bar and that 3/32 is not a composed value, so the fixture cannot rot into
  a tautology.
- `check_augment_refuses_leaving_the_vocabulary` — minim → 1/1 and dotted crotchet → 3/4.
- `check_duration_guards_accept_what_they_should` — the guards are not vacuously false, and a
  mixed-duration cell is judged by its worst member; the same cell is diminish-rejected and
  augment-accepted, so neither guard may be inferred from the other.

`gestures/tools/midi_to_note.py` left alone as instructed — its `# lawcheck: vendored` opt-out is
deliberate and the script is self-contained by design.

### Not fixed here

The `CLAUDE.md` / memory-index drift listed above (the decoration chain omitting `certify_build`
and the source-side `tools.bach_clean.build`) is documentation of the corpus pipeline, not of the
duration vocabulary; it belongs with the spec's Step 6 rebuild, which is the commit that touches
that chain. `digests.json` needs no change — it quotes `VALID_DURATIONS` *membership*
(denominators {2,4,8,16}), which this work did not alter, and names no file path.

---

## Superseded in part, 2026-08-03

The narrowing this finding landed -- `VALID_DURATIONS` floored at the semiquaver, the planner
narrowing to it rather than L006 widening -- was REVERSED for the floor by operator ruling on
2026-08-03: the DEMISEMIQUAVER is a composed value again. The reason it was refused here (32nd-
level speed is ornament/humanisation territory) was measured against the corpus and holds for
`{1/48, 1/24, 1/64, 3/64, 1/96}`, but not for 1/32: 7 of the 50 live mined head gestures carry
one, including two that are scalar RUNS rather than decorations, and the floor made `wtc_prelude`
abort on 3 of every 10 independent draws instead of making those gestures unwritten.

What this finding established and what SURVIVES intact is the more important half: there is ONE
duration vocabulary and the planner does not get its own. The 2026-08-03 work kept that and
separated a different conflation the single floor had hidden -- the composed GRID
(`constants_duration.COMPOSED_GRID`, now 1/32) from the SUBJECT lattice
(`SLOTS_PER_WHOLE_NOTE`, still 16). `score_source` had been borrowing the subject lattice for
the engraving assert. The dotted semiquaver 3/32 this finding also refused remains refused.
