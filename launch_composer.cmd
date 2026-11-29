@echo off
REM Serenda: start the Composer (stopping the previous one on its port) and open it in your browser.
REM The launcher is tools\composer\launch_composer.ps1; this file only runs it, from any directory.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\composer\launch_composer.ps1" %*
exit /b %errorlevel%
