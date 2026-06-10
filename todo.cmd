@echo off
REM Serenda finding tracking: print the work list, then check invariants.
REM Paths are anchored to this file's location, so it runs from anywhere.
REM Exit code is validate.py's: 0 = clean, 1 = hard violation.
python "%~dp0workflow\tools\todo.py"
echo.
python "%~dp0workflow\tools\validate.py"
