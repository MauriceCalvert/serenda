## 2026-10-01 (21:55) — Prompt audit: stale facts and dated coaching out of the instruction files

Prompt audit (/claude-api prompt-audit, target Claude Opus 5.5) of the instruction surface; his "implement all
proposed changes" (2026-10-01). Five hunks applied: CLAUDE.md and AGENTS.md now name workflow\tools\todo.py instead
of the bare todo.cmd (which the same files forbid from a tool shell); bob.md's audience names Serenda, not the
predecessor Andante; bob.md and chaz.md lose the generic decision-coaching block (opposite-case, terminal-outcome
analysis), keeping verdict-first, uncertainty, brevity, and for Chaz assumptions, root cause and preconditions.
Flagged for him, unchanged: AGENTS.md's finding policy (older than CLAUDE.md's fix-not-file ruling), chaz.md's
"minimal fix" against CLAUDE.md's "quick fixes are forbidden", the untracked old-path memory folder in
.claude/projects/. The BR.1 Bob gate reads the old bob.md/chaz.md from its own worktree (consistent reads).
