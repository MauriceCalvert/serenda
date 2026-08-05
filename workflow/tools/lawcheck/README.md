# lawcheck — falsifiable enforcement of the Tier-1 laws (E007)

Cheap, fast, static checkers for the structural laws, run on the **staged diff** by the
pre-commit hook. Pre-existing violations never block a commit; any file you touch must
comply, and new files comply fully.

Each checker is a flat script module (no package `__init__`, sibling imports — the
workflow/tools convention) and is itself **≤80 SLOC (M008)**: the suite obeys the
laws it enforces.

## New-violations mode (`--new-only`, `baseline.py`)

That contract is about **violations**; until 2026-08-05 it was implemented by filtering
**files**, taking "you staged it" to mean "you own its violations". The proxy is false
twice, both measured:

- **On a merge.** `git diff --cached` compares the index against the *first* parent, so
  every file the other side changed reads as staged. One merge linted 27 incoming files
  and was blocked by two of the other parent's own violations.
- **On an ordinary commit into a non-compliant file.** A one-line docstring edit to a
  102-statement module was blocked by the 102 it neither caused nor changed.

`--new-only` lints the same paths at the commit's parents (`HEAD`, plus `MERGE_HEAD` while
merging) and subtracts. A violation is **new** when its count for a given
`(law, path, scope)` exceeds the baseline's — you added a second `try` — or its
**magnitude** does: an over-cap module going 82 → 83 statements is new, and the same module
going 82 → 81 is not, so "don't make it worse" holds without an improvement being blocked.
Where the parents disagree, the baseline is the max: a violation in *either* parent is
pre-existing, because the merger authored neither.

Without the flag nothing is subtracted, so a direct run still answers "what does this file
break, in total" — the question you ask when fixing a file rather than committing one.

**Known gap, not fixed here:** the hook lints the working tree, not the index, so a staged
fix left dirty in the working tree is judged on the wrong bytes. That is a second contract.

## Cheap tier (built)

| Law | Module | Mechanism | Rejects |
|-----|--------|-----------|---------|
| L001 no unjustified try | `check_no_try.py` | AST | `try`/`except`/`finally` without a trailing `# lawcheck: L001 <reason>` on its own `try:` line (an empty reason is still a rejection) |
| L016 no print in library | `check_no_print.py` | AST | `print()` outside the `__main__` guard and without `file=` |
| L019 ASCII only | `check_ascii_only.py` | byte scan | any code point > 0x7F |
| L022 frozen dataclasses | `check_frozen_dataclass.py` | AST | `@dataclass` not `frozen=True` and not `# L022-exempt` |

Driver: `lawcheck_run.py <file.py> ...` (exit 1 on any violation).
Falsifiable fixtures: `lawcheck_test.py` (each checker ships a reject + a pass case).

## Run

    python workflow/tools/lawcheck/lawcheck_run.py src/path/to/file.py
    runtests.cmd            # runs lawcheck_test.py among the suite

## Install the hook

PowerShell, from anywhere in the repo — this is a Windows project and `cp` does not exist:

    Copy-Item workflow\tools\lawcheck\pre-commit.sample (Join-Path (git rev-parse --git-common-dir) 'hooks\pre-commit')

`--git-common-dir` rather than `.git\hooks` is load-bearing: inside a **worktree** `.git` is
a file, not a directory, so `.git\hooks` does not exist there at all. Hooks live in the
common git dir, which also means the installed hook is **shared** by the main checkout and
every worktree — installing or editing it changes all of them at once, so do it when no
other session is mid-commit.

No `chmod`: git runs hooks through its bundled `sh` whatever the exec bit says, and NTFS has
none to set. Under Git Bash the same install is

    cp workflow/tools/lawcheck/pre-commit.sample "$(git rev-parse --git-common-dir)/hooks/pre-commit"

## Next tiers (designed, not yet built)

- High-value moderate: **A009** import-direction (executor must not import planner),
  **M008** SLOC (new files), **M006** filenames (new), **L018** init+registry,
  **A001** if-chains.
- Scoped/lenient: **L020** keyword-args (changed-files only), **L002** magic numbers
  (warning; noisy), **M007** YAML ~200-line soft cap.
- Review-gate (not lint): **D008** anti-patterns (semantic intent).
