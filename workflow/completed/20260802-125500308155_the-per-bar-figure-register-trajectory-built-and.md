## 2026-08-02 (12:55) — The per-bar figure register trajectory: built, and its ceiling measured

#0229's last route is built, and the answer is a measured refusal with two new findings under it.

BUILT (branch s/figreg-trajectory, uncommitted)
  planner/figure_register_trajectory.py -- the per-bar figure register. Among the octaves that
  seat the figure in compass AND sit within +-7 st of its role target, take the one nearest the
  PREVIOUS bar's. It states an EXACT root MIDI, so voice_base_pos has a zero-distance winner and
  no choice left: the octave is the planner's (L025). Absolute-bar indexed, so continuity across
  span boundaries is structural. device_schedule_model and prelude_arch each call
  stamp_figure_register once (A007).
  _thread_bar_octave DELETED (#0229 item 1) and its check_l025 exemption removed, so
  figuration_spun_bar.py is now scanned like any other file. _DEVELOP_SEAT_LIFT moved into the
  plan as _DEVELOP_HOME_LIFT (item 3), guarded by an assert in the seat.
  _skeleton.octave_seats -- the seat's complete choice set, which _find_octave argmins over and
  the planner walks. One enumeration, so plan and seat cannot disagree about what was available.

THE CORPUS FACT (49 WTC preludes in canonical.db vs 35 of ours)
  median |delta register| per bar   Bach 2.46   ours 4.06
  P(octave event)                        0.148        0.279 (and 1.65:1 DOWNWARD; Bach symmetric)
  sd / reach of the per-bar centre   3.85/12.93   3.62/13.01  <-- IDENTICAL
  The BAND was never wrong. Height was never the defect, which is why the planning floor, the
  span-centred target and raising the constant all measured clean and were all refused by the ear.

THE CEILING (874 spun bars, 36 pieces, on the seat's own chosen root)
  argmin to a constant (was shipped)   median 5.00  P(oct) 0.329  home spread 4.85
  planned, leash +-7 (shipped here)    median 5.00  P(oct) 0.314  home spread 4.95
  OPTIMAL, global lookahead, NO leash  median 5.00  P(oct) 0.176  home spread 7.93
  The median is 5.00 at every setting AND under the global optimum, because 5 semitones IS the
  falling-fifths root motion and the figure is anchored at the chord ROOT. Re-octaving turns a
  5-st step into a 7-st one, never into a 2-st one. The one thing the lever buys -- Bach's
  octave-event rate -- costs a home spread of 7.93, which is the span-centred seat Bob already
  refused, reached from the other direction. Two seats fall inside the leash on only 15.2% of bars.

COMPOSE (36 pieces, predicted before it was run, no surprise)
  36/36 composing against master's 35/36 -- the SpunSuspension MIDI-97 crash on C/1000 was the
  rosalia exhausting _MAX_OCTAVE_WRAPS and a planned anchor removes it, exactly as #0229 predicted.
  Hard errors 1 -> 0. Running notes below MIDI 41: 84 -> 63; lowest 31 -> 33. Emitted register
  statistic essentially unmoved (median 4.06 -> 4.00). 32 of 35 comparable pieces moved notes.
  FOLLOW-ON FAULT, reported not chased: 4 new exposed_second warnings, every one on a DEVELOP
  span, so the _DEVELOP_SEAT_LIFT move spawned them; unprepared_dissonance 22 -> 25.

BOB, BLIND, 2 OF 3 TO THE BRANCH
  He was given three unlabelled A/B pairs, orientation shuffled, and nothing else. Kept the branch
  on Dm/1000 ("the close one") and wtc_prelude F/1001 ("isn't close at all"); kept master on
  G/1000. His own summary: "the reading I kept, every time, is the one where register moves in
  SPANS and the one I threw away is the one where it moves PER BAR" -- and he named master's
  per-bar argmin from the notes alone, "an octave up and down and up in three consecutive bars,
  which is a mechanism showing through the music".
  The largest win is where the change was not aimed: on F/1001 the bass-led SPIN's exposed held
  line goes from wandering in a fifth-wide band to climbing an octave to the piece's apex, because
  the support seats against the figure.
  He also confirmed the follow-on fault blind, without being told of it -- G/1000 bar 15, "two
  semitones, sustained" between the hands, the same bar the checker flags.

TWO NEW FINDINGS
  #0251 -- the figure is anchored at the chord ROOT, so its register steps by the harmony's own
  fifths. That is the 2.46-vs-5.00 and no register target can reach it. Bach re-voices a held
  chord by step; we transpose an invariant cell bodily.
  #0252 -- _bar_bases picks the figure's octave and the support's octave independently, three
  lines apart, so the hands can land 2 semitones apart and hold. Bob found it blind in BOTH
  readings, so it is a standing seat defect, not this cut's regression.

FINDINGS UPDATED
  #0229 fix-direction items 1, 2 and 3 implemented in full; the route recorded as the sixth
  refusal with the ceiling table. #0244's own repro is byte-UNCHANGED and the reason is measured:
  its drift is a five-semitone within-octave excursion, which sits inside any leash wide enough to
  offer a choice, so continuity preserves it by contract. #0246's registral climb is blocked by
  ARITHMETIC not by the missing trajectory -- the pedal figure reserves its full 9-step ladder
  above the root against the RH ceiling of 89, so a base-octave climb exists in 4 keys of 12 and in
  three keys the compass admits exactly ONE seat; the pedal family was deliberately not wired.
  #0207 phase 2 now has its register seam plus the ceiling on what that carrier can carry:
  registral ascent is available as a deliberate octave EVENT at a form point, not as a smooth ramp.

CHECKS
  382 targeted checks green (figuration / spun / prelude / device / register / seat / pedal /
  variety), including 13 new falsifiable ones. One of those caught a real error in its own first
  draft: it asserted "no bar seam leaps more than an octave" and reported the CARRIER SWAP as a
  defect, which is the one place the register must leap. lawcheck clean on every touched file;
  validate.py OK on 245 findings.

NOT DONE, DELIBERATELY
  The arc is not driven from the trajectory (#0207 phase 2): with two carriers moving a flat
  outcome cannot be attributed, which is that finding's own reasoning. The pedal family is not
  wired to fig_register_target: both available routes are measured no-ops.
