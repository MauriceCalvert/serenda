## 2026-09-21 (17:44) — Episode drain: the pedal holds, the run-on always exists, the crossing seat is found

Four findings closed on `s/f0413-ep2` (991277e1, 33ee99b9, 53b10a18, 44148b73). Two carried
operator rulings; two asked for a sweep first, and got one.

#0499 -- THE RUN-ON. target_pitch_level is (0, 0) always, the forced-full last statement is
deleted, and _compute_total_planned is replaced by _max_planned: an UPPER bound on the
advance whose only job is to size the count so the statements cannot OVERRUN. Both signs of
the failure class are gone. Over 22 cells: 0 hard refusals against 2 on master; duetto C
1000-1009 now 10 produced, all error-clean.

#0465 -- THE HOLD. Measured Bach first (tools/probe_dominant_pedal.py, new): over the
two-part inventions, of six pedals under a moving upper voice FOUR ARE ONE HELD NOTE, and
BWV 774 b29 -- the one dominant pedal -- is a single note over 2.17 bars with the upper
voice at 5.54 notes/bar. Three roots: the arpeggio out-competed the device fragment by
fragment; _pedal_follower re-struck per bar on the promise that _tie_suspensions merged
them, WHICH #0037 SILENTLY ENDED (that tie now tests what a suspension IS, and a consonant
pedal is not one, so nothing has merged a pedal since); and the upper hand restated the head
four times over a motionless bass. Now: prep_zone owns the stretch, the pedal is one note
anchored once at the zone's opening, hold_pedals joins the per-repetition emission, the
arpeggio is excluded from a prep rep, and a prep episode plans at most two statements so the
run-on takes the rest. invention E/1126 bars 38-39: B2, ONE note, two bars, with a moving
line above it.

#0413 -- THE LEDGER, and a refutation worth more than the fix. The variety ledger recorded
the transform's NAME; what is heard is its realised GRID, and on an all-sixteenth fragment
every diminish is the identity. That is built. Direction (c) -- cut the count where nothing
can vary -- was BUILT, SWEPT AND REFUTED: it does not remove the loop, it moves it into the
run-on, which has nowhere to aim (duetto C 1002/1003/1004: 0 errors -> 3, 2, 2). Direction
(a) is refuted structurally: the transform path's leader is a solo solve against fully
pinned knots, so declining would refuse the rep, not vary it.

#0472 -- THE CROSSING SEAT, found at last. The free tail re-derived its opening degree with
a `% 7` that discards the octave part of the carried pitch level, independently per voice,
so the two voices could open whole octaves apart -- and solver_pair SEEDS DP position 0 and
tests no vertical there, so its crossing veto only runs from the second position on. That is
why every sighting is exactly ONE grid position. The tail now inherits the repetition's frame
entire. The seed hole itself is named and left: it is inside solver_pair, which every pair
solve goes through. A seat hypothesis was refuted by a trace measurement first, and the trace
line was kept.

THE EAR. Three blind Bob reads, all NOT FIT, and not one of them names a thing these four
findings own:
  * invention E/1126 -- the pedal is "a correct structural choice"; the piece fails on its
    SUBJECT, whose head is five repetitions of one pitch. "Fix the subject. Nothing
    downstream of it can be fixed while it stands."
  * invention Am/1001 (was a hard refusal, now composes) -- at each lower-voice subject entry
    the countersubject has sunk into the subject's own octave and strikes unisons with it:
    "the two parts are being placed against a chord rather than against each other." The
    #0466 register class, verbatim.
  * duetto C/1004 (was a hard crash, now composes) -- "seven of the ten passages between
    entries end where they began instead of on a cadence, so no entry is ever APPROACHED."

OWED NEXT, and it is one thing, reached twice independently: THE RUN-ON HAS NO TARGET.
target_pitch_level is (0, 0), the last statement's own anchor, so a tail that is now always
present and often a bar or more long ends where it began. Bob found it by ear; #0413's sweep
found it by measurement. The engine already carries the fact it needs -- ctx.next_seam /
departure, each voice's first pitch in the next stamp -- and two of Bob's ten endings already
"walk down firmly onto their goal", so the machinery can do it. Aiming the run-on at the
entry it delivers changes every episode ending in every genre, so it is a design change with
an audition and it wants a ruling, not an unattended session.

RESIDUAL TO REPORT, not filed: invention C/1001 carries one literal_repeat in its prep-zone
run-on that master did not have (bar 35, a 3-event cell, static figures over the held pedal).
It is the same root as above. Without the prep-statement bound the same single error appears
on invention C/1000 instead, so the bound does not change the invention error count -- it
moves which seed shows it, and it buys the ruling's second half on the repro. 22-cell totals:
18 error-clean and 0 refusals, against 17 error-clean and 2 refusals on master.

Gates: 224 targeted episode tests pass; lawcheck run PLAIN with all 20 changed .py paths
given explicitly, exit 0; every changed module's statement count measured directly with the
checker's own counter (render_seams was at 89 and grandfathered by the gate -- hold_pedals
moved to render_finalise, its cohesive home, bringing it to 79); validate.py 489 findings
valid. Docs updated in the same commits: harmonic_grid.md (the pedal is held, not re-struck)
and fingerprints_w6_episodes.md (its "fill made honest" section is superseded by the ruling).
