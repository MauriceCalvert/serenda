---
id: 0197
slug: m006-duplicate-model-basename
severity: medium
disposition: implemented
scope: src/grammar/figures/ritornello, src/annotation
rules: [M006]
blocked_by: []
---

# M006 is violated on `master`: two `model.py` under `src/`

## Repro

```bash
python -m pytest tests/sg_rhythm_enum_test.py::check_filenames_unique -q
```

```
AssertionError: Duplicate basename 'model.py':
  src\annotation\model.py and src\grammar\figures\ritornello\model.py
```

The checker (`tests/sg_rhythm_enum_test.py:333`, `check_filenames_unique`) walks `src/` and asserts
no two non-`__init__` `.py` files share a basename. It is currently RED on `master`.

**Neither file is grandfathered**, which is what makes this a real violation rather than a
checker-scope quibble. M006 exempts only names created on or before 2026-06-29:

| file | created | grandfathered? |
|---|---|---|
| `src/annotation/model.py` | 2026-07-08 (`9bf6358`) | no |
| `src/grammar/figures/ritornello/model.py` | 2026-07-22 (`49c1b72`, *refactor(grammar): rename verb→figure*) | no |

Both exist at `master` (`git ls-tree master` confirms both).

Note that **`workflow/tools/lawcheck/check_m006.py` does not catch this**, and that is worth
understanding before "fixing" the checker instead of the files. It flags a collision only when
*both* members are post-cutoff *and both are in the path list it is given* — the pre-commit hook
passes only staged files, so a commit touching one `model.py` never sees the other. The law is
project-wide; the incremental checker is necessarily not. `check_filenames_unique` is the
whole-tree scan that closes that gap, and it is the one reporting correctly here.

## Impact

M006 exists so a traceback line, an editor tab, or a grep hit names one file unambiguously. Two
post-cutoff `model.py` under one tree defeats that, and the repo's own falsifiable whole-tree
checker says so — the law is not merely aspirational here, it is enforced and failing.

The practical cost right now is that **`check_filenames_unique` is a standing red**, so any session
running a broad test selection sees a failure unrelated to its work and has to re-derive that it is
pre-existing. A permanently-failing checker trains people to ignore checker output, which is the
expensive part.

## Fix

Rename one file and repoint its importers. The ritornello one is the cheaper and the better name:

- `src/grammar/figures/ritornello/model.py` → `ritornello_model.py` (it declares `RitornelloModel`,
  so the basename would finally match the type it exports).
- One importer to repoint: `src/composition_model/__init__.py:19`
  (`from grammar.figures.ritornello.model import RitornelloModel`).

`src/annotation/model.py` is the wrong one to move — it has eight importers across `annotation/`,
`output/` and `tests/`.

Confirm with the checker itself, which must go green:

```bash
python -m pytest tests/sg_rhythm_enum_test.py::check_filenames_unique -q
```

## Provenance

Found 2026-07-27 while running the duration-touching test selection for #0195 (requantisation spec
Step 3). Not caused by that work — neither file is in its diff, and both are present at `master`.
Filed rather than fixed in place because the rename is unrelated to the duration vocabulary and
belongs in its own commit.

## Resolution

Fixed 2026-07-28. The finding under-counted the violation twice; both corrections are recorded
here rather than edited into the text above, so the original diagnosis stays legible.

**There were two duplicate basenames, not one.** `check_filenames_unique`
(`tests/sg_rhythm_enum_test.py:333`) asserts on the *first* collision `os.walk` reaches, so
`plan.py` was hidden behind `model.py`. A whole-tree scan
(`find src -name '*.py' ! -name '__init__.py' -printf '%f\n' | sort | uniq -d`) reports both.
Renaming only `model.py` would have left the checker red and the finding's own acceptance test
failing. Neither `plan.py` is grandfathered either:

| basename | file | first appears (`git log --follow --diff-filter=A`) |
|---|---|---|
| `plan.py` | `src/figuration/fortspinnung/plan.py` | 2026-07-03 (`4879b48`) |
| | `src/grammar/figures/ritornello/plan.py` | 2026-07-11 (`9e74c64`) |

The same asymmetry that picked the ritornello `model.py` picks the ritornello `plan.py`: 3
importers, all inside its own package, against 12 for the fortspinnung one across
`composition_model/`, `figuration/` and `tests/`.

The dates in the Fix table above are *arrival-at-current-path* dates (`49c1b72`, the verb→figure
rename). Followed through the rename, `ritornello/model.py` is 2026-07-09 (`46c827d`) and
`ritornello/plan.py` is 2026-07-11 (`9e74c64`). Both readings are post-cutoff, so the verdict is
unchanged — but `check_filenames_unique` has no grandfathering logic at all, so the argument never
depended on the dates.

**"One importer to repoint" was three.** The finding missed `tests/ritornello_ending_test.py:22`,
which imports two module-privates (`_FINAL_CLOSE_TEMPLATE`, `_truncation_seam`).

### Changes

Two `git mv` renames, giving the package a consistent prefix on both of its generic names:

- `src/grammar/figures/ritornello/model.py` → `ritornello_model.py`
- `src/grammar/figures/ritornello/plan.py` → `ritornello_plan.py`

Import sites repointed:

| site | now imports |
|---|---|
| `src/composition_model/__init__.py:19` | `ritornello_model` |
| `tests/ritornello_ending_test.py:22` | `ritornello_model` |
| `src/grammar/figures/ritornello/ritornello_model.py:38` | `ritornello_plan` |
| `src/grammar/figures/ritornello/plan_builder.py:11` | `ritornello_plan` |
| `src/grammar/figures/ritornello/grid_builder.py:19` | `ritornello_plan` |

Doc drift fixed in the same commit: `docs/Tier3_Design/analysis_harness.md:609` named the old
path in the E-phase re-home plan.

No behaviour change — pure rename plus import repoint; no line inside either module was touched
beyond its own `RitornelloPlan` import.

### Verification

```bash
python -m pytest tests/sg_rhythm_enum_test.py::check_filenames_unique tests/ritornello_test.py tests/ritornello_ending_test.py tests/ritornello_pad_test.py tests/ritornello_farpoint_test.py tests/ritornello_register_test.py tests/ritornello_suspensions_test.py tests/ritornello_tables_test.py -q
```

`46 passed`. `check_filenames_unique` is green — `src/` now holds no duplicate basename at all,
so M006's whole-tree checker is off standing-red rather than merely one collision lighter.
`compileall -q src tests` clean. `lawcheck_run.py` over the six touched files: 0 violations,
exit 0 — and confirmed falsifiable in the same session (a probe file carrying `try:` + `print()`
is rejected with L001 and L016, exit 1), since a silent pass from that runner proves nothing on
its own.

### Related

`tools/composition_guide/digests.json` carries 14 references to `src/grammar/verbs/…`, a tree
that no longer exists. Pre-existing (stale since the 2026-07-22 verb→figure rename), not caused
by or fixable in this commit — filed as **#0202**.
