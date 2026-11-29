@echo off
setlocal
if not exist "%~dp0.venv\Scripts\python.exe" (
    echo Run setup.cmd to create this checkout's Python environment.
    exit /b 1
)
"%~dp0.venv\Scripts\python.exe" "%~dp0tools\launcher\launcher.py" %*
exit /b %errorlevel%
