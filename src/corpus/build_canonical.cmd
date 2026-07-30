@echo off
REM Canonical-corpus build chain (canonical_corpus_spec.md S8 + population design).
REM Run from the MAIN CHECKOUT (corpus DBs are gitignored, main-checkout only):
REM   src\corpus\build_canonical.cmd [E:\Music\midi\Bach]
REM The chain runs entire or not at all; certify is the MANDATORY final gate --
REM never omit it, never trust a DB whose certify step did not run green.
setlocal
set PYTHONUTF8=1
set SOURCES=%1
if "%SOURCES%"=="" set SOURCES=E:\Music\midi\Bach
set DB=%~dp0..\..\corpus\canonical.db

pushd "%~dp0.."
set PYTHONPATH=.

echo === build (phases 0-6 + vMovement) ===
python -m corpus.tools.canonical.canonical_build --sources "%SOURCES%" --db "%DB%"
if errorlevel 1 goto :failed

echo === certify (phase 7, mandatory gate) ===
python -m corpus.tools.canonical.canonical_certify --db "%DB%" --sources "%SOURCES%" --exclusions corpus\tools\canonical\source_exclusions.yaml
if errorlevel 1 goto :failed

popd
echo BUILD GREEN: %DB%
exit /b 0

:failed
popd
echo *** BUILD FAILED -- the target must not be trusted; fix the fault and re-run the whole chain (delete %DB% first). ***
exit /b 1
