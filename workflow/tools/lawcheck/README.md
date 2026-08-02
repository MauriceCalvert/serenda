# lawcheck — falsifiable enforcement of the Tier-1 laws (E007)

Cheap, fast, static checkers for the structural laws, run on the **staged diff**
(changed-files mode) by the pre-commit hook. Pre-existing violations never block a
commit; any file you touch must comply, and new files comply fully.

Each checker is a flat script module (no package `__init__`, sibling imports — the
workflow/tools convention) and is itself **≤80 SLOC (M008)**: the suite obeys the
laws it enforces.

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

    cp workflow/tools/lawcheck/pre-commit.sample .git/hooks/pre-commit
    chmod +x .git/hooks/pre-commit

## Next tiers (designed, not yet built)

- High-value moderate: **A009** import-direction (executor must not import planner),
  **M008** SLOC (new files), **M006** filenames (new), **L018** init+registry,
  **A001** if-chains.
- Scoped/lenient: **L020** keyword-args (changed-files only), **L002** magic numbers
  (warning; noisy), **M007** YAML ~200-line soft cap.
- Review-gate (not lint): **D008** anti-patterns (semantic intent).
