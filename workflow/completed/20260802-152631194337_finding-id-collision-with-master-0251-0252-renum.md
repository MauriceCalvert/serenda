## 2026-08-02 (15:26) — Finding id collision with master: 0251/0252 renumbered to 0255/0256

Master advanced to 58beda9a while this branch was in flight, and that commit took finding ids
#0252, #0253 and #0254 (plus #0251 from another line). Both ids this branch minted therefore
COLLIDED, which CLAUDE.md calls expected rather than an error -- the one who sees the collision
renumbers to the next free id, file and `id:` field together.

  #0251 -> #0255   the figure is anchored at the chord ROOT, so its register steps by fifths
  #0252 -> #0256   the figure seat picks its octave without looking at the other hand

Both files renamed with `git mv`, both `id:` fields updated, and every cross-reference chased:
#0207, #0229, #0244 and the two findings' references to each other. validate.py OK on 245
findings.

The activity-log entry written earlier today
(20260802-125500308155_the-per-bar-figure-register-trajectory-built-and) still cites the old
#0251/#0252. Log entries are not hand-edited (CLAUDE.md), so the correction lives here instead:
read those two references as #0255 and #0256.

Also worth recording for whoever integrates: because master moved, `s/figreg-trajectory` is no
longer a fast-forward of it. Integration is a merge, or the branch takes master first. The
branch was deliberately NOT ff'd (the register cut is ear-gated and awaiting the operator's
listen), so nothing is blocked by this.
