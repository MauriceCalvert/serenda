---
id: 0196
slug: gestures-dead-src-import
severity: low
disposition: implemented
scope: gestures/source/utility
rules: [A007, A009]
blocked_by: []
---

# `gestures/source/utility/inferkeysignature.py` imports `common`, which `gestures/` cannot reach

## Repro

The whole module is a two-line compatibility shim:

```python
from common.keysignature import InferKeySignature, infer_key  # noqa: F401  re-export
```

`src/` is not on `sys.path` under **any** documented `gestures/` invocation:

- `gestures/pytest.ini:3` — `pythonpath = .` (rootdir `gestures/`), run via `runtests.cmd:16-17`
- `analysis/build_bach_clean.cmd:2` — `set PYTHONPATH=gestures`
- `gestures/tools/bach_clean/build.py:7` docstring — `PYTHONPATH=<worktree>/gestures`

So from the repo root, `PYTHONPATH=gestures python -c "import source.utility.inferkeysignature"`
raises `ModuleNotFoundError: common`. It survives only because **nothing imports it** — a
repo-wide grep for `inferkeysignature` finds the file itself, this finding, one archived activity
entry, and the docstring of `src/common/keysignature.py`. Zero callers.

## Impact

Two things, both small but real:

1. A file in the tree that cannot be imported. Anyone following its own advice discovers this the
   hard way.
2. It is the **only** existing `gestures → src` import, so it reads as precedent that the edge is
   supported. It is not: `workflow/tools/lawcheck/check_a009.py` does not police it either
   (`_REJECTED` at `:29` covers only executor→planner and checker→planner; `:32-33` rejects only
   `src|gestures → analysis`), so lawcheck passes it silently. That combination — one live-looking
   example plus no checker — is exactly what would let a future `gestures` module take the same
   dependency and only fail at run time.

`docs/Tier3_Design/requantisation_spec.md` §5.1 records the boundary in full and decides to keep
it shut; this shim is the one thing standing on the wrong side of it.

## Fix

**Delete the file.** The move to `common.keysignature` landed 2026-07-15 (see
`workflow/archive/completed/20260715-212948963098_key-finder-to-common-device-probe-0155-key-fixes.md`)
and the shim has had no caller since. A compatibility re-export with zero callers, which cannot be
imported anyway, has nothing to be compatible with.

Check `gestures/gesture_design.md:86` in the same commit — it still describes `InferKeySignature`
as "(vendored)", which stopped being true at the same move.

Do **not** fix this by adding `src` to the gestures path: that opens an unpoliced layering edge to
solve a dead file. See the spec's §5.1 Decision.

## Resolution

Deleted `gestures/source/utility/inferkeysignature.py`. A repo-wide grep for `inferkeysignature`
and `InferKeySignature` before the delete confirmed the caller set was unchanged since the finding
was written: the file itself, this finding, one archived activity entry, the `src/common/keysignature.py`
docstring, and the spec's §5.1. No import to repoint.

`gestures/gesture_design.md:86` corrected in the same commit — `InferKeySignature` is described as
`src/common/keysignature.py` rather than "(vendored)". (The second mention at `:130` names the class
without the stale qualifier and needed no change.)

The `gestures → src` edge is now empty, which is the point: §5.1's boundary has no live-looking
precedent standing on the wrong side of it. No `sys.path` change, per that section's Decision.
