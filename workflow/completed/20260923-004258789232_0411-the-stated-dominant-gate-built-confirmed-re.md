## 2026-09-23 (00:42) — 0411 the stated-dominant gate: built, confirmed, refused by Bob

Measured first, as the evening section asked (`tools/probe_station_dominant.py`, new): a minor STATION of
Bach's 15 Sinfonias is dominant in 23/159 half-bars (0.145) and ours in 7/46 (0.152) -- the PLAN is
inside his range, so `plan_episode_progression` is left alone. What is outside it is the STATEMENT: his
stations attack their leading tone in 72/218 half-bars (0.330), ours in 4/46 (0.087); 7 of our bodies'
24 dominant runs sounded no leading tone at all (C/1002's `Dm V` at 16+1/2 among them).

Built `src/weave/weave_stated_dominant.py`: a march candidate is offered only if its sounded block states
the chromatic leading tone of every dominant run it completes (per run, marches only; entry bars' chords
are read from their own line). `leading_tone_pc` factored out of the speller's `_is_leading_tone` so both
read one definition. Predicted in writing and confirmed on C/1002, C/1000, Am/1000, Am/1002: 0 errors,
same subject draws, 24/24 runs sounded, pitches identical up to the first march completing a formerly
silent run (bars 16, 9, 15, 11); the rest pass re-chopped a few durations earlier in two pieces.

Not built, measured: a COMPLETE arrival triad (Bach 9/22 at minor V->i downbeats; C/1002 bar 13's
downbeat is the complex's own 1-6-6 vertical); Bach's leading tone outside his dominants (stations 0.330
against dominants 0.145), which no warrant of ours reaches.

Blind Bob on C/1002, bars 12-18: REFUSED -- *"At four points in those seven bars one voice walks into
another's octave"*; three of the four are in bars the gate redrew (16, 17, 18). He now hears *"the
arrival in D minor at bar 16"* and no longer calls the stretch modal. The refusal ends the change: this
commit records the build, the next reverts it and keeps the instruments. Also fixed:
`tools/probe_notes_moved.py` compared MIDI row by row and read a two-bar change as 405 of 589 notes;
it now compares (onset, pitch, voice) multisets.
