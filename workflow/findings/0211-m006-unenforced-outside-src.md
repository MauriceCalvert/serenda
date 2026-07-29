---
id: 0211
slug: m006-unenforced-outside-src
severity: medium
disposition: open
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
