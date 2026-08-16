## 2026-08-16 (08:21) — vector_resolver split at the matrix seam (M008)

Forced by the commit gate, not chosen. `src/brief/vector_resolver.py` was ALREADY at 93
logical statements against M008's cap of 80 -- grandfathered by the lawcheck baseline,
which records magnitude and only fires when a change exceeds it. The #0306 route A work
added one statement, crossed 93, and the hook refused the commit. Correctly: the cure for
a module 13 over is at source.

The module held two ideas and the seam is exactly where #0306's work landed -- what the
MATRIX says versus what a given BRIEF resolves to against it. `Legality`, `load_legality`
and `_validate_matrix` moved to `src/brief/legality_matrix.py`; `vector_resolver.py` keeps
`ResolvedVectors`, `_load_preset`, `resolve_vectors` and `_resolve_idiom`. 47 statements
each. The evenness is evidence the seam was real rather than a convenience cut at whatever
line number brought the count under.

`tools/genresamples.py`, `tools/genresamples_combo.py` and the new test import from the new
home rather than through a re-export left behind in the old one -- L002 wants one home per
idea, and a re-export is two.

Pure code movement, and confirmed as such: the same compose gives 45 bars / 833 notes /
8 errors with identical smooth/stepw/mean_iv/harm_q/key_corr, and `valid_combos` collapses
device_schedule from six combos to two with `idiom=None` through the empty-roster branch it
already had. `src/brief/_readme.md` gains the new module with the distinction spelled out,
so the next reader does not have to infer which half to reach for.

Worth knowing for anyone else near this code: the lawcheck baseline means a module can sit
far over an M008 cap indefinitely and only bite the next session to touch it. `vector_resolver`
was 13 over. Others will be too.
