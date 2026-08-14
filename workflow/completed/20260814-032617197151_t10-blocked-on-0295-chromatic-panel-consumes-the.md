## 2026-08-14 (03:26) — T10 BLOCKED on #0295 (chromatic panel consumes the budget engine) — needs a ruling

T10 (excise the budget family) is BLOCKED and not started. The seven-genre note-making stack is ready
(coverage complete through T9), but the excision's edit list misses a live consumer:
src/chromatic/panel_render.py (driven by tools/chromatic/generate.py, tested by tests/chromatic/) calls
render_figuration at figure_family in {arpeggio, chromatic} — both in T10's deletion set. No mechanical
repoint exists; the exit (relocate the arpeggio+chromatic subset into src/chromatic/ per the T12
principle / migrate the probe to the VM / retire it) is an operator ruling. Filed #0295. T12 depends on
T10, so it is blocked too. T13 (doc sweep) is partly done: the session status is reconciled into
vm_migration.md §0a.1 and vm_implementation.md T10/T11 run notes.
