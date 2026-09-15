## 2026-09-15 (21:48) — #361 cadence suspensions held through the shared tie -- blind A/B delivered

Operator ruling 2026-09-15: build #0361 on a branch, hand him a blind A/B, his ear decides.
Branch s/f0361-cadence-ties (worktree serenda-wt\f0361-cadence-ties), UNCOMMITTED, finding stays open.

BUILT. cadence_voice_geometry._tie_suspension routes the cadence soprano line through
theory.harmony.tie_suspensions (the single tie entry/episode/exordium/statement already use), called
in render_cadence after _assemble_notes and before the R016 check. Scoped to the soprano and to a
drawn suspension: the template basses re-strike their dominant by design (composta 5-5, doppia,
trillata), which an all-voice tie would have merged. tie_suspensions now keeps the held note's
fields (dataclasses.replace) and refuses to absorb a signed re-strike (the cadence path is the first
caller whose notes carry an ornament at tie time). spun_suspension.py untouched (different figure;
the two doctrines conflict and the A/B decides it for cadences only).

ANALYSIS BEFORE CODE. Only family-drawn FINALS carry a suspension (interiors are comma/light; running
and continuous-flow genres draw retrieved finals). The tie merges only where the prep equals the
preceding soprano pitch AND the lean is on a strong beat: final_ninth and suspended final_neighbour
in 4/4, 6/4, 6/8, 9/8; suspended cadenza_finale in 6/4, 6/8. So the finding's "four periodic dances"
was wrong: minuet/sarabande (3/4) and hornpipe (3/2) are untouched; bourree changes, and
prelude_arch changes in 1 of 92 surveyed seeds (C 1021, 9/8). The renderer spec's claim that every
template's preceding note sits on the prep pitch was false (composta, trillata, 4/4 finale prepare
on a new pitch) -- corrected.

CONFIRMED (one branch compose, 18 pieces). 6 changed pieces differ by exactly the one merged note
(bourree C 2010/2011/2013, Am 2012/2013 bar 17; prelude_arch C 1021 bar 38); 12 controls
byte-identical .note and .mid (bourree piana/finale/no-susp, prelude_arch 3/8, 3/4, 2/2 ninths,
minuet, sarabande, hornpipe suspended finals). Errors 0 everywhere, warnings unchanged. Tests: 68
targeted passed; lawcheck clean; M008 measured.

BOB/CHAZ (bourree C 2010): Bob -- not broken, different: the held A lets the clash form under a
sustained tone and broadens bar 17; risk that a plucked tone has decayed by the bass move. Chaz --
no code lever on sustain; ear gate.

A/B: d:\downloads\serenda\f0361_tie_ab (5 blind pairs + listening_notes.txt); key in the worktree
output\f0361-cadence-ties_ab_keys\key.md. Awaiting operator verdict. Open question: if held wins,
the 3/4, 3/2, 2/2 and 3/8 leans stay re-struck (the tie only reaches accented beats).
