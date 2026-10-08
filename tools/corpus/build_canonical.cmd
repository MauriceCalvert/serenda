@echo off
REM Canonical-corpus build chain (canonical_entity_model.md + canonical_corpus_spec.md).
REM Run from the MAIN CHECKOUT -- the DB it writes, corpus\canonical.db, is gitignored and
REM main-checkout only (a worktree may rehearse a build into its OWN corpus\ folder):
REM   tools\corpus\build_canonical.cmd [E:\Music\midi\Bach]
REM
REM TWO SOURCE ROOTS (violin_prelude.md S5.4, operator ruling 2026-09-23). The argument is the
REM PLAYED roster; the COMMITTED root is this checkout's own corpus\sources\bach, tracked in
REM git, and it is the source of truth for BWV 1001-1012: source_exclusions.yaml retires the
REM played copies of those works (superseded_by_committed) and certify invariant 19 holds the
REM corpus to the committed _manifest.yaml. A committed file is stored in tFile.path as
REM <repo>/corpus/sources/bach/<name> and resolved against the RUNNING checkout, so a DB built
REM in a worktree is current in the main checkout when the committed bytes agree. The build
REM refuses a --committed folder that is not this checkout's own.
REM
REM SMART AND IDEMPOTENT (operator ruling 2026-08-04): run it ANY time. The driver reads
REM the DB's own derivation stamps and redoes only the stale suffix -- nothing when the
REM corpus is current, interpret alone (about 13 min) for a Tier-2 code change, decorate +
REM interpret for a Tier-1-decoration change, and a from-scratch rebuild (deleting the
REM file first) only when Tier 1 itself is stale or the file is not a canonical corpus.
REM A -journal/-wal sidecar refuses outright: another session mid-write, or a crashed
REM writer -- you adjudicate, the driver never guesses. The stamps record CODE versions;
REM since #0473 the build ALSO records what that code READ, so an INPUT change now plans
REM REBUILD and names what moved: a source added, removed, renamed or changed in place, or
REM an edit to bach_catalogue.yaml, to any canonical rule YAML or to the committed
REM _manifest.yaml, or a committed file re-written. You no longer delete the
REM DB by hand for those -- the driver's REBUILD branch does it. A corpus built before the
REM input fingerprint existed cannot say what it read, so the FIRST run after that landed
REM plans REBUILD once, by design.
REM Certify is the MANDATORY final gate and runs after EVERY convergence, no-op
REM included -- never omit it, never trust a DB whose certify step did not run green.
REM
REM The phase list changed with E17. Load, identify and segment were three passes over a
REM growing database; the entity chain (tNote -> tActuator -> tMovement -> tFile ->
REM tWork, with tFile.work NOT NULL) makes that unexecutable, because a note cannot be
REM stored until its file has been identified and segmented. canonical_build.py now runs
REM that merged pass, then quantise, quality, select and the views, in one invocation.
REM
REM Phases 8 (decorate) and 9 (interpret) ARE in the chain, and certify covers them --
REM invariant 13 for the decoration layer, 14 for Tier 2, 11 for field discipline across
REM both. That order was the point: the gate landed first, the chain admitted them second,
REM because a layer in the build with no invariant over it is millions of rows nothing has
REM read. Both remain separately invocable (canonical_decorate / canonical_interpret), so
REM a Tier-2 change still costs one pass rather than a re-import.
REM
REM No PYTHONPATH and no pushd here: the engine imports resolve from this checkout's
REM editable install (pyproject.toml). That is also why the checkout's OWN interpreter is
REM used rather than whatever `python` is on PATH -- a different one would build against
REM a different checkout's source. setup.cmd creates it.
setlocal
set PYTHONUTF8=1
set SOURCES=%1
if "%SOURCES%"=="" set SOURCES=E:\Music\midi\Bach
REM The DCML score root (dcml_programme.md S1): expert-annotated scores transcribed to MIDI by
REM tools\corpus\dcml_to_midi.py --out d:\downloads\serenda\sources\dcml. External, like the
REM played roster (CC BY-NC-SA 4.0); selection prefers its files (operator ruling R1).
set DCML=%2
if "%DCML%"=="" set DCML=d:\downloads\serenda\sources\dcml\canonical
set ROOT=%~dp0..\..
set DB=%ROOT%\corpus\canonical.db
set PY=%ROOT%\.venv\Scripts\python.exe
set COMMITTED=%ROOT%\corpus\sources\bach
set RULES=%ROOT%\src\corpus\tools\canonical\source_exclusions.yaml
REM Certify invariant 15 reads the SAME catalogue the load pass did: its fourth check
REM compares a file's marker windows against the movement count the catalogue attests.
set CATALOGUE=%ROOT%\docs\Tier6_Reference\bach_catalogue.yaml

if not exist "%PY%" (
    echo FATAL: no venv in this checkout -- "%PY%" does not exist.
    echo Run setup.cmd once to create it, then re-run this.
    exit /b 1
)

echo === converge: redo only the stale suffix of load..quantise..select..decorate..interpret ===
"%PY%" "%~dp0canonical_build.py" --sources "%SOURCES%" --committed "%COMMITTED%" --dcml "%DCML%" --db "%DB%"
if errorlevel 1 goto :failed

echo === certify (MANDATORY gate -- runs LAST, read-only) ===
"%PY%" "%~dp0canonical_certify_cli.py" --db "%DB%" --sources "%SOURCES%" --committed "%COMMITTED%" --dcml "%DCML%" --exclusions "%RULES%" --catalogue "%CATALOGUE%"
if errorlevel 1 goto :failed

echo BUILD GREEN: %DB%
exit /b 0

:failed
echo *** BUILD FAILED -- the target must not be trusted. Fix the fault and re-run this
echo *** command; if the fault is a half-written corpus, delete %DB% and its sidecars
echo *** first and this command rebuilds it from scratch.
exit /b 1
