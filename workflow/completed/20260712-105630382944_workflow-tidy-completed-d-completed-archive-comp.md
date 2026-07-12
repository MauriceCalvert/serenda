## 2026-07-12 (10:56) — Workflow tidy: completed.d->completed, archive completed.md, shelve ricercar+chromatic, reassess 151

Workflow-maintenance batch (operator), branch s/workflow-tidy off master@60b2478.

ACTIVITY LOG LAYOUT
- Renamed workflow/completed.d/ -> workflow/completed/ (the one-file-per-entry log).
- Retired the pre-cutover monolith: workflow/completed.md -> workflow/archive/completed.md
  ("it's ok to archive completed.md").
- Retooled: log.py writes to completed/; completed.py reads completed/ only (dropped
  the completed.md tail); cleanup.py RETIRED its now-defunct trim_completed (there is
  no live completed.md to trim), archives old entries completed/ -> archive/completed/,
  and archives closed findings. Docs updated: CLAUDE.md, workflow/README.md,
  log.cmd/completed.cmd comments, .gitattributes (completed/** + archive/completed.md
  eol=lf). lawcheck clean; cleanup_test/log_test green (9); completed.py renders 24.

FINDINGS
- #0159, #0160 -> wontfix. Ricercar SHELVED ("tried hard but failed"): #0159's
  rep-seam reseat did ship, but the genre is off the publish path; #0160's voice-0
  register bug not pursued.
- Chromatic idiom SHELVED ("tried hard but failed") -- recorded in workflow/todo.md
  (no finding existed). Kept in the taxonomy as a figure family, not pursued.
- #0151 (3-voice sinfonia) REASSESSED -> wontfix. Its blocker #0118 is itself now
  wontfix (gesture-stream composer removed @bb671a5) and voice_count is charter-locked
  at 2, so the "make two voices sing first" path is dead. blocked_by cleared; analysis
  kept as the architectural record. Flagged its still-valid, un-gated cleanups (checker
  fourth-over-a-lower-third; #0076 test-unguard; doc drift) for optional extraction.

CLEANUP RUN: cleanup.py archived 13 closed findings -> findings/archive/ (incl.
159/160/151/118); 0 log entries (all 24 span only 2 dates, kept). validate.py OK
(153 findings). Not merged.
