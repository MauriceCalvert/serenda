@echo off
REM Canonical-corpus build chain (canonical_entity_model.md + canonical_corpus_spec.md).
REM Run from the MAIN CHECKOUT (corpus DBs are gitignored, main-checkout only):
REM   tools\corpus\build_canonical.cmd [E:\Music\midi\Bach]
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
REM an edit to bach_catalogue.yaml or to any canonical rule YAML. You no longer delete the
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
set ROOT=%~dp0..\..
set DB=%ROOT%\corpus\canonical.db
set PY=%ROOT%\.venv\Scripts\python.exe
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
"%PY%" "%~dp0canonical_build.py" --sources "%SOURCES%" --db "%DB%"
if errorlevel 1 goto :failed

echo === certify (MANDATORY gate -- runs LAST, read-only) ===
"%PY%" "%~dp0canonical_certify_cli.py" --db "%DB%" --sources "%SOURCES%" --exclusions "%RULES%" --catalogue "%CATALOGUE%"
if errorlevel 1 goto :failed

echo BUILD GREEN: %DB%
exit /b 0

:failed
echo *** BUILD FAILED -- the target must not be trusted. Fix the fault and re-run this
echo *** command; if the fault is a half-written corpus, delete %DB% and its sidecars
echo *** first and this command rebuilds it from scratch.
exit /b 1
