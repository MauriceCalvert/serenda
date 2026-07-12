## 2026-07-12 (09:51) — ricercar rep-seam reseat (#0159) + register bug filed (#0160)

Completed the ricercar residual flagged by #0150, on a fresh clean worktree.

#0159 (implemented): new episode pass `reseat_rep_seams` (src/episode/render_rep_reseat.py,
wired in episode_renderer.py) closes the episode voice-exchange REP seam by shifting a
rep's whole line by whole octaves for register continuity (L025 intervals preserved, D008
no patched pitch), gated by the checker's own VoiceCapability.max_leap, breach-only so clean
episodes are byte-identical. On the master base ricercar Dm physical_leap drops 42:2->0,
1000:2->1; canzona/42 same class 1->0; fughetta/fantaisie_canon/fugue/invention unaffected.

#0160 (open): the residual ricercar leaps (seeds 1000, 13) are NOT this seam class -- they
sit inside a pre-existing voice-0 register bug (voice 0 out of the harpsichord range, e.g.
pitch 91 > 89 ceiling; seed 13 carries 344 range faults). Root cause shared with the range
faults; needs a source-level entry/arc-register fix, not a post-hoc reseat. Filed for later.

Incident: the first agent's falsifiability check ran `git stash push -- <untracked>` (no
stash created) then `git stash pop`, wrongly applying the preserved s/idiom-chromatic stash
into the s/imitative-seam-leap worktree (conflict markers + foreign staged changes). Stash
left intact; fix reconstructed clean on s/imitative-seam-leap-v2 off master. An earlier
"ricercar clean on {13,42,3331}" reading (taken in the polluted tree) was wrong and corrected.

Tests: tests/imitative_seam_leap_test.py 5/5 pass; validate.py OK (152 findings); lawcheck clean.
