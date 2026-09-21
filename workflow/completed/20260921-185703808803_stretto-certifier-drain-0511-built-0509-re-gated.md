## 2026-09-21 (18:57) — Stretto certifier drain: #0511 built, #0509 re-gated, #0500 diagnosed

Three findings in the stretto certifier, unattended, worktree s/f0511-stretto3.

#0511 IMPLEMENTED (5e941992). The strong-beat gate now admits a prepared
SUSPENSION and only that, as the operator ruled on 2026-09-21, with all three of
the adversarial review's corrections: a suspendable class tested FIRST (so no bare
fourth or fifth reaches the weak branch), the 7-6 and its inversion the 2-3
admitted together and nothing else, and the held note consonant at its own attack.
New module subject_checker_suspension.py; the resolution is read in the diatonic
positions #0519 made available; an admitted suspension is COSTED on the weak
branch, never counted consonant.

This finding's own correction 3 assumed the leader is always the upper voice "by
register construction". Measured, that is false since #0519: the follower sounds
above the leader at 164 of 12,878 strong-beat points. Orientation is now read from
the realised MIDI per point, and tools/probe_stretto_gate.py -- which carried the
same assumption and MODELLED the rule in three variants -- now imports
admits_suspension instead.

Predicted from a corrected census before building, then confirmed exactly: 0
disagreements with the live certifier over 36,284 candidate delays, +25 viable
offsets (0.069%), none lost, self-stretto rows +1, mirror +9, PRIZES UNCHANGED.
Six must-reject fixtures; five mutations of the rule applied and each caught.
Compose byte-identical to master -- the certifier runs at sweep time only.

#0509 IMPLEMENTED (1ad7f656). Its gate landed in b74301c2 as a salvage from a
killed session, explicitly NOT re-gated. The rule needed no change; the gate work
did. Six mutations applied, all caught -- including one that needed a sharper
mutant than the first attempt, which is recorded so a weak mutant is not read as a
hole. Measured: lockstep is the first refuser on 2,409 of 36,284 delays, and
barely touches the mirror pass, because an inversion moves contrary to its subject.

And a correction to the number on record: the live certifier refuses 98 of the 406
offsets the six manifests RECORD, not 49. The self half is exactly 49 and
reproduces the independent audit; the audit counted that half only. The mirror
offsets are recorded too and entry_planner_mirror reads them. #0511 moves that
figure by zero.

#0500 LEFT OPEN, with the measurement that says why (2f6afcae, f61dbcb2). The
ruled continuation -- the companion line's tail -- is 3 to 6 notes on the three
duetti that plan a delayed entry, so it is worth building. But delay <= span/2, so
the extra bar the entry must claim keeps half to three quarters of a bar empty:
the identical hole the operator called a complete fail. Nor can the overhang cross
into the next span, because HALF of all delayed entries are immediately followed
by another ENTRY whose lead voice is the one still sounding. Root: a stretto
occupies span + delay, span is whole bars by construction and delay is not, and
the 2-voice path allocates territory in whole bars. Both routes that close it are
held by another session (src/episode, src/weave).

Blast radius measured and smaller than the finding states: over six inventions and
three sinfonias NOT ONE delayed entry is planned. Only the duetto plans them, two
per piece.

Blind Bob refused duetto C/1000 on bar 44 -- the stretto seats both voices in one
octave, the only unison and only crossing in 815 notes. Fault-scoped: my changes
produce a byte-identical surface, so nothing he names is theirs. Recorded in #0500
with the octave census, which REFUTES the obvious generalisation: only C/1000's
two delayed entries share an octave, and two undelayed statements share one too.
Not fixed -- the seat grid ranks over a render that is still clipped, and reaching
for a seat is a named hard stop.

The re-sweep and promotion of the six frames stays owed and stays ear-gated. No
manifest was regenerated or touched.
