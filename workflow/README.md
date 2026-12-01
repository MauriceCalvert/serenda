# Sérenda workflow

The workflow folder holds the queue, the activity log and the tools that keep both straight. Start with `.\todo.cmd` from the repository root in PowerShell. It prints the queue and runs validation.

| Where | What lives there |
| --- | --- |
| `findings/` | Open findings, one file per item. |
| `findings/archive/` | Closed findings, with their resolution. |
| `completed/` | Recent activity log, one file per entry. |
| `archive/completed/` | Older log entries. |
| `todo.md` | Loose work with no single repro. |
| `tools/` | Queue, validation, logging, housekeeping and worktree tools. |

## What earns a finding

Fix a defect in the work at hand when its cause is understood. Carry an unresolved defect on the session's outstanding list with its repro, evidence and suspected cause, then deal with it at the next clean state. A finding is for a design question that needs a session of its own. Ask the operator before filing one.

`tools/todo.py` prints **READY**, **AWAITING OPERATOR** and **BLOCKED**. A finding marked `assignee: operator` belongs in **AWAITING OPERATOR** once its blockers are closed. The assignment describes who takes the next action.

## Finding files

A finding consists of YAML front matter followed by Markdown. Use `NNNN-slug.md`, with the filename number and slug matching the record.

```yaml
id: 2
slug: cell-validator-never-rejects
severity: medium
disposition: open
scope: subject_generator
rules: [D010, D013]
blocked_by: []
```

The body usually has **Problem**, **Repro**, **Coverage**, **Impact** and **Fix sketch** sections. On closure, add **Resolution** with what happened and the relevant commit. Change the disposition to `implemented`, `wontfix`, `duplicate` or `superseded` as appropriate. The fixing commit also records the implementation. Archive the closed finding before validation and commit. Its ID still resolves in the archive.

## Working and checking

Use `.\wt.cmd <topic>` to make an external worktree off local `master`. Use the checkout's own interpreter for tools. For example:

```powershell
.venv\Scripts\python.exe workflow\tools\validate.py
.venv\Scripts\python.exe workflow\tools\log.py "Short title"
```

Pass the log body on stdin. The log tool writes the entry. Housekeeping keeps the two newest activity dates under `completed/` and moves older entries to the archive byte for byte.

The lawcheck pre-commit hook runs validation. The validator checks finding IDs, law IDs, dependency cycles, closure, links and the boundary around scratch output. From the repository root, install the tracked pre-commit hook into the shared Git directory:

```powershell
Copy-Item workflow\tools\lawcheck\pre-commit.sample (Join-Path (git rev-parse --path-format=absolute --git-common-dir) 'hooks\pre-commit')
```

Use the gate for the work at hand. For a new audition, the operator listens. For requested blind score review, Bob reads the notes and Chaz traces any faults to their causes. The project guide and the way of working describe the applicable gates.
