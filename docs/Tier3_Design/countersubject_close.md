# The countersubject close — every countersubject arrives WITH its subject (2026-09-30)

**Status: LIVE.** Operator rulings 2026-09-30, on his ear. A satellite of `counterpoint_solver_legal_set.md` (the
live authority for subjects and the solver): it adds one rhythm rule and one chord law to the countersubject fills,
and records one refused alternative so it is not re-proposed.

## 1. The rule — a spine, a chord, and how it sounds

- **SPINE.** Every countersubject strikes its LAST note together with its subject's last note and holds it to the
  end of the frame. On the library's frames — every line spans the frame and ends at its bar line — striking the
  last note together means ending on the SAME value.
- **THE CHORD.** The close sounds the HOME chord — the frame's final chord, I (i) on a one-bar frame — or IV (iv),
  in any inversion. A subject whose last note lies in neither closes on the primary chord that holds it instead:
  V for a subject ending on the 2nd or the leading tone, I for one ending on the 3rd over a frame whose final chord
  is V. The three primary chords hold every note of the scale, so every diatonic ending has a close
  (`law_close.closing_chords`).
- **THREE VOICES** sound that chord COMPLETE: root, third and fifth each present.
- **TWO VOICES** — the subject and CS1 — sound two DIFFERENT notes of it (never a unison or an octave), so that a
  third voice can complete it. The surrounding laws still bind that vertical as they bind every cell; this law
  narrows it and never widens it.

## 2. Why — what the operator heard, and what Bach does

**The complaint.** Listening to the 3-voice library (`4-4_1bar_bar_3v`): *"the subject and cs finish with a crotchet
but the cs2 has a lagging b3 semiquaver"*, then *"all of them feel unfinished"*.

**The cause in the code.** A solved countersubject's rhythm was drawn note by note from the bass note-value mix until
the frame was full (`rhythm_draw.draw_durations`), so its last note was whatever the budget had left: on a one-bar
frame the last note is a semiquaver 53% of the time (the draw's own arithmetic) against the mix's 21%, and the
library matched it — CS1's last note a semiquaver in 52% of the 211 one-bar triples, CS2's in 55%. The constructed
line countersubject drew its last beat like any other, so its last attacks fell where the beat draw put them. The
subject alone had a composed close. Only 5 of 211 one-bar triples (0 of 20 two-bar) ended with all three lines
together; only 2 of 211 ended together on a complete triad.

**Bach** (measured 2026-09-30 over the countersubject mine's own population, `analysis.device.extract_countersubject`:
78 preferred inventions, sinfonias and WTC fugues; the window runs from one entry to the next). A common final
VALUE is rare — 2 of 47 three-voice windows, 8 of 54 two-voice — but that is because nothing in Bach stops at the
joint: the texture runs straight on into the next entry. At the subject's ARRIVAL, the last strong beat at or
before the joint, the subject strikes in 44 of 47 three-voice windows, CS1 strikes with it in 37 and CS2 in 31, and
most of the rest hold a note INTO the arrival rather than attacking after it. So the Bach-grounded statement is a
common arrival, and on a frame that ends at the arrival the common arrival is the equal ending.

**The ear decided the chord, in two steps.** Five committed triples already ended together. The operator heard two
as right — `prize_C_1038_01` (the home chord, its fifth in the bass) and `prize_C_1151_56` (IV, root position) — and
three as not: `prize_Am_1072_28` (an augmented triad), `prize_Am_1099_174` (G♯ under A, a minor-ninth clash) and
`prize_Am_1105_72` (a bare third struck off the beat). *"Could be that the others are not pretty"* — they are not;
they also carry two or three repeated notes each (the committed library predates the one-repeat cap). The first
build allowed any complete major or minor triad. On its first sweep only 43% of 395 triples closed on the home chord
— the rest on vi (87), iii (50), V (44), IV (23), iv (23) — and blind Bob, reading two of them, heard the lines
arrive together (*"that sounds like an arrival"*) but the endings on iii as *"a shrug, not a close"* and *"a question
after the answer"* where the bar had already reached home on beat 3. The operator then ruled the home chord or IV.
Measured on the subject-quality branch's re-swept one-bar frame, 139 of its 600 subjects (23%) end on the 2nd or the
leading tone, as Bach's do, and fit neither; he ruled that those close on V rather than leave the library.

## 3. The design

- **Solved CS1 and CS2** (`solve_complex.solve_frozen_subject`, `solve_layered.solve_layered`):
  `rhythm_draw.draw_closing_durations` draws the fill from the mix over everything before the subject's last note,
  then appends the subject's own last value (which need not be a mix value — a subject may end on a dotted quaver).
  Since 2026-10-04 that pooled draw serves only a frame off the crotchet beat; on a crotchet beat the answering draw
  (`rhythm_answer`) closes the same way, through `cs_build_rhythm`'s close cut.
  `law_close.add_final_chord` binds the frame's last cell: its table admits, for each last note of the frozen
  subject (voice 0), the pitch-class tuples `closes` accepts over `closing_chords(key, home=the final slot's chord,
  subject_pc)`. The countersubject's sustain cap is lifted to the close where the close is longer than the
  window's longest note (`rhythm_draw.close_cap_cells`: an imported subject held past a semibreve). The layered solve
  ASSERTS its frozen CS1 closes with the subject -- its last value AND its final pair -- so a 2-voice frame swept
  before this change is refused, naming the re-sweep, never silently left without a triple.
- **The motion floor** (`subject_dcp_statement_gate.cs_meets_onsets_per_bar`, at least two countersubject attacks in
  every bar) does not judge a bar starting at or after the subject's last onset: that bar is the close, and a subject
  whose last note fills it would otherwise refuse every countersubject, CS1 and CS2 alike.
- **The constructed line countersubject** (`cs_build_rhythm.draw_rhythm`, `cs_build_compose`): the beat holding the
  subject's last onset draws the mine's own beat — attack count from the subject's row, pattern from that count's
  patterns, at their joint weight — CUT AT THE CLOSE: attacks before the close slot kept, the close struck, nothing
  after; every later beat holds. Cut, not filtered: Bach's mined beats never END on a beat's second semiquaver, so
  a filter gave a subject closing on a dotted quaver no pattern at all. `compose_countersubject` takes the allowed
  chords (`close_chords`, required) and refuses a draft whose final pair does not close on one of them, then draws
  again, as it refuses every other failed draft; the library's `cs_build_pairs.constructed_pairs` passes
  `closing_chords` for its frame's final chord and the subject's last note. The keep-moving obligation
  (`cs_build_motion`, #0498) is not judged on a half bar starting inside the subject's last note: that is the close,
  where the pair stands still together by construction.
- **Reach.** `compose_countersubject` is also the free counter-line an inversion entry sets against the inverted
  subject (`inversion_counter`, #0368), at compose time. It closes rhythmically the same way, and its final pair must
  be two different notes of SOME major or minor triad (`closing_triads()`): an entry inside a piece has no frame
  final chord for the home-or-IV rule to read. It changes pieces at compose time, today. The committed subject
  libraries predate the close and are re-swept whole — the 2-voice frames first, because the 3-voice layering reads
  their CS1.

## 4. What this does not address

- **The strettos.** A stretto's statements end on the subject's own last note, often the third or fifth, the
  follower alone and last; Bob heard every overlapping demo passage as hanging. No countersubject is involved,
  and the subject's final degree is a separate ruling.
- **The exchanges at the tenth and twelfth.** The close binds the HOME arrangement, and every octave re-voicing
  keeps it (the triple's combinations move whole octaves, so their pitch classes are the home ones). An exchange at
  the tenth or twelfth moves the countersubject by a third or a fifth, so its final vertical is not a close: a home
  third becomes an octave at the tenth, a home sixth a seventh at the twelfth. It cannot be one for a prize: with the
  home interval d (in diatonic steps), the octave, tenth and twelfth arrangements sound d, d + 2 and d + 4, and no d
  makes all three a third, fourth, fifth or sixth, so binding the exchanges too would remove every tenth-and-twelfth
  prize. In a piece an exchange runs on into the next entry, as Bach's statements do (§2).
- **How the close is approached.** The chord is ruled; the motion into it is only the surrounding laws' (no
  cadential formula is required — Bob heard some closes "reached flat-footedly").
- **Yield.** The rule narrows the final vertical of every fill; a unit that admits no closing countersubject
  yields no row, like any infeasible draw (#0076).

## 5. Refused — the demo LANDING (2026-09-30; do not re-propose)

Before the rule, the unfinished feel was attributed to the demo cutting each complex at its bar line (Bach's
texture never stops there). A landing was built: after every demo section whose lines end together on a bar line,
each voice struck one tonic-triad note on the next downbeat (bass on the root, leading tones rising, no parallel
perfects), held half a bar inside the gap. As an ear test, four WTC fugues' first three-voice complexes were cut
just before their own landing beat (BWV 847, 858, 864, 866): the operator heard Bach cut there as *"laggy"* too.
But with the landing added, our five demos still sounded laggy to him — all but the one whose lines already
ended together — and blind Bob refused both demos he read. The unfinished feel was the lines' ending, not the cut,
so the landing was deleted with its worktree. What it taught is §1's spine.
