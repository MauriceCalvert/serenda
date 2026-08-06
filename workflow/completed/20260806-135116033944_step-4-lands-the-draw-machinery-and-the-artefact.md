## 2026-08-06 (13:51) — Step 4 lands: the draw machinery, and the artefact cycle ruled

Step 4 of `docs/Tier4_Specs/planner_authority_specs.md`: the draw machinery. Twelve
modules under `src/axis_draw/`, the S6.5 constants, and 29 fixtures. It converts nothing
on its own -- no compose, no audition, by design.

**The hull blend is the point.** One rate carries no identity; a vector of a dozen
parameters taken from one movement is that movement's fingerprint. So a piece's vector is
a convex blend of k=3 movements' vectors with the maximum weight bounded at 0.50 --
uniform simplex weights over k=3 give an expected maximum of 11/18 = 0.611, a point on a
face near a vertex, and the bound moves it to 4/9 = 0.444. Both figures are asserted by
fixture, which is what makes R4e's "away from the vertices" measurable rather than prose.

**The artefact split was ruled, not guessed.** The first transcription put the dataclasses
and the dispatcher in one module and it was a circular import, confirmed by execution
(`ImportError: cannot import name 'AxisDecl' from partially initialized module`). I
stopped rather than pick a fix. The ruling: the module had two jobs. Types are vocabulary
and belong at the BOTTOM of a package, importing nothing local -- a module that imports
nothing from its own package cannot participate in a cycle at all -- and the dispatcher is
orchestration and belongs at the top, now `axis_artefact_parse.py`. The types keep the
plain name because five modules import `PlannerAxes` and exactly one imports
`parse_planner_axes`. Bottom-of-file and function-level imports were REFUSED: they break
the cycle while leaving the layering error in place, encoded as a convention nobody can
check.

Two validation rules were authored in the same ruling. **Rule 8** (every serial statistic
in range) had been lost from S6.2's list -- the numbering ran 1-7 then 9 while S12
assigned "rules 8-10" to a module. It is not redundant against `walk_curve`'s own asserts:
`SERIAL_KINDS` is {probability, curve}, so `autocorrelation` carries a rho for every
PROBABILITY axis, and those never reach the walk. A rho of 1.0 there had no consumer-side
guard at all. **Rule 13** (every movement_id exactly once) closes a real gap: rule 7
checks `population == len(movements)` and rule 5 checks row width, so a file carrying one
movement twice passes both -- and double-weights it in the blend, the quantile draw and
the work share, which is the single-point identity R5 forbids arrived at by arithmetic.

S9's PURE half is here (`ks_two_sample_exceeds`, `spread_is_acceptable`) with both an
E007 reject fixture on a scalar-model sample and an accept fixture, because a checker that
rejects everything proves as little as one that rejects nothing. The composing half is
deferred to step 5: S6 converts nothing, so no composed piece's realised rate is
downstream of a drawn axis and the comparison would score today's engine.

**L028 caught this commit's own code on its first outing** -- b3 on `i % 10` inside a
`return`, which S3.4 defines as a test position. A correct catch on a list-position
spread. Fixed at source by hoisting the moduli out of the return rather than taking the
opt-out, so no marker debt was added. Step 1 checking step 4 is the law working.

Statement counts MEASURED with `check_m008._statement_lines`, never estimated -- the
step-1 lesson, and #0279 means lawcheck stays silent on an untracked file. artefact 41,
axes 39, stats 29, parse 23, load 16, hull 32, quote 10, resolve 16, walk 11, streams 2,
distribution 18, constants 26. Cap 80, max 41.

Gate: 29 passed, `lawcheck --new-only` exit 0 over 17 files, `validate.py` OK at 272,
planner and the constants facade import clean.

OUTSTANDING, sent to the diagnostic session and not yet ruled: S14.3 names ONE test file
and the 29 fixtures came to 143 statements against the cap of 80, so the file is split
three ways plus a fixtures module (64 / 59 / 22 / 11). S2.4 authorises decomposing a
manifest for M008 and `annotation_fixtures.py` is the house precedent, but S3.3a's module
split was ruled rather than assumed and this is the same shape of call. Reversible.
