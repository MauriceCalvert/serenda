@echo off
"%~dp0..\..\.venv\Scripts\python.exe" "%~dp0dcp_subject_search.py" --seeds 100 --workers 32 %*
