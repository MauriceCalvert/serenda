@echo off
REM Serenda checkout setup -- run ONCE per checkout, before anything else.
REM
REM Creates this checkout's own .venv and editable-installs the project into it, which
REM is what makes `import analysis.run` (and every other engine import) resolve. wt.cmd
REM does the same for a new worktree, so this is for the MAIN checkout and for any
REM worktree made before this became automatic.
REM
REM Per-checkout, NEVER global: an editable install binds one interpreter to one source
REM tree, so a global one would make every serenda-wt/<topic> worktree silently import
REM the main checkout's engine. See pyproject.toml.
REM
REM Cheap by construction: --system-site-packages inherits the already-installed
REM dependencies, so nothing downloads. Path is anchored to this file's location.
python "%~dp0workflow\tools\venv_setup.py" %*
