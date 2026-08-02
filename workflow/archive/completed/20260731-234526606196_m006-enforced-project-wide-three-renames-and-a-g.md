## 2026-07-31 (23:45) — M006 enforced project-wide: three renames and a git-tracked sweep

M006 says 'unique across the entire project' and was only ever checked under src/, so a
collision involving tools/, tests/ or workflow/ could not be seen -- which is how #0197
went green while a third member of the same colliding group sat outside the walk. The
pre-commit hook lints only STAGED files, so two files never staged together were
evaluated by nothing at all.

Two corrections to the finding fell out of re-measuring it.

The violating set had SHRUNK to 5 violations / 2 basenames (not 7 / 3): the import-root
collapse renamed analysis/interpret/theme.py, so tools/callgraph/theme.py is now the sole
holder and renaming it would be churn with no law behind it.

And the finding's own repro over-reports by an order of magnitude. It walks the
filesystem excluding only .git/__pycache__/.pytest_cache, but output/lab/_shadow/ holds
full COPIES of the tree, so every basename in it duplicates itself: 3,257 files walked
against 1,329 tracked, 900 'colliding' basenames against 14. The sweep is now founded on
git ls-files, which is the definition of project source and cannot drift as a hand-kept
exclusion list can.

Three renames: callgraph build/model take a callgraph_ prefix as prescribed; the third is
src/annotation/build.py -> annotation_build.py rather than the prescribed
composition_guide/build.py, because that file carries a pre-existing M008 (117 statements)
and renaming it would drag a 117-statement script split into a commit about a basename --
the exact trap #0216 names as a class. src/annotation/build.py is lawcheck-clean, has three
references, and matches the annotation_render.py convention its own package already uses.
src/annotation/model.py stays put: it now holds its basename uniquely and #0197 already
ruled it the wrong one to move. git mv throughout, and gitdate follows renames, so nothing
was restamped.

The guard is widened and the widening is falsifiable: against the old src/-only walk the
governed set's top-level dirs are exactly ['src'], so the new fixture fails. It asserts on
the TOP-LEVEL dir, not any path component -- src/ contains a corpus/tools/, so the naive
check passes on the old basis and proves nothing. Caught by running it, not assuming it.

0 M006 violations project-wide. 51 lawcheck + 7 callgraph + 56 annotation/engrave checks green.
