---
id: 0216
slug: eight-tools-scripts-keep-dead-syspath-bootstraps
severity: low
disposition: open
scope: tools
rules: [A007, M008, L001, L019, A001]
blocked_by: []
---

# Eight tools/ scripts still carry a dead `sys.path` bootstrap

The packaging refactor replaced every `sys.path.insert(0, ROOT / "src")` with the
per-checkout editable install (pyproject.toml). Eight scripts were **reverted** and keep
theirs, so the repo is inconsistent: some entry points bootstrap, most no longer do.

- `tools/allgenres.py`, `tools/genresamples.py`, `tools/repetition_cli.py`,
  `tools/tessiture_chart.py`
- `tools/humanise_midi.py`
- `tools/lab/lab_core.py`, `tools/lab/_falsify_cs.py`, `tools/lab/subject_runner.py`

(The `sys.path.insert` calls in `tools/**/*_test.py` are NOT this: those reach a flat tool
dir, which stays outside the distribution on purpose, and are correct.)

## Repro

Removing the bootstrap from any of the eight is a one-line edit that leaves the script
working. But the pre-commit hook lints every **staged** file, so touching one surfaces
violations it already had and blocks the commit:

    git checkout HEAD -- tools/allgenres.py     # then delete its sys.path line
    git add tools/allgenres.py && git commit
    -> tools/allgenres.py:1: [M008] module has 112 statements (M008 cap 80)

Per file:

| file | blocks on |
|---|---|
| `allgenres.py` | M008 (112 statements) |
| `genresamples.py` | M008 (155) |
| `tessiture_chart.py` | M008 (113) |
| `repetition_cli.py` | M008 (83) |
| `humanise_midi.py` | A001 (MIDI message-type if/elif chain, line 58) |
| `_falsify_cs.py` | L001 (the `try/except AssertionError` that IS the falsification) |
| `lab_core.py` | L001 x5, L019 non-ASCII x10 |
| `subject_runner.py` | L001, L019 x3 |

All four M008 files were added in July 2026, i.e. after the 2026-06-29 cutoff, so M008
applies correctly — they were over the cap when written and only escaped because
changed-files mode never re-linted them. This is not a `gitdate` bug (verified:
`git log --follow --diff-filter=A` dates them 2026-07-04 .. 2026-07-21).

## Why it was left

The blocking violations are entirely unrelated to packaging. Fixing them means splitting
four CLI scripts under the 80-statement cap and reworking five `try/except` blocks and a
message-type dispatch — a real refactor with real behaviour risk, dragged into a commit
about the import root. Reverting the eight one-line edits kept that commit in scope. The
leftover inserts are harmless (they re-add a path the install already provides), so this
is untidiness, not breakage.

## Fix

Per file, smallest first: `humanise_midi.py` (one A001, arguably a false positive on a
heterogeneous `msg.type` chain), then the two L019 files (mechanical: em-dash -> `--`),
then the M008 splits. Each one unblocks deleting its bootstrap line.

Worth deciding first whether A001 should fire on a `msg.type` chain at all — it is
dispatch on an external protocol's tag, not a registry, and the same shape will recur
wherever MIDI is parsed.

## 2026-07-31 -- a NINTH file, and it was the opposite defect

This finding says eight scripts still CARRY a dead bootstrap. It misses that the same
refactor DELETED a bootstrap that was load-bearing, and that deletion is a live, silent
defect -- so the rule as stated ("the leftover inserts are harmless; this is untidiness,
not breakage") is not true of the tree as a whole.

`tools/lab/shadow_runner.py` had

```python
_SHADOW_ROOT: Path = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_SHADOW_ROOT / "src"))
```

removed by `8de42a03` along with the genuinely dead ones. **It is not the same kind of
line.** Every other bootstrap re-added a path the editable install already provides; this
one put a DIFFERENT tree in front of it.

`lab_core.run_compose` invokes the runner as `python <shadow>/tools/lab/shadow_runner.py`
with `cwd` at the shadow root. Running a script BY PATH makes `sys.path[0]` the script's own
directory (`<shadow>/tools/lab`), and cwd is not on `sys.path` at all -- so nothing puts
`<shadow>/src` there, and the install's `.pth` names the real checkout.

Demonstrated, with a synthetic shadow holding its own `src/driver.py`:

```
WITHOUT bootstrap: resolved: ...serenda-wt\drain\src\driver.py      <- the REAL checkout
WITH    bootstrap: resolved: ...Temp\shadow_xxx\src\driver.py        <- the shadow
```

The consequence is not a stray import: every loader derives its data path from its own file
location, so the real `data/` is read and the shadow's PATCHED `data/` -- the entire point of
the lab -- never is. The lab composes the same piece whatever the knobs say, and says nothing.

**Restored 2026-07-31**, with a comment naming the shadow contract, plus
`logger.info("engine: %s", driver.__file__)` in `main()` so a run records which tree
executed (D003). `tests/shadow_engine_test.py` (3 checks) pins it: the bootstrap makes the
shadow win, its ABSENCE makes this checkout win (the reject fixture, and the reason the line
is not optional), and the real file still carries it before the import.

### The rule this finding should state

Not "no bootstrap in `tools/`" but **"no bootstrap that re-adds THIS checkout's `src/`"**.
The two shadow entry points -- `shadow_runner.py` and `subject_runner.py` -- are the
sanctioned exception and now both carry a comment saying why. `tests/import_root_test.py`'s
docstring claim that no `tools/` script carries a `sys.path.insert` needs the same
qualification.

### Corrected counts, and what remains

Measured today, so the table above is stale in both directions: `allgenres.py` is 115
statements (not 112), `tessiture_chart.py` 114 (not 113), `lab_core.py` has L019 on 21 lines
(not 10). `subject_runner.py`'s row is CLEARED -- its L001 and three L019s went with #0212,
and its bootstrap is a keeper, not a deletion.

Still open, and genuinely just tidying: the seven remaining deletions, each gated behind its
own unrelated repair (four M008 splits, one A001 `msg.type` chain, one L001 in
`_falsify_cs.py` -- which is dead scratch nothing imports and is a DELETE candidate rather
than a repair, and `lab_core.py`'s L001 x5 + L019 x21).
