## 2026-08-20 (10:24) — rondo_perpetuo: head-refrain return + descending coda drive

Addressed Bob's 3 reservations on the solo-violin rondo_perpetuo (worktree s/violin-capriccio,
seed 1000, D, @130). All changes additive, in the per-bar decision helper
`rondo_perpetuo_support._bar_material`; the ledger, the render, and the presentation are untouched.

1. "Figuration in search of a theme" -> the head-REFRAIN now returns whole at the reprise.
   `j == regions.reprise_start` states the FULL subject plain; `j == reprise_start + 1` states its
   inversion -- both at the arc's octave 1 (vs the presentation's octave 0), so the opening gesture
   returns recognizably but RE-LIT, not a lazy octave photocopy. Intercepting before the generic
   `_whole_shape` branch also removes the risk of two plain states colliding into a literal repeat.
   (Trace bars 19-20 = WHOLE state (reprise) / WHOLE invert (reprise), oct 1, home D.)

2. Bar 22 idled (static ~4-note wobble) -> the CODA now drives a DESCENDING scalar run. The
   `j > reprise_start + 1` branch wraps the alternating head/tail cell in `step_run(direction=-1)`,
   so each coda bar's downbeat is a descending diatonic scale (register arc already descends
   1,1,0,0). `_distinct` still guards literal repeats. (Trace bars 21-24 = coda, cells all (-1,...).)

3. Cadence "tacked on" -> DEFERRED (planner-owned, operator-flagged lower priority). Analysed:
   the only bass is the planner's IV-V-I in bars 25-26; foreshadowing it is a separate,
   planner-scoped change, not folded into this per-bar-material pass.

Verify (single confirming compose, seed 1000): 26 bars, 306 notes (was 301), key_corr 0.906,
range G3-A6 (55-93, in violin [55,96]), min duration 1/16, NO duplicate/octave-copy bars, reprise
bars full (13 notes), coda bars full (16 notes). The 11 checker "errors" are the pre-existing
chord_not_stated/unrooted_arrival complaints inherent to a single-voice passing-tone moto perpetuo
(present when Bob first passed the piece).

Bob blind gate (isolated, .note + rubric only): "Fit to play." Confirmed both fixes unprompted --
"the theme is real and it returns... bars 19-20 are bars 1-2 lifted exactly one octave... the
clincher"; bar 22 no longer flagged idle. One residual reservation (taste, not a fault): coda pairs
21~=22 / 23~=24 share their opening descent -- left for the operator's ear.

FLAC rendered (violin_duo) to d:/downloads/serenda/violin_rondo_perpetuo_D_1000/ and sent for
audition. Uncommitted; awaiting operator ear + commit approval.

Files: src/composition_model/rondo_perpetuo_support.py (_bar_material + docstring),
src/composition_model/rondo_perpetuo_model.py (module docstring).
