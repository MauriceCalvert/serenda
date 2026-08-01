## 2026-08-01 (19:32) — 0240 -- a missing reverb room now fails loudly instead of hanging the render

The reverb IR asset was already re-pointed at @e0e7c62c; what stayed open was the
failure MODE. A missing IR is answered by REAPER with a modal "Replace missing
file" dialog, which a headless -renderproject cannot answer -- so the render
blocked forever, and once dismissed it rendered DRY while logging success.

publisher/reverb_ir.py reads the path back out of ReaVerb's base64 VST state and
reaper_render asserts it exists BEFORE invoking REAPER. Read-only by design: the
chunk is REAPER's to write (operator ruling 2026-08-01), so fix direction 3
(rewriting it at render time) was refused rather than skipped, and the module
docstring records why so it is not re-litigated.

9 checks, five of them rejects: a missing IR, no FILELDR block at all, a length
prefix disagreeing with its path (the hand-patched signature), two ReaVerb
instances, an unterminated VST block. The committed bus is checked for shape, not
for its absolute path existing -- that path is machine-specific by design.

Collateral, same commit: the runbook's --ensemble is --consort (twice), so its
render commands now run as written. And the gate caught a red test on master --
reaper_render_test asserted ReaperHost.render_figure, which never existed:
finding 0185 reverted the verb->figure sweep for render_verb but the revert
missed the test and two docs. All three corrected.

Not done: the five dry FLACs from 2026-08-01 still need re-rendering.
