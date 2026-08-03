## 2026-08-03 (17:53) — Way of working: issue triage replaces file-a-finding

Operator instruction "change the way-we-work": stop turning every discovered
defect into a finding. Landed as e30afefb (branch s/issue-triage, ff'd to master,
maurice followed, worktree pruned).

THE NEW PROTOCOL -- way_of_working.md, new section "When you find an issue":

1. Summary analysis, at once: what is wrong, the evidence, the suspected root,
   what it touches. Diagnosis, never a fix on the spot (a mid-flight side-fix is
   the whack-a-mole the hard stops already forbid). Recorded in the design doc
   and on the session's OUTSTANDING LIST.
2. Triage on one question: is this a separate problem, worth firing up its own
   session? If yes, a finding. If not, no finding; it stays on the list.
3. At the next clean state, drain the list, then resume. Clean state = change
   complete, targeted tests green, pipeline run and read, nothing half-done.

TWO CLAUSES DECIDED HERE (the ruling left them open, flagged to the operator):

- An issue that BLOCKS the change in flight is not an outstanding issue -- it is
  the change. A hard stop has fired; re-analyse.
- The outstanding list is EMPTY AT THE COMMIT GATE. Every item has by then become
  a fix or a finding. This is what makes the rule checkable rather than an
  intention; there is no automated checker for it.

DOC DRIFT CLEARED IN THE SAME COMMIT -- four documents stated the superseded
behaviour: CLAUDE.md WORK TRACKING ("prefer a finding when there is a repro" is
gone; a finding is now a defect that deserves its own session) and DOCUMENTATION
(unfixable drift goes on the outstanding list, not into a finding);
workflow/README.md (new "What earns a finding" ahead of the file format);
workflow/todo.md header; root README ("every bug with a repro lives here" had
become false).

Docs only, no engine change, so no compose and no Bob/Chaz. validate.py: OK, 265
findings valid.

This entry landed separately (e30afefb was already integrated and pruned before
the log was written -- write the log inside the worktree, before the commit).
