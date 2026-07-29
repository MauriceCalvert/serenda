---
id: 0212
slug: lab-subject-runner-dead-imports
severity: medium
disposition: open
scope: tools/lab
rules: [L001, L019]
blocked_by: []
---

# `tools/lab/subject_runner.py` imports two modules that no longer exist

## Repro

```bash
python -c "import sys; sys.path[:0]=['src','tools/lab']; import subject_runner"
```

```
ModuleNotFoundError: No module named 'subject_generator.harmony'
```

and once that line is repointed, the next one fails the same way:

```
ModuleNotFoundError: No module named 'subject_generator.metre'
```

`tools/lab/subject_runner.py:33-39` reads:

```python
from subject_generator.harmony import (  # noqa: E402
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)
from subject_generator.metre import bar_length  # noqa: E402
```

Neither `subject_generator/harmony.py` nor `subject_generator/metre.py` exists. The module is
imported at lab start-up, so the lab's subject runner is dead at runtime, not merely degraded.

## Why nothing caught it

`tools/lab/` holds three `*_test.py` files and `runtests.cmd` runs neither them nor any other
importer of this module -- the driver covers `tests/` and `gestures/tests/` only, 2 of the 8
locations that hold tests. `tests/lab_core_test.py` does run, but it exercises the manifest
builder, not `subject_runner`, so the dead import is never reached.

The same rot in `rtsf/chromatic/` was fixed alongside the import-root refactor (four dead
symbols, plus a `FigurationSpec` that had gained a required field); `rtsf` had to be repaired
because it moves into `src/`. `tools/lab/` stays where it is, so its copy of the rot was left
alone rather than fixed as a drive-by.

## The trap that makes this more than a two-line fix

`subject_runner.py` is post-cutoff and carries pre-existing violations, so the pre-commit hook
rejects **any** edit to it until they are cleared:

```
tools/lab/subject_runner.py:160: [L001] try/except forbidden (L001)
tools/lab/subject_runner.py:45:  [L019] non-ASCII (L019)
tools/lab/subject_runner.py:159: [L019] non-ASCII (L019)
tools/lab/subject_runner.py:184: [L019] non-ASCII (L019)
```

This is one instance of a pattern worth naming as a class. Five files are currently
untouchable -- a one-line edit to any of them is gated behind an unrelated repair:

| file | blocks on | why it came up |
|---|---|---|
| `tools/lab/subject_runner.py` | L001 x1, L019 x3 | the dead imports above |
| `tools/allgenres.py` | M008 (115 SLOC, cap 80) | an import rename |
| `tests/publisher_test.py` | M008 (112 SLOC, cap 80) | an import rename |
| `gestures/run_mini.py` | L016 x6 (`print` in `main()`, not in the `__main__` guard) | a corpus-path move |
| `tools/bach_ruler.py` | L016 (same shape: `print` outside the guard) | a ONE-WORD docstring fix |

"Any file you touch must comply" is the right rule for code under active development, but on a
file nobody has touched since a law was introduced it converts a trivial correction into a
multi-law cleanup -- which is precisely the incentive that leaves the rot in place. All five
were found by attempting exactly such a trivial correction and backing it out -- the last of
them for a single stale WORD in a help string, which is about as small as an edit gets.

The common shape is worth naming: four of the five block on L016 `print()` calls that sit in a
CLI's `main()` rather than inside the `if __name__ == "__main__":` guard that check_no_print
exempts. An entry point's `main()` IS the entry point, so that exemption arguably has a gap --
worth a separate ruling, since widening it would unblock most of this table at a stroke.

`gestures/run_mini.py` additionally now points at a corpus directory that no longer exists
(`_HERE/corpus`, after the DBs moved to `<repo>/corpus/`). It is referenced by nothing but its
own docstring -- no test, no driver, no other module -- so it is orphaned dev scratch from the
same era as `gestures/research/prove_*.py`. Either repair it with its L016s or delete it; it
should not be left half-live. Its `print()`s are a CLI's output sitting in `main()` rather than
inside the `if __name__ == "__main__":` guard that L016 exempts, which may itself be a gap in
`check_no_print` worth a separate ruling: an entry point's `main()` is still an entry point.

## Fix

Repoint the imports, then clear the four blocking violations in the same commit:

| symbol | new home |
|---|---|
| `MAJOR_SCALE_ST`, `MINOR_SCALE_ST`, `diatonic_pos_to_midi`, `parse_key` | `theory.harmony` (re-exported from `theory.harmony_scale`) |
| `bar_length` | `theory.metre` |

`theory.harmony` is the spelling `src/` itself uses (`src/planner/harmonic_planner_resolve.py:20`).
Note `subject_generator.subject_scorer_onsets` also defines a `bar_length`; `theory.metre` is the
shared one and the right target.

Add `tools/lab/` to the test driver in the same change, or the repair is unverified for the same
reason the breakage was unnoticed.
