## 2026-10-02 (20:24) — git SOP: worktree commits rebase first and stage only named paths

workflow/git_sop.md Integration: a worktree commit rebases onto master immediately before committing and stages only named paths, never add --all/-A. The reason is 9a2167eba, a stale tree committed whole, which deleted lane D2's O.1d hand-off marks and its log entry (restored in 7e560ed45). Docs only.
