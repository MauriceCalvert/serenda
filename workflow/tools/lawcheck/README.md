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
`--new-only` takes repo-relative paths and must run from the repository (or worktree) root.

**Known gaps, not fixed here:**

- The hook lints the working tree, not the index, so a staged fix left dirty in the working
  tree is judged on the wrong bytes. That is a second contract.
- The not-retroactive laws (M008, M006) ask `gitdate.is_new` whether a module predates their
  cutoff. A module absent from HEAD is new (#0279), but where provenance is genuinely unknown —
  no resolvable HEAD, or a path in HEAD that a shallow clone left dateless — it fails open and
  the caps are silent. Measure a new or edited module's statement count directly.

The answer does not depend on where lawcheck runs. Every git call goes through `gitrun.py`, which
clears the repository-local variables git exports to hooks (the set `git rev-parse
--local-env-vars` names, as githooks(5) prescribes). Until #0369 a worktree's pre-commit hook
inherited `GIT_DIR`, `git -C <file dir>` then took the file's directory for the work-tree top,
and every committed module read as new — the hook enforced the caps on grandfathered modules a
direct run correctly exempted.

## The checkers (all wired)

`lawcheck_run.py`'s `_CHECKERS` tuple is the authority on what runs;
`lawcheck_test.check_every_per_file_checker_is_wired` fails if a checker module exists but is
not in it. Every checker ships a reject and a pass fixture in `lawcheck_test.py`.

| Law | Module | Mechanism | Rejects |
|-----|--------|-----------|---------|
| L001 no unjustified try | `check_no_try.py` | AST | `try` without a trailing `# lawcheck: L001 <reason>` on its own `try:` line (an empty reason is still a rejection) |
| L016 no print in library | `check_no_print.py` | AST | `print()` outside the `__main__` guard and without `file=` (`tools/` is exempt) |
| L019 ASCII only | `check_ascii_only.py` | byte scan | any code point > 0x7F |
| L022 frozen dataclasses | `check_frozen_dataclass.py` | AST | `@dataclass` not `frozen=True` and not `# L022-exempt` |
| A001 no if-chains | `check_a001.py` | AST | an if/elif chain shaped like registry dispatch (3+ `elif`s, or 2+ all testing equality on one variable) |
| A009 layering | `check_a009.py` | imports | a forbidden import direction between engine layers (e.g. the executor or checker importing the planner) — see the module docstring for both rules |
| A010 no CLI in src | `check_a010.py` | AST | an `if __name__ == "__main__":` guard under `src/` (the entry point belongs in `tools/`) |
| L018 empty `__init__` | `check_l018.py` | AST | a real body statement in an `__init__.py` |
| L025 no inferred octave | `check_l025.py` | AST | a function that derives an octave count from a distance and shifts pitches by it |
| L028 unit arithmetic | `check_l028.py` + `r1_units.py`, `r1_positions.py`, `r1_rules.py` | AST + `data/lawcheck/r1_units.yaml` | arithmetic across disjoint musical units (R1) |
| L029 draw, don't hardcode | `check_l029.py` | AST | a literal that encodes a musical decision the planner should draw |
| L030 no degrade-and-continue | `check_l030.py` | AST | `hard_constraints=False` |
| M008 size caps | `check_m008.py` | tokenize | a module over 80 or a function over 30 logical statements (new modules only) |
| M009 no genre-named module | `check_m009.py` | filename | a module whose name carries a genre's name |
| M006 unique basenames | `check_m006.py` (cross-file, run once over the governed set) | filenames | a post-2026-06-29 basename that collides with another |

Shared helpers: `mainguard.py` (one definition of a CLI guard, read by L016 and A010),
`pathroot.py` (which top-level tree a path belongs to), `gitdate.py` (the new-module cutoff),
`baseline.py` (`--new-only`), `gitrun.py` (the one seam for every git call: repository found by
`-C` discovery, never by a hook's inherited environment — #0369), `violation.py`.

## Run

    python workflow/tools/lawcheck/lawcheck_run.py src/path/to/file.py
    python workflow/tools/lawcheck/lawcheck_run.py --new-only src/path/to/file.py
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

## Not mechanised

- Scoped/lenient, no checker yet: **L020** keyword-args (changed-files only), **L002** magic
  numbers (warning; noisy), **M007** YAML ~200-line soft cap.
- Review-gate (not lint): **D008** anti-patterns (semantic intent).
