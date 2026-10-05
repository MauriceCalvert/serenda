@echo off
REM Serenda publish: publish the piece composed into a folder (tools/publish_folder.py) --
REM re-composed from the folder's .brief through the publish procedure into publish\NNN_...,
REM and refused (exit 1) unless the published notes equal the folder's .note.
REM Anchored to this file's location, so it runs from anywhere; uses THIS checkout's venv and
REM caps the BLAS thread pool as compose.cmd does (runbook S0).
REM   publish.cmd d:\downloads\serenda\duetto
REM   publish.cmd d:\downloads\serenda\duetto --video    (also bundles the score video, <stem>.mp4)
setlocal
set OPENBLAS_NUM_THREADS=1
set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1
set NUMEXPR_NUM_THREADS=1
"%~dp0.venv\Scripts\python.exe" "%~dp0tools\publish_folder.py" %*
