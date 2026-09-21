---
id: 512
slug: master-ships-a-red-import-root-test-for-a-dead-probe
severity: medium
disposition: implemented
scope: tools/probe_cello_prelude_voices.py; tests/import_root_test.py check_only_the_sanctioned_bootstraps_survive
rules: []
blocked_by: []
---

# `tests/import_root_test.py` fails on master, on a probe that points at a pruned worktree

## Problem

```
.venv\Scripts\python.exe -m pytest tests/import_root_test.py -q
FAILED tests/import_root_test.py::check_only_the_sanctioned_bootstraps_survive
assert not {'tools/probe_cello_prelude_voices.py'}
```

Surfaced at the gate of the #0511 work (2026-09-20), which touches none of this. The file is
tracked and the failure is master's: it arrived with `8f7b1d15`, the cello-prelude S18.6 commit.

## Why it cannot simply be repaired

`tools/probe_cello_prelude_voices.py:32-37`:

```python
ROOT = Path(r"D:\projects\serenda-wt\cello-clock")
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "src"))

import mine_cello_prelude_strands as STR
```

**The worktree it names does not exist** -- `cello-clock` was pruned; `git worktree list` shows
`cello-bow`, `cello-soprano`, `episode-compass`, `f0497-prizes`, `prelude-voices`. So the file is
not merely violating a hygiene rule, it is dead: deleting the two `sys.path` lines (which is what
the test's own message instructs) would leave `import mine_cello_prelude_strands` failing, because
the flat `tools/` dir is deliberately outside the distribution.

Both allowlists are closed to it, by their own terms:

- `_KNOWN_DEAD_BOOTSTRAPS` -- "This set must only ever SHRINK; empty closes #0216." Adding an entry
  is against the set's stated contract.
- `_OTHER_TREE_ENTRY_POINTS` -- "Tools entry points that bootstrap a DIFFERENT tree the install
  cannot provide." The shape fits, but the tree is gone, so listing it there would launder dead
  code as a sanctioned entry point.

So the only repairs are to DELETE the file or to re-point it at a live tree and make it runnable.

## Why it is filed rather than fixed

Three things put the decision outside this session. The operator excluded the cello-prelude family
from the current drain; the probe is RETRACTED (`cello_prelude.md` S18.9 -- its minimal-total-motion
split is register-blind, and its "3-8x more disjunct" claim is withdrawn as circular) and recorded
as deliberately kept as the record; and the allowlist that would silence the test forbids its own
growth. Deleting a file someone chose to keep, in a family this session was told to skip, is his
call and not mine.

## The call he needs to make

Delete it -- the retraction it records lives in `cello_prelude.md` S18, git history keeps the file,
and a probe that names a pruned absolute path can never run again -- or re-point `ROOT` at a live
worktree and keep it runnable. Either closes the test. A third option, shrinking the probe to
something the editable install can serve (drop the `tools/` import, read the mine from
`data/mined/cello_preludes/`), is more work than a retracted probe is worth.

## Repro

```
.venv\Scripts\python.exe -m pytest tests/import_root_test.py -q
```

One failure, naming the file. Green once the file goes.

## Resolution

Fixed by making the probe runnable: the dead `ROOT` constant and its two `sys.path.insert`
lines are gone, which is exactly what the test's own message instructs, and
`import mine_cello_prelude_strands` now resolves the way it does in every sibling.
`tests/import_root_test.py` is GREEN (6 passed); neither allowlist grew.

**This finding's premise for "why it cannot simply be repaired" was wrong.** It says deleting
the two lines "would leave `import mine_cello_prelude_strands` failing, because the flat
`tools/` dir is deliberately outside the distribution". The flat dir is outside the
DISTRIBUTION -- `import tools.x` is refused, and `import_root_test` pins that -- but a
`tools/` script run BY PATH has that same flat dir at `sys.path[0]`, which is precisely how
all twenty `mine_cello_prelude_*.py` siblings import each other today (`census` imports
`chains`, `harmony`, `register` and `strands` by bare name, with no bootstrap). The bootstrap
was never load-bearing; it was a copy of the pruned worktree's own path.

So the operator's call was never needed: the third option the finding costed as "more work
than a retracted probe is worth" was free, and neither of the two it offered (delete, or
re-point at another absolute worktree path -- which would reproduce the defect the day that
worktree is pruned) had to be taken.

Keeping it, rather than deleting it, on the evidence: `cello_prelude.md` S18.6 is retracted
**in part** -- "The cost/null result stands; the claim that the parts are VOICES does not."
A surviving measurement whose code can no longer be run is not a record. The probe's docstring
now carries that retraction itself, so the withdrawn reading cannot be re-cited from the file,
and names `tools/mine_cello_prelude_voices.py` as the successor. Its stale usage line
(`probe_voices.py`, the name it had in `cello-clock`) is corrected to the repo-relative one.

Verified by running it: `--bars 2` over BWV 1007/1008/1009 prints the three blocks at k=2
and k=3 with both nulls, exit 0.

Commit: see the branch tip for `fix(#0512)`.
