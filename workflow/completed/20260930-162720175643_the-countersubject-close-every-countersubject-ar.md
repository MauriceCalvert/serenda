## 2026-09-30 (16:27) — The countersubject close: every countersubject arrives with its subject, on the home chord or IV

Operator, on the 1-bar 3-voice library: "the subject and cs finish with a crotchet but the cs2 has a lagging b3
semiquaver", then "all of them feel unfinished". Root cause: a solved countersubject's rhythm was drawn note by note
until the frame was full, so its last note was the budget's remainder (a semiquaver 53% of the time on a one-bar
frame against the mix's 21%); the line countersubject drew its last beat like any other. Only 5 of 211 one-bar
triples ended together; 2 of 211 together on a complete triad.

Research (countersubject mine population, 78 Bach movements): a common final VALUE is rare in Bach (2/47 three-voice
windows) because nothing stops at the joint; at the subject's arrival CS1 strikes with it in 37/47 and CS2 in 31/47.
A demo LANDING (tonic chord on the next downbeat) was built and refused by his ear ("laggy") and by blind Bob; Bach
cut before its own landing also sounded laggy to him. Deleted, recorded in countersubject_close.md sec 5.

Rulings 2026-09-30: every countersubject strikes its last note with the subject's and holds it (his ear on five
together-ending prizes); the close sounds the HOME chord or IV (after a first sweep with any triad ended on the home
chord only 43% of the time and Bob heard iii as "a shrug, not a close"), complete with three voices, two different
notes of it with two; a subject ending on the 2nd or leading tone (23% of the subject-quality branch's re-swept
subjects) closes on V instead.

Built on s/cs-close: rhythm_draw.draw_closing_durations + close_cap_cells (solved CS1/CS2), law_close (closing_chords,
closes, add_final_chord), cs_build_rhythm's closing beat cut from the mined beat, keep-moving and the per-bar motion
floor exempt at the close, compose_countersubject's required close_chords (the inversion counter-line passes any
triad and no longer offers the unison landing), the layered solve refuses a CS1 whose last value or final pair does
not close. Confirming sweep (16 seeds, 1-bar, 32 workers): 2v 500/500 rows close (home 404, IV 96), line frame
504/504 (home), 3v 390/390 (home 309, IV 81); yield per unit unchanged against the same seeds without the close.
Review (22 agents, 16 findings confirmed): fixed the motion-floor refusal of a bar-filling close, imports held past a
semibreve, the CS1 pitch-half assert, the constructed close's missing tests and the stale docs; recorded that the
close binds the home arrangement only (no pair can close at the octave, tenth and twelfth at once). The inversion
counter-line changes at compose time in live pieces. 183 targeted tests green, lawcheck and validate clean.
Blind Bob on two home-or-IV triples (prize_Am_1003_03, prize_C_1020_16): the lines arrive together, "no line
trails"; he still refuses the endings harmonically -- no V leads into the close (a one-bar frame is one chord), the
chord's position depends on which line is lowest (the fifth in the bass "waits for more"), IV "hangs as a
question". The operator's own picks were exactly a home chord with its fifth in the bass and a IV; he ruled
"commit as is" on his ear. The cadence approach into the close is a separate, bigger question on the frames' harmony.
CLAUDE.md: never use a heredoc from a tool shell (operator 2026-09-30).
The committed libraries predate the close: the subject-quality session re-sweeps all six frames on top of it.
