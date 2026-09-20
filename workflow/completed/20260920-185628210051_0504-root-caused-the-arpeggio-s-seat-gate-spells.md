## 2026-09-20 (18:56) — 0504 root-caused -- the arpeggio's seat gate spells a secondary dominant minor

Traced, measured, NOT fixed -- and the finding's own fix sketch was pointing at the wrong
module, which is the main result.

#0504 said to look at `episode_planner_octaves._assign_octaves` calling `nearest_register_octave`
without its `compass` argument. The seat is not chosen there at all. A `plain certified arpeggio`
is seated by `render_certified_arpeggio` through `rank_seated_refusing` ->
`certify_slice.seat_faults` -> `check_piece` with the actuators' real compasses, and `range` is
in `_SEAT_HARD_KINDS`. The gate is present, correctly wired, and it passed this seat.

IT PASSED BECAUSE IT JUDGED A DIFFERENT NOTE. Instrumenting the winning candidate at the repro's
rep (invention C/1009, episode bars 36-37, device=dominant_prep, rep onset 35), voice 0's first
four notes:

  seat gate realised   86, 89, 86, 81      compass (53, 89)
  piece rendered       86, 90, 86, 81

The slot is V/V -- a D MAJOR chord in C. The candidate is built in DEGREES (`_chord_at` returns
`scale.index(slot.root_pc) + 1`), so the chord is "degree 2" and its third is degree 4 = F, and
`realise_statement_voices` spells that in the plain key: F natural, 89, exactly ON the ceiling, no
fault. The renderer applies the slot's raised natural and sounds F#, 90, one over.

So the arpeggio's model of the chord is D MINOR while the piece sounds D MAJOR. The range error is
the visible symptom; every other check the seat gate runs -- parallels, dissonance, masked
resolution -- is judged on the same mis-spelled surface wherever a grid chord carries a raised
natural. Severity raised low -> medium on that.

`_all_slots_diatonic` does not see it: off a modulating episode it is called `whole_chord=False`
and tests only that the chord's ROOT is diatonic. D is; its third is not.

WHY I DID NOT SHIP THE FIX. `realise_statement_voices` already takes the mechanism -- an optional
fifth element per voice, `alterations`, documented byte-identical when absent. But the candidates
are built by `counterpoint.arpeggiate.arpeggio_dovetail_candidates`, which works purely in degrees
and receives only `chord_at: (onset) -> (degree, slot_start)`; the pitch classes, and so
`raised_natural_pcs`, never reach it. Threading the alteration changes that contract and every
SliceVoice construction site in a module the certified-EXCHANGE path shares -- a blast radius
across every secondary-dominant episode in every imitative genre, which is not a findings-drain
decision to take unattended.

Two narrower routes were considered and are recorded as REJECTED in the finding so they are not
re-proposed: a one-semitone compass margin (a magic number for something that is not about
margins), and `whole_chord=True` always (it removes the symptom by removing the music -- every
secondary-dominant rep would decline the arpeggio, and the arpeggio the RENDERER spells is
correct; only the gate's copy is wrong).

Also recorded, separately: #0472's first repro no longer fires. `invention Dm, 2-bar, seed 1000`,
the row that finding calls "reproduces on master", composes clean on `de0bf2cb` -- 37 bars, 0
errors, no crossing. #0481, #0490, W1/W2 and #0505 have all moved the geometry since, which is the
sensitivity that finding already documents. It has no live repro today; whoever takes it must
sweep for one on the tip rather than work from its table.
