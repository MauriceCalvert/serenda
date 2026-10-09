## 2026-10-09 (18:52) — completed.py prints the log on a cp1252 console

workflow/tools/completed.py wrote the log view through the console's encoding, so a cp1252 stdout (a Windows tool shell) died on a flat sign (UnicodeEncodeError). main() now reconfigures stdout to UTF-8. Repro (PYTHONIOENCODING=cp1252) exits 0; tests/completed_view_test.py drives main() through a cp1252 stream, with the must-reject half. The workflow/todo.md item is removed.
