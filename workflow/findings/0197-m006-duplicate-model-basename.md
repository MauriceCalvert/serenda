---
id: 0197
slug: m006-duplicate-model-basename
severity: medium
disposition: open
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
