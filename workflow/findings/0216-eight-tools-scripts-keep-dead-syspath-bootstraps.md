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
