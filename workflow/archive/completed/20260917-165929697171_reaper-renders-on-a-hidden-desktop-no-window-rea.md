## 2026-09-17 (16:59) — REAPER renders on a hidden desktop: no window reaches the screen

Operator: "change reaper so that it runs hidden windows". The render already started REAPER with STARTUPINFO SW_HIDE, which governs only a process's FIRST window; REAPER shows its main window and render-progress dialog itself, so both still appeared.

publisher.reaper_hidden_desktop.run_on_hidden_desktop starts REAPER (CreateProcessW) on a desktop created for the render (CreateDesktopW, closed after): a window belongs to its thread's desktop, and only the switched-to desktop is displayed. tools/reaper_render.run_reaper (the one REAPER launch site: renders and temperament certification) uses it on Windows. The cost of hiding -- a modal dialog no one can see would hang the render for ever -- is bounded: a REAPER still running after 1800 s is killed and refused, naming the cause (L021). Runbook updated.

Confirmed: tests/reaper_hidden_desktop_test.py (exit code returned; an over-running child killed at the timeout and refused), lawcheck; one real render (prelude C 1002) wrote its flac at the same 74.3 s.
