## 2026-09-21 (18:58) — Weave drain: the dwell holds at its own line, the level tables certify counterpoint, the subject sings whole

Branch `s/f0411-weave2` off master `83a0a11f`, tip `3bfca144`. Four findings, four commits, one
compose census read.

**#0430 CLOSED `implemented`.** The operator's ruling was MOVE THE HELD NOTES. Root, one cause: a
device's FIRST dwell had no previous note at all -- `episode_notes` opened every march with
`prev=None` and `stretto_notes` always passed `None` -- so `dwell_candidates` fell to its
lowest-first order and took the lane's FLOOR, which IS the lower weaving voice's attack. New
`weave_note.last_pitches` reads each voice's last sounding pitch off a surface; `weaver_search`
threads it into `march_candidates` and `entry_candidates` as `last`, and each producer hands its
dwell voice's entry to the first copy as `prev`. The reach bound and nearest-first order #0410
already built do the rest: no new knob, no new constant, no entry moved. `Unplaceable` stays a
proof because a fixed station's novelty-blind probe passes an EMPTY `last`, which drops the bound
and enumerates a superset. Measured over 24 pieces and 1219 holds: **not one approach into a dwell
exceeds an octave**; C/1002's five marches enter their first hold at 0/+2/0/0/+1 where they entered
at -9/-3/-4/-5/-6. The 9 remaining over-octave seams are all DEPARTURES into an entry or exposition
step -- the entry register the ruling refused to move -- 0.7% of holds against Bach's own 1%. The
ruling's "re-render the three trio anchors" **cannot be paid**: all three stems were retired from
every committed frame on 2026-09-16, and `weaver_algorithm.md` sec 12 still claimed they re-compose
byte-identically. Corrected.

**#0379 CLOSED `implemented`.** `weave_entry._stmt_clean` realised the home-order statement on the
complex it was HANDED, which at a development station carries the consort compass and the plan's
apex -- so the level table answered "is this clean when each line is seated to the apex inside the
consort compass", and a line fitting no octave of its voice's compass crashed the compose on
`seat_to_apex`. It now realises on `certify_complex(cx)`, exactly as orbit and displacement already
did. No "infeasible" conversion: the design called that patch a way of blessing the bug.
`certify_complex` MOVED to `weave_complex`, because `weave_displace` imports `weave_entry` and the
level tables could not have reached it there. Point 3 with it: after the band-clear the answer still
depends on the seating CENTRES, so the memo key carries them -- moving Example A's inner centre from
64 to 76 takes its level table from all eight levels to none. `_ORBIT_MEMO` and the displacement
memo carried the same wrong key and are corrected too. 5 of 24 pieces take different entry levels;
all 24 stay 0 errors.

**#0501 CLOSED `superseded`, and the real defect under it FIXED.** The premise was a mis-reading:
`subject_C_1183_86` owes ELEVEN notes with quavers at indices 7 and 9, not twelve with two merged
semiquaver pairs, and bar 1 sounds it note for note. The row is unchanged since three days before
the finding was filed. Step 1 answered and written up as `weaver_algorithm.md` sec 5.1, the woven
emission contract: nothing in the weave merges two attacks. But its step 3 -- the "2 of 12 owed
onsets" entries -- was a REAL fault seen from the wrong side, and Chaz found it:
`weaver_station._seat_candidates` offered a dovetail on EVERY voice including the entry's LEAD, and
a displaced voice breathes at the bar, so a 3/4 shift on an eleven-note subject left it sounding
four notes and dropping seven. `weaver_key.entry_breaths` already states the rule -- "the subject
voice is never breathed: it must sing whole" -- and enforces it on the breath path; only this path
bypassed it. Now: **120 of 120 planned entries sound the subject's grid verbatim**, against 106.

**#0411 LEFT OPEN.** Its first bullet is answered and Bob now credits the journey and bar 28's real
recapitulation; the register half of his middle-voice fault is closed and he no longer mentions
leaps. But his binding fault stands and is unchanged in kind: *"There is no middle voice. There is a
top line, a bass line, and a hand holding down chords"* -- 21 of 32 bars are two minims on beats 1
and 3, and the inner voice states the subject at bars 2 and 8 and then not once between 9 and 30.
Root, traced: `march_candidates` hard-codes the support voice for every episode of every piece, and
`episode_notes` gives it ONE note per copy lasting the whole copy over cells that are only ever half
a bar. The dwell law's population was selected ON A HOLD EXISTING, so it can say where a hold sits
and not how often one happens -- a conditional placement law promoted to an unconditional texture
law. The falsifying numbers are already committed and read by NOTHING:
`data/mined/sinfonias/weave_grammar.yaml`, of which only `weave_rest_pass._TARGET_BEATS` survives as
a hand-copy. Inner voice holds the longest note 84.4% against Bach's 47.5%; 2.88 onsets a bar
against 6.2; zero rests against a median of half a beat. All of it, with the trap that
`surface_sorted` makes a dwell longer than its copy an assertion failure today, is in the finding's
new Progress section.

**Not built, deliberately.** The two unisons at bars 27 and 30 would be cured by imposing #0410's
measured minor-third margin on the dwell lane, but `weaver_algorithm.md` sec 2.4 records that margin
as "evidence, not imposed" and Bach's own minimum gap is 0.0 -- narrowing every lane is a change to
a recorded decision and an ear question, not a repair. Recorded in #0411 rather than filed.

**Gates.** Targeted weave tests 108 pass. lawcheck with 16 explicit paths, plain, exit 0. validate
489 OK. Census: sinfonia seeds 1000-1011 x C/Am, **24 of 24 error-clean**. One harness surprise
diagnosed and cleared: `tools/compose_run.py` sizes its process pool at min(seeds, cpu_count), and
six concurrent full-engine composes break the pool on this machine, reporting every seed FAILED --
it hit the pre-change code identically at twelve seeds. `--workers 2` composes cleanly. Not a code
fault.

Uncommitted: nothing. NOT merged -- awaiting the operator's approval to commit/integrate.
