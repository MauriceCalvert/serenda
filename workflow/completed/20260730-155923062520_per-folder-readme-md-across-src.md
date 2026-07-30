## 2026-07-30 (15:59) — Per-folder _readme.md across src/

Scanned every folder under `src/` (ignoring `.`- and `_`-prefixed) and wrote a
`_readme.md` in each: 73 files.

Shape per file: a `# path` heading, a lead paragraph saying what the folder is
FOR, grouped bullets over its files, and an **Outputs** section stating what the
folder produces (DB tables, artefact files, or "none -- library").

Two deviations from a naive sweep:

- `src/grammar/verbs/` and `src/grammar/verbs/ritornello/` exist in the working
  tree but hold only stale `__pycache__` -- no source in `master` or `maurice`.
  Documented nothing; removed the husk dirs from the worktree.
- `src/publisher/_readme.md` already existed (the hand-written render/publish
  edge doc, incl. the manual `fx_sources` authoring step). Left untouched; its
  two sub-folders got new readmes.

`src/` itself was not given one -- the ask was folders UNDER src.

Docs only; no code touched, no tests run.
