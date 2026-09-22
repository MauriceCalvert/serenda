## 2026-09-21 (18:40) — Two unmerged branches were deleted today; name the tip in a commit first

Two branches were deleted with unmerged work during the code drain. One was recorded
properly and one was not, and the difference is worth a rule.

RECORDED: `s/episode-compass`, tip `a55c759d`. Its two `workflow/completed/` entries were
salvaged onto master first, and the deleted tip sha is named in commit `aed97a4e`'s message,
so it is recoverable from the object store by anyone reading the history.

NOT RECORDED: `s/f0508-figure`, deleted by operator decision after its design lost to
`s/halfbar-frame`'s. The tip sha was stated in session output only -- not in any commit --
and `git branch -D` takes the branch's own reflog with it. A supervising session found the
objects unreachable from ANY ref or reflog and pinned them:

    rescue/f0508-figure          358b60dd
    rescue/f0508-figure-earlier  0d7034b6

They are NOT duplicates: `git diff --stat 0d7034b6 358b60dd` reports 72 files changed,
2193 insertions, 393 deletions. Both are read-only reference for the approach that lost;
the operator ruled for the halfbar-frame design and three independent judges agreed.

THE RULE: before deleting any branch whose work is not merged, name its tip sha in a
COMMIT. Session output is not a record -- it is not greppable from the repository, it does
not survive the session, and `git branch -D` destroys the branch reflog that would otherwise
be the fallback. A sha in a commit message costs one line and keeps the objects findable
until a `gc` that nobody runs.

This is the same class as the other input-blindness this drain has hit: a record that
exists only outside the artefact is not a record. `canonical_certify` passed a rebuild whose
every path was in the wrong separator form; `git rebase` and `git update-ref` run no
pre-commit hook, so 12 of 26 commits in this range landed at a sha the hook never saw; and
`.gitignore`'s corpus rule did not match the 1.43 GB file its own comment was written to
guard against.
