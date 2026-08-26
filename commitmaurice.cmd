@echo off
setlocal enabledelayedexpansion
pushd "%~dp0"

REM --- commit message is required ---
if "%~1"=="" (
  echo ERROR: commit message required.   Usage:  commitmaurice.cmd "your message"
  popd & exit /b 1
)
set "MSG=%~1"

REM --- must be on maurice, in the main checkout ---
for /f "delims=" %%b in ('git rev-parse --abbrev-ref HEAD') do set "BRANCH=%%b"
if not "!BRANCH!"=="maurice" (
  echo ERROR: HEAD is on '!BRANCH!', not 'maurice'.  Refusing.
  popd & exit /b 1
)

REM --- show exactly what is going to be committed ---
echo(
echo ===== open work on maurice =====
git status --short
echo(
echo ----- changed lines (tracked) -----
git diff --stat HEAD
echo(

REM --- is there anything to commit? ---
set "DIRTY="
for /f "delims=" %%s in ('git status --porcelain') do set "DIRTY=1"
if not defined DIRTY (
  echo No open work -- nothing to commit; will still sync master ^<-^> maurice.
) else (
  set /p GO="Commit the above as [%MSG%]?  (y/N) "
  if /i not "!GO!"=="y" ( echo Aborted -- nothing changed. & popd & exit /b 1 )
  git add -A                 || ( echo ERROR: git add failed.    & popd & exit /b 1 )
  git commit -m "%MSG%"      || ( echo ERROR: git commit failed. & popd & exit /b 1 )
)

REM --- merge: pull any master advances into maurice ---
echo(
echo ===== merge master into maurice =====
git merge --no-edit master
if errorlevel 1 (
  echo(
  echo ERROR: merge with master CONFLICTED -- aborting the merge, tree left clean.
  git merge --abort
  echo Resolve by hand, then re-run.
  popd & exit /b 1
)

REM --- ff: advance master up to maurice (master is never checked out) ---
echo(
echo ===== fast-forward master -^> maurice =====
git push . maurice:master
if errorlevel 1 (
  echo ERROR: master would not fast-forward ^(it diverged from maurice^).
  popd & exit /b 1
)

echo(
git log -1 --format="done -- maurice/master now at %%h  %%s"
popd
endlocal