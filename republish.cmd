@echo off
setlocal
set OPENBLAS_NUM_THREADS=1
set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1
set NUMEXPR_NUM_THREADS=1
"%~dp0.venv\Scripts\python.exe" -u "%~dp0tools\republish_catalogue.py" %*
