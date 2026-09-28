## 2026-09-28 (21:40) — LinesOfCode: exclude data/counterpoint and data/mined; name the interpreter when radon is missing

tools/LinesOfCode.py excludes data/counterpoint (the DCP subject library, 671 YAML) and data/mined (179 mined YAML) by ROOT-RELATIVE path, not by name -- src/counterpoint is engine code and still counts (75 files, 3954 SLOC). Measured on this tree: YAML 1084 files / 600136 LOC -> 234 / 15357; every other row unchanged.

Exclusion now reads the path relative to the root, so an ancestor directory named like an excluded one (build, docs) can no longer exclude the whole tree.

The missing-radon message named the fix wrongly: the operator ran a bare python (system 3.14) and was told to install radon into the venv, where it already was. It now names sys.executable and says to run with the checkout's venv first. radon is declared in pyproject's dev extras. Worktree venvs (--system-site-packages, --no-deps) still lack it; the tool runs from the main checkout.
