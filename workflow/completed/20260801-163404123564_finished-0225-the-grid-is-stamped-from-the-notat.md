## 2026-08-01 (16:34) — Finished #0225: the grid is stamped from the notated origin

Reopened #0225, folded #0233 back into it on the operator's ruling, and completed the fix.

WHAT WAS LEFT. af2d67c6 rewrote canonical_quantise._origin() and touched nothing else in
that module. Its only caller is movement_metre, which anchors metre CHANGES;
_quantise_movement -- the function that stamps every note's rawOffset/Offset/bar/beat --
kept an inline min(onset_tick) four lines below. Bar lines and note offsets were therefore
measured from different zeros inside one module, and the commit's assertion that
"MIN(onset_tick) is gone" was false. The finding's OWN plan had specified the fix at step 4
("the duplicate origin query goes -- quantise_all should read it once per movement and pass
it to both"); the implementation did half of it, and the corpus was rebuilt ten hours later
on the half. 443 of 1242 metred preferred movements were rotated -- measured again here
before touching anything, and the figure held exactly.

THE FIX. movement_origin is public and is the only place the anchor is read.
_quantise_movement takes origin as a parameter and asserts it lies at or before the
movement's first onset, so a wrong column fails at the point of use instead of rotating the
movement silently. The module docstring stopped claiming the origin is the first onset --
the same doc-vs-code disagreement the finding opened on. analysis.io.canonical_grid takes
its origin from movement_origin rather than re-querying the column: two readings of one fact
are free to diverge, which is how this half-landed.

THREE GAPS LET IT THROUGH, AND EACH IS CLOSED. The certify field rule constrained
origin_tick only to itself -- non-negative, at or before the first onset -- which every
rotated movement satisfies, since being SMALLER than the first onset is the rotated case. It
now binds the stamped grid to the origin: the first note's rawOffset must equal its tick
distance from origin_tick, stated at movement level so it costs 1,226 evaluations rather
than 3.87M, and null-safe so a pre-phase-4 corpus still passes. The seven shipped checks
exercised the pure notated_origin, which was right; nothing asserted quantise USED it, so a
new end-to-end check reads the stamped columns after a real quantise_all and asserts
rawOffset != 0.0 explicitly, so a fixture that stopped separating the anchors fails rather
than passing vacuously. And check_offset_always_equals_rawoffset had PINNED the defect as
the contract -- asserting rawOffset == 0.0 for a file opening 7 ticks late, commented "the
movement's own first onset IS its zero", the pre-fix rule written down as intent. A test
that pins the old anchor keeps the old anchor alive.

certify gains a reject fixture and its paired accept: notes moved a quaver later with their
offsets left at 0 is exactly what min(onset_tick) anchoring produces, and the OLD rule
cannot reject it, having no clause mentioning rawOffset at all. The accept stops the rule
passing its reject test by rejecting everything.

Also written: the prompt for the separate ornament-collapse session (#0235), self-contained
with both repros, the design constraints, five falsifiable acceptance criteria, and the
instruction not to run build_canonical from that session.

621 checks green, lawcheck clean, validate.py 227 findings. Merged to master at bdd1a58d,
maurice fast-forwarded. Corpus rebuild running.
