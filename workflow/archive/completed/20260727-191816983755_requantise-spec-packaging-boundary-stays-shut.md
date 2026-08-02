## 2026-07-27 (19:18) — Requantise spec: packaging boundary stays shut

Operator asked for a fix to `requantisation_spec.md` §5.1 (`src/` is not importable
from `bach_clean`). Verified the section's facts at `a84a6f3` -- all still true -- then
**reversed its conclusion** rather than implementing it.

## Why the original fix was wrong

§5.2 proposed putting the corpus duration vocabulary in `src/common/constants_duration.py`
and adding `src` to four `sys.path` sites. Three objections:

1. **It merges what D5 forbids.** Facade re-export yields
   `from common.constants import VALID_DURATIONS, <corpus vocabulary>` -- one namespace,
   adjacent lines, in a file whose header says *no value is defined here*.
2. **The reach excludes `src/`.** Corpus-vocabulary consumers are
   `gestures/tools/bach_clean/requantise.py` and `analysis/io/corpus_reader.py:22`;
   composition-vocabulary consumers are `src/theory` + `src/planner`. Zero overlap, so
   `src/common` is a third tree neither lives in.
3. **The new edge would be unpoliced.** `check_a009.py:29,33` rejects only
   executor->planner, checker->planner and `src|gestures -> analysis`. A `gestures -> src`
   import passes lawcheck silently, so `sys.path` is the entire guard today.

Measured supporting fact: every module under `gestures/tools/bach_clean/` imports only
stdlib, `mido` and `tools.bach_clean.*`. That self-containment is load-bearing.

## What replaces it

Per D1 the recogniser needs denominator *bounds*, not a duration list -- so the thing that
wanted sharing was build policy, not a vocabulary. Split by tree:

- `gestures/tools/bach_clean/rational.py` -- pure `raw -> Fraction | None` core, stdlib
  only, policy passed in as arguments.
- `gestures/tools/bach_clean/constants.py` (exists) -- gains the D2 bounds, admitted
  residual denominators, tolerance, `timing_unreliable` threshold.
- `analysis/io/corpus_reader.py:22` `_DUR_NAMES` stays put -- it is a name table, and the
  recogniser never asks for a name. Settles §8's "needs a human call" item 1.
- `src/common/constants_duration.py` still created, holding the **composition** vocabulary
  only, absorbing `thematic_transform.py:22` (#0195). Entirely `src/`-internal.

**Net: zero `sys.path` changes.** D5 is now enforced by tree separation rather than naming.

## Edits made

Spec (`docs/Tier3_Design/requantisation_spec.md`): §5.1 retitled + Decision block, §5.2
rescoped to the composition side with its four path changes withdrawn, new §5.2b for the
corpus side, §5.3 cross-ref to #0195, §5.4 rational/requantise split + import-cleanliness
constraint, §5.6 PYTHONPATH lines reverted to `gestures` / `.`, §6 filing status, §7
Steps 1/3/4/6, §8 item 1 called, §10 new risk R9, §11 new criterion 8, header revision note.

Findings: filed **#0196** (dead `gestures/source/utility/inferkeysignature.py` shim --
unimportable, zero callers, delete it); extended **#0195** to state the module is
`src/`-internal.

Corrections to the spec's own record: §6.4 claimed `analysis/build_bach_clean.cmd` was
untracked -- it is tracked at `67a01a3`. §6.4 and §6.5 deliberately left unfiled (a
one-line edit inside Step 6, and a documented property of a rebuildable table).

`validate.py` clean: 189 findings valid. No code changed; nothing to compose.
