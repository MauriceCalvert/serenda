---
id: 0211
slug: m006-unenforced-outside-src
severity: medium
disposition: implemented
scope: tools/callgraph, tools/composition_guide, workflow/tools/lawcheck
rules: [M006]
blocked_by: []
---

# M006 says "project-wide" but is only ever checked under `src/`, and master violates it in 3 places

## Repro

M006 (laws.md:109) reads: *"Source filenames created after 2026-06-29 must be unique **across the
entire project** (not retroactive; existing duplicates are grandfathered)."*

Run the real checker over the whole tree rather than over `src/`:

```bash
python - <<'EOF'
import sys, os
sys.path.insert(0, "workflow/tools/lawcheck")
import check_m006
paths = []
for dp, dn, fn in os.walk("."):
    dn[:] = [d for d in dn if d not in ("__pycache__", ".git", ".pytest_cache")]
    paths += [os.path.join(dp, f) for f in fn if f.endswith(".py")]
for v in check_m006.check_paths(paths=paths):
    print(v.message)
EOF
```

```
duplicate basename 'build.py'  : analysis/interpret/interpret_build.py had been renamed;
                                 remaining -> src/annotation/build.py, tools/callgraph/build.py,
                                 tools/composition_guide/build.py
duplicate basename 'model.py'  : src/annotation/model.py, tools/callgraph/model.py
duplicate basename 'theme.py'  : analysis/interpret/theme.py, tools/callgraph/theme.py
```

7 violations across 3 basenames. Every one is a genuine post-cutoff collision, so none is
excused by the grandfathering clause.

## Why it was invisible

The only automated enforcement was two hand-rolled walkers -- `tests/key_journey_resolver_test.py`
and `tests/sg_rhythm_enum_test.py`, each carrying its own copy of `check_filenames_unique` -- and
both walked **`src/` only**. `tools/`, `analysis/`, `publisher/`, `gestures/` and `rtsf/` were
never scanned, so a collision involving one of them could not be seen.

Finding #0197 is the direct precedent and shows the shape of the blind spot: it caught
`model.py` as `src/annotation/model.py` vs `src/grammar/figures/ritornello/model.py`, fixed the
one inside `src/`, and went green -- while `tools/callgraph/model.py`, the third member of the
same colliding group, sat outside the walk the whole time and still does.

`lawcheck_run.py` does call the real `check_m006.check_paths`, but the pre-commit hook passes it
only the **staged** files, so a collision between two files that are never staged together is
never evaluated.

The two duplicated walkers have since been replaced by a single `check_m006_holds_across_src` in
`workflow/tools/lawcheck/lawcheck_test.py`, which calls the real checker and honours
grandfathering. Its scope was deliberately left at `src/` -- widening it to the project is this
finding, because the fix is a set of renames in trees that the import-root refactor does not
otherwise touch.

## Impact

Medium, not high: nothing is broken at runtime -- Python namespaces `tools.callgraph.model` and
`annotation.model` perfectly well. The cost is that M006's stated guarantee is false, and the
project-wide uniqueness that greps, tracebacks and `digests.json`-style path tables rely on does
not actually hold. It also means the law cannot be trusted as written: a reader who takes
"across the entire project" at face value is wrong today.

## Fix

Rename the six files outside `src/` so each colliding group keeps one holder, then widen
`check_m006_holds_across_src` from `src/` to the repo root (excluding `.git`, `__pycache__`,
`.pytest_cache`) and rename it accordingly. Suggested, following M006's own "descriptive
suffixes, not generic names" guidance:

| file | to |
|---|---|
| `tools/callgraph/build.py` | `callgraph_build.py` |
| `tools/callgraph/model.py` | `callgraph_model.py` |
| `tools/callgraph/theme.py` | `callgraph_theme.py` |
| `tools/composition_guide/build.py` | `guide_build.py` |

`analysis/interpret/theme.py` and `src/annotation/{build,model}.py` then each hold their name
uniquely and need no change. `tools/callgraph/` inserts its own directory onto `sys.path`
(`build.py:24`), so its three renames are contained; `tools/composition_guide/build.py` is
invoked as a path (`python tools/composition_guide/build.py`) and is referenced by its own
README, which must move with it.

Do **not** fix this by narrowing the law to `src/`. The whole-project scope is what makes a
basename a usable identifier in a repo with several import roots collapsing into one.

## Resolution (2026-07-31)

M006 now holds project-wide and is checked project-wide. **0 violations over 1,329
git-tracked `.py` files.**

### The violating set had shrunk, and the walk in the Repro was wrong

Re-measured with the real checker: **5 violations / 2 basenames**, not 7 / 3. The
`theme.py` group is gone -- the import-root collapse renamed `analysis/interpret/theme.py`
to `src/corpus/tools/canonical/interpret_theme.py`, so `tools/callgraph/theme.py` is the
sole holder and renaming it would be churn with no law behind it. It was left alone.

More important, **this finding's own repro over-reports by an order of magnitude**. It
walks the filesystem excluding only `.git`, `__pycache__` and `.pytest_cache` -- but
`output/lab/_shadow/` holds full COPIES of the source tree, so every basename in it is
reported as a duplicate of itself. Measured: **3,257 files walked against 1,329 tracked,
and 900 "colliding" basenames against 14.** The sweep is therefore founded on
`git ls-files`, which is the definition of project source and cannot drift as a hand-kept
exclusion list can.

### Three renames, not four -- and a different third

| from | to |
|---|---|
| `tools/callgraph/build.py` | `tools/callgraph/callgraph_build.py` |
| `tools/callgraph/model.py` | `tools/callgraph/callgraph_model.py` |
| `src/annotation/build.py` | `src/annotation/annotation_build.py` |

The first two are as prescribed. The third is a **deliberate deviation** from the Fix's
`tools/composition_guide/build.py -> guide_build.py`, and the reason is exactly the trap
[#0216](0216-eight-tools-scripts-keep-dead-syspath-bootstraps.md) names as a class:
`tools/composition_guide/build.py` carries a pre-existing **M008 violation (117
statements, cap 80)**, so renaming it obliges splitting a 117-statement module-level
script -- a real refactor with real behaviour risk, dragged into a commit about a
basename. `src/annotation/build.py` is lawcheck-clean, has **three** references, and
`annotation_build.py` matches the convention its own package already uses
(`annotation_render.py`); `model.py` is precisely the generic name M006 tells you not to
use.

`src/annotation/model.py` was left alone on purpose: after the `callgraph_model.py`
rename it holds that basename uniquely, and [#0197](archive/0197-m006-duplicate-model-basename.md)
already ruled it the wrong one to move (eight importers). Both findings' rulings are
honoured.

Renames used `git mv`, and `gitdate` follows renames (`git log --follow`), so no file was
restamped and no grandfathering was stripped.

### The guard is widened, and the widening is falsifiable

`check_m006_holds_across_src` becomes `check_m006_holds_across_the_project`, fed by a new
`_governed_py_paths()` built from `git ls-files`. Runtime 3.8s -- `check_paths` groups by
basename BEFORE dating, so it shells out to git for ~30 files, not 1,329.

The E007 fixture the widening demands is `check_the_m006_sweep_reaches_outside_src`, and
it was PROVEN to reject: against the former `src/`-only walk the governed set's top-level
directories are exactly `['src']`, so all three of `tools`, `tests` and `workflow` are
missing and the check fails. It asserts on the **top-level** directory rather than on any
path component, because `src/` itself contains a `corpus/tools/` -- a naive "is 'tools'
anywhere in the parts" test is satisfied by the src-only walk and proves nothing. That
weakness was caught by running the falsifier against the old basis rather than assuming it.

Verified: 51 lawcheck checks, 7 callgraph checks, 56 annotation/engrave/lilypond/import-root
checks, all green.
