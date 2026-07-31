---
id: 0216
slug: eight-tools-scripts-keep-dead-syspath-bootstraps
severity: low
disposition: implemented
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

## Resolution (2026-08-01)

Six of the seven bootstraps are gone (eight insert LINES: `allgenres.py` carried two).
`lab_core.py` keeps its one, deliberately -- see "what is NOT done" below.

**Deleted, each behind its own repair.**

| file | repair | result |
|---|---|---|
| `tools/lab/_falsify_cs.py` | none -- FILE DELETED | nothing imports it (grep: only archived #0032 and the archived completed log mention it); its single L001 IS the falsification, so it cannot comply without ceasing to be what it is |
| `tools/humanise_midi.py` | A001: the five-branch `msg.type` chain became a module-level `_HEADER_FIELDS` rule table (`msg.type -> (_Header field, payload reader)`) plus `_absorb_header` / `_is_note_off`; the per-track walk moved into `_scan_track` | output proven BYTE-IDENTICAL on `bwv0772.mid` against the pre-change file |
| `tools/repetition_cli.py` | M008 84 -> 35: the two format readers split to a new `tools/repetition_load.py` (49) | `check_file` / `warn_repetition`, the names `tests/repetition_test.py`, `prelude_audition.py` and `fortspinnung_audition.py` import, stayed put |
| `tools/tessiture_chart.py` | M008 114 -> 47: the drawing split to a new `tools/tessiture_svg.py` (72); `build_svg` further divided into `_header_svg` / `_axis_svg` | fresh SVG proven byte-identical to the pre-split renderer's |
| `tools/allgenres.py` | M008 115 -> 53: the survey engine (task, outcome, worker, pool, prune) split to a new `tools/allgenres_survey.py` (62) | one real genre composed through the pool end to end |
| `tools/genresamples.py` | M008 157 -> 63: enumeration + partition to `tools/genresamples_combo.py` (49), worker + pool to `tools/genresamples_pool.py` (48) | `--dry-run` summary byte-identical but for the output path; one combo composed through the pool |

The splits are on the seam the CLI already had -- "decide what to do" vs "do it" vs "report
it" -- never a cut at statement 80. The new modules are flat siblings (`import
repetition_load`), which resolves because a script's own directory is `sys.path[0]`; that
is not a bootstrap. Moving the pool workers out of `__main__` also makes them picklable by
a real module name rather than `__mp_main__`, which is strictly safer under spawn.

**What the finding got wrong.**

* The counts were stale in both directions, as its own addendum says; measured today they
  were 115 / 157 / 114 / 84, and `lab_core.py` had L019 on 21 lines.
* `allgenres.py` carried **two** inserts, not one. The second, `sys.path.insert(0, _ROOT)`,
  was commented "so `import publisher` (the FLAC render edge) resolves" -- stale since the
  root collapse: `publisher` lives at `src/publisher/` and resolves from the install
  (`import_root_test._RESOLVE` already asserts `publisher.naming`).
* `_falsify_cs.py`'s insert was `sys.path.insert(0, "src")` -- a *relative* path, so it only
  ever did anything when run from the repo root. Dead twice over.
* The finding's premise "removing the bootstrap leaves the script working" held for all six,
  but the fix cost is not one line: `humanise_midi.py` needed a dispatch table and the other
  four needed five new modules between them.
* M008 is gated on git ADD-date, not edit date, so it is grandfathering that decides, not
  the change. Verified: `humanise_midi.py` 2026-06-17 and `lab_core.py` 2026-06-11 are both
  before the 2026-06-29 cutoff and exempt; the four split files (2026-07-04 .. 2026-07-21)
  are not. The finding's dating claim was correct.

  Consequence worth stating plainly: making `humanise_midi.py` A001-clean GREW it from 71 to
  83 logical statements (the rule table, the two helpers, the `_scan_track` extraction that
  took `_read_midi` from 37 to 15). Lawcheck passes because the file is grandfathered, not
  because it is under the cap; forcing `SERENDA_LAWCHECK_NEW` reports `module has 83
  statements`. Not split further: the seam exists (a `humanise_midi_read.py` mirroring
  `repetition_load.py`) but the cap does not apply and a sixth new module for three
  statements is ceremony. Recorded here so the next reader does not think it slipped past.

**What is NOT done, and why.** `tools/lab/lab_core.py` keeps its insert (line 818, inside
`rehumanise_wav`, guarded by `if src_dir not in sys.path`). It is dead by the stated rule --
it re-adds THIS checkout's `src/` -- but the file cannot be staged clean:

1. `build_shadow` L548 and `drop_shadow` L572 -- `try: shutil.rmtree(...) except OSError:
   pass`. Removable: `shutil.rmtree(..., ignore_errors=True)` is the same best-effort intent.
2. `compose_batch` L721 and `audition_batch` L903 -- `try: ... finally: drop_shadow(...)`.
   Removable: a context-manager class gives the same cleanup guarantee via the language,
   with no `try` of our own.
3. `audition_batch` L921 -- `try: subprocess.run(..., timeout=...) except TimeoutExpired:`,
   which turns a knob-exploded search space into a per-seed timeout record instead of a 500.
   **Not removable.** `subprocess` has no non-raising timeout: `run`, `wait` and
   `communicate` all raise. A `Popen` + poll loop would avoid the `try` but must drain the
   child's pipes concurrently or deadlock on a full stderr buffer -- a real rewrite of a lab
   path that cannot be exercised without a full shadow compose, to delete one dead line.

Fixing only 1 and 2 (and the 21 L019s) would still leave one L001, so the file would still
fail the staged-file lint and the bootstrap still could not go. Left whole rather than
churned. Its entry is recorded in `_KNOWN_DEAD_BOOTSTRAPS` in `tests/import_root_test.py`.

**The rule, now enforced.** `tests/import_root_test.py`'s docstring claimed no `tools/`
script carries a `sys.path.insert`; it now states the real rule (no bootstrap that re-adds
THIS checkout's `src/`) and names the two shadow entry points as the sanctioned exception.
Two new checks back it:

* `check_only_the_sanctioned_bootstraps_survive` -- both directions. The shadow entry points
  MUST bootstrap (the #0216 "ninth file" defect), and nothing outside them plus
  `_KNOWN_DEAD_BOOTSTRAPS` may.
* `check_the_bootstrap_scan_sees_a_stray_insert` -- the E007 fixture for the scan itself.

**Reject-fixture proof** (E007: replayed against the pre-fix state, not asserted).
`git archive HEAD tools` into a temp root, then `_scripts_with_bootstrap` over it returns

    ['tools/allgenres.py', 'tools/genresamples.py', 'tools/humanise_midi.py',
     'tools/lab/_falsify_cs.py', 'tools/lab/lab_core.py', 'tools/lab/shadow_runner.py',
     'tools/lab/subject_runner.py', 'tools/repetition_cli.py', 'tools/tessiture_chart.py']

whose `stray` set is the exact six files this change fixed -- so the check FAILS on the
pre-fix tree and passes on the fixed one. The other direction: deleting the
`sys.path.insert` line from the temp tree's `shadow_runner.py` makes `missing ==
['tools/lab/shadow_runner.py']`, so the check also fails on the regression the addendum
documents. For the scan fixture, a scan that reads no files returns `set()` and a scan
without the `*_test.py` exemption returns `{stray.py, flat_test.py}`; both differ from the
fixture's expected `{'tools/lab/stray.py'}` and fail it.

**Noted in passing, not fixed** (outside this change's file set): the committed
`docs/Tier6_Reference/baroque_tessiture.svg` is STALE. `tessiture_chart.py --check` exits 1
both before and after the split -- the natural horn's top note moved D6/86 -> F5/77 in the
YAML and the chart was never regenerated. Pre-existing, and the split is proven not to have
caused it (pre-split and post-split renders are byte-identical to each other).
