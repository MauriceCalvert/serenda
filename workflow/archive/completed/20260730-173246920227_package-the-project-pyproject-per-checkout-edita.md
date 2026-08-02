## 2026-07-30 (17:32) — Package the project: pyproject + per-checkout editable install, A010, CLIs to tools/

The repo had no packaging at all and no virtualenv. The import root was therefore
restated in three dialects that could drift apart -- `pythonpath = src` in pytest.ini,
`set PYTHONPATH=.` in build_canonical.cmd, and ~20 hand-rolled `sys.path.insert` lines at
the top of tools/ scripts. All three were workarounds for a missing package definition.

**pyproject.toml** is now the one declaration (setuptools, `package-dir = {"" = "src"}`,
`py-modules` for the 18 loose top-level modules). Because package-dir maps exactly one
root, setuptools' editable install is a static `.pth` pointing at that checkout's `src/` --
new files are picked up with no reinstall and there is no generated file map to go stale.

The install is **per checkout, never global**: it binds one interpreter to one source tree,
so a global one would make every serenda-wt/<topic> worktree silently import the MAIN
checkout's engine. `wt.cmd` now provisions a worktree's `.venv` (`--system-site-packages`
so the existing dependencies are inherited and nothing downloads;
`--no-build-isolation` so it works offline), and the new `setup.cmd` does the same for the
main checkout. runtests.cmd and build_canonical.cmd use that interpreter and refuse to run
without it.

Every `sys.path` bootstrap that reached `src/` is gone (26 lines + 11 dead anchors);
`publisher/_paths.py` keeps its real job (the canonical cross-worktree publish/ dir) and
loses its import side effect. The inserts that remain are the legitimate ones: tests
reaching a flat tools dir, which stays outside the distribution on purpose.

**Law A010** -- no `__main__` guard under src/ -- with `check_a010.py`, six fixtures
including a reject, and the guard predicate hoisted to `mainguard.py` so L016 and A010
cannot disagree about what a CLI entry is. A010 now reports 0 violations across src/.

22 pure CLIs moved into mirrored `tools/{analysis,corpus,chromatic,exordium,
subject_generator,samples}/`; 23 library-with-a-CLI modules split, the argv half becoming a
`tools/.../*_cli.py` that imports the callable. Ten moved scripts anchored data paths off
their own `__file__`; those now derive from the imported package, which is both correct
under the install and independent of layout. `import_root_test.py` was rewritten to clear
PYTHONPATH rather than set it (it previously proved only that the env var worked), and
gained `check_engine_resolves_to_this_checkout` -- the guard against the cross-checkout
import this design exists to prevent.

Fixed in passing: two dead imports that had never run (`analysis.decoration.schema`, which
is `decoration_schema`; and `corpus.tools.build_samples`'s CLI test import), the
`print(..., file=sys.stdout)` L016 dodges that only existed because the CLIs sat in library
modules, and subject_stats' two `try/except ImportError` blocks whose modules both exist.
Deleted `src/corpus/run_mini.py`: it imported `corpus.pipeline.emit.write_candidates`,
absent from the repo, so it had been unrunnable.

NOT addressed, deliberately: `validation/spike.py` imports `src.entry_renderer`, a module
that has not existed since the import-root collapse. It is dead and lives in a docs
directory; moving broken code into tools/ would be worse than leaving it. Worth a finding.

Also found, NOT caused here and NOT fixed: 16 tests fail identically on HEAD --
tests/reaper_render_test.py asserts a `ReaperHost.render_figure` attribute that exists
nowhere in the source, and tests/lab_core_test.py + tests/lab_manual_help_test.py (stale
duplicates of the tools/lab/ suites, which pass 21/21 from their own cwd) fail on YAML
lookups. Proven pre-existing by A/B against HEAD's lab_core.py: 16 failed either way.
