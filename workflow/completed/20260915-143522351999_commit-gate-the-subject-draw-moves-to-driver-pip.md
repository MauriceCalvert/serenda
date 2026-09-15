## 2026-09-15 (14:35) — Commit gate: the subject draw moves to driver_pipeline; lawcheck hook filed as #0369

The first commit of the subject-naming change was refused by the pre-commit hook: M008 on
src/driver.py (module 77 -> 84 statements, compose 33 -> 37). My direct lawcheck run had passed.

Root: git exports GIT_DIR to hooks, and under it gitdate cannot resolve the file (`git -C <dir>
log -- <abs path>` sees the -C dir as the work-tree top), so is_new() is True for every committed
module. The hook therefore caps grandfathered modules, which a direct run exempts. Reproduced with
GIT_DIR set, output verbatim the hook's. Filed #0369 (separate problem, its own session).

Fix, independent of the hook's reason: the draw-and-name step is `_draw_pair` in driver_pipeline.py
(generate_pair + the `L1 Subject` line; a weave substitute re-draw appends
`(weave substitute, draw_offset k)`). driver.py back to module 78 / compose 33; driver_pipeline 60.
tracer.md updated to the new substitute line.

Verified: hook-env lawcheck --new-only clean on every touched file; validate OK (362); 16 tests on
the compose path pass; duetto G seed 1 recomposed: trace and .brief name prize_C_10_04, 0 errors,
.note byte-identical to the first confirming compose.
