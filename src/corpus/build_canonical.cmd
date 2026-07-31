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

REM Phase 8 runs BEFORE phase 7. The phase number is an identity, not a position in the
REM chain -- the same reading tMovement.ordinal takes, and why the excised phase 3 leaves a
REM gap: certify keeps the 7 it is cited by across the spec, the population design and every
REM violation message, and it stays the LAST step, because a gate that ran before a pass
REM would not be gating it. Decoration is separately invocable and idempotent, so re-running
REM it alone against an existing corpus stays supported and cheap; it is in the chain so a
REM full build cannot yield a corpus whose Tier-1 layer was never written.
echo === decorate (phase 8, Tier-1 layer) ===
python -m corpus.tools.canonical.canonical_decorate --db "%DB%"
if errorlevel 1 goto :failed

REM Phase 9 (Tier 2) reads phase 8 and nothing else new. Separately invocable and idempotent for
REM the same reason: a Tier-2 recalibration must cost one pass, not a decoration re-run. Its labels
REM MAY move between runs (E008) -- that is the Tier-2 contract, not a defect.
echo === interpret (phase 9, Tier-2 layer) ===
python -m corpus.tools.canonical.canonical_interpret --db "%DB%"
if errorlevel 1 goto :failed

echo === certify (phase 7, mandatory gate -- runs LAST, over phases 8 and 9 as well) ===
python -m corpus.tools.canonical.canonical_certify --db "%DB%" --sources "%SOURCES%" --exclusions corpus\tools\canonical\source_exclusions.yaml
if errorlevel 1 goto :failed

popd
echo BUILD GREEN: %DB%
exit /b 0

:failed
popd
echo *** BUILD FAILED -- the target must not be trusted; fix the fault and re-run the whole chain (delete %DB% first). ***
exit /b 1
