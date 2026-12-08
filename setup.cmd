@echo off
setlocal
rem Every long step below turns console QuickEdit off for its own lifetime (setup_console.ps1,
rem setup_console.py): a click in this window would otherwise freeze setup's output until Esc.
rem Quick probes read no console input (<nul); the WinGet steps run under a time limit.
set "SERENDA_SETUP=%~dp0tools\setup\windows_setup.py"
if /i "%~1"=="--check" goto find_python
if /i "%~1"=="--help" goto find_python
if /i "%~1"=="-h" goto find_python
winget.exe --version <nul >nul 2>&1
if not errorlevel 1 goto find_python
set "SERENDA_WINGET_DIR="
for /f "usebackq delims=" %%W in (`powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "%~dp0tools\setup\setup_winget.ps1"`) do set "SERENDA_WINGET_DIR=%%W"
if not defined SERENDA_WINGET_DIR exit /b 1
set "PATH=%SERENDA_WINGET_DIR%;%PATH%"
winget.exe --version <nul >nul 2>&1
if errorlevel 1 (
    echo WinGet is installed but could not start. Open a new terminal and rerun setup.cmd.
    exit /b 1
)

:find_python
for %%V in (3.13 3.14 3.12) do (
    py -%%V -c "import struct; assert struct.calcsize('P') == 8" <nul >nul 2>&1
    if not errorlevel 1 (
        set "SERENDA_PY_VERSION=%%V"
        goto python_launcher
    )
)
for /f "delims=" %%P in ('where.exe python.exe 2^>nul') do (
    if /i not "%%P"=="%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe" (
        "%%P" -c "import sys,struct; assert (3,12) <= sys.version_info[:2] <= (3,14) and struct.calcsize('P') == 8" <nul >nul 2>&1
        if not errorlevel 1 (
            set "SERENDA_PYTHON=%%P"
            goto path_python
        )
    )
)
goto installed_python

:path_python
"%SERENDA_PYTHON%" -u "%SERENDA_SETUP%" %*
exit /b %errorlevel%


:python_launcher
py -%SERENDA_PY_VERSION% -u "%SERENDA_SETUP%" %*
exit /b %errorlevel%

:installed_python
if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" goto python_user
if exist "%ProgramFiles%\Python313\python.exe" goto python_machine
if /i "%~1"=="--check" goto python_missing
if /i "%~1"=="--help" goto python_missing
if /i "%~1"=="-h" goto python_missing
where.exe winget.exe <nul >nul 2>&1
if errorlevel 1 (
    echo Python is missing and WinGet is unavailable. Install Microsoft App Installer,
    echo or install 64-bit Python 3.13 from https://www.python.org/downloads/windows/
    echo Then open a new terminal and rerun setup.cmd.
    exit /b 1
)
echo Installing 64-bit Python 3.13 with WinGet...
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "%~dp0tools\setup\setup_bounded.ps1" -Label "Installing Python 3.13" -Seconds 1200 -FilePath winget.exe -Arguments "install --id Python.Python.3.13 --exact --source winget --architecture x64 --scope user --silent --disable-interactivity --accept-source-agreements --accept-package-agreements"
if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" goto python_user
if exist "%ProgramFiles%\Python313\python.exe" goto python_machine
py -3.13 -c "import sys" <nul >nul 2>&1
if errorlevel 1 goto python_missing
py -3.13 -u "%SERENDA_SETUP%" %*
exit /b %errorlevel%

:python_user
"%LOCALAPPDATA%\Programs\Python\Python313\python.exe" -u "%SERENDA_SETUP%" %*
exit /b %errorlevel%

:python_machine
"%ProgramFiles%\Python313\python.exe" -u "%SERENDA_SETUP%" %*
exit /b %errorlevel%

:python_missing
echo Setup needs 64-bit Python 3.12, 3.13, or 3.14.
echo Run setup.cmd without options to install Python, or install it from python.org.
exit /b 1
