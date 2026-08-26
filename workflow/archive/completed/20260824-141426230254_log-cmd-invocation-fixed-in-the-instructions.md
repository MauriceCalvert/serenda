## 2026-08-24 (14:14) — log.cmd invocation fixed in the instructions

Recurring failure "log.cmd wasn't found from cmd's context" — hit by Claude at the
"Log it" pipeline step, not by the operator. Root cause: the instructions showed a
BARE `log.cmd` (CLAUDE.md) / `cmd //c log.cmd` (runbook), which fail from a tool shell:
the PowerShell tool does not search the cwd (bare `log.cmd` -> "not recognized"), and
`cmd //c` depends on the cwd. Verified in PowerShell: `Get-Command log.cmd` -> not found,
while `.\log.cmd` resolves.

Fix (instructions only; the wrapper itself is fine for the operator): CLAUDE.md
Environment/Shell now forbids invoking a bare `.cmd` wrapper from a tool shell and
directs Claude to run the underlying `workflow/tools/<name>.py` directly with the
checkout's venv python (cwd- and shell-agnostic — each tool anchors its own paths):
`.venv\Scripts\python.exe workflow\tools\log.py "Title"` (body on stdin). The log
guidance (CLAUDE.md Work Tracking + Pipeline step 4) and the runbook §7 example were
updated to the direct form. The `.cmd` wrappers stay the operator's interactive
convenience (prefix `.\` in PowerShell). This entry itself was written with the new
direct form, proving it works.
