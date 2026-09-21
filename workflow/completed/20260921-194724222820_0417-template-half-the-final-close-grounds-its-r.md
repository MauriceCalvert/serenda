## 2026-09-21 (19:47) — #0417 template half: the final close grounds its ROOT, not its first note

#0417, the template half. `_FINAL_BASS_DROP`'s own comment has always said it is how far below the
soprano's closing register the final "grounds its bass ROOT". The code aimed it at `assign_octaves`'s
FIRST note -- the pre-dominant, degree 4 or 2 in every final clausula, never the root -- and widened
the bass register down to the instrument floor to make room for it. The root then landed wherever the
greedy forward walk left it, ABOVE its own approach, so the close never grounded: it plunged to its
lowest note on the pre-dominant and climbed back out to its tonic. sarabande Am/1000: C4 -> D2 E2 A2,
where the tonic A2 was already sitting exactly ON the body's floor and the two notes under it were
the whole fault.

Now: `assign_octaves` gains `last_target` (the last degree takes the octave nearest that pitch, not
nearest its predecessor -- additive, every existing caller walks byte-identically); the FINAL branch
seats the ROOT at `sop_last - _FINAL_BASS_DROP` and floors the close's register at it; and the window
it is seated in is the fitted arc band, not the compass. `bass_inst.sounding_low` leaves this path
entirely -- the finding's own words, "the instrument floor, which is not a musical bound at all".

Census, 130 pieces (8 genre/key families x 10 seeds), before and after: error-clean 115/130 both
ways, 20 faults both ways, no piece gained or lost one. Over the 80 dances: the final bass ENDING
NOTE moved in 0 of 80 -- only the approach comes out of the cellar -- while the seam median went -10
-> +2 (Bach -1), octave-or-worse drops 17/80 -> 0/80, drops past Bach's own minimum of -19 17/80 ->
0/80, and `under_floor` past his maximum of +7 1/80 -> 0/80. Blind Bob, two of them, on the question this
finding asks: *"Register of the ending -- yes, coherent. Ends on A2, the piece's floor ...
Ending on the floor for the final tonic is correct"*, and of the close itself *"the last three
moves are textbook; iv-V-i with a falling fifth into the tonic is exactly right"*. He refuses
both pieces, and for the same fault in both, which is not this one: *"the lower part is not a
second voice ... it strikes the bar's root three times a bar in 22 of 32 bars"* -- #0389,
verbatim, down to its own wording. He does name the residual lurch at the joint (-10 here,
against the -22 this finding was filed for) and puts its cause where the measurement does: on
the BODY's last bass note, *"a leap downward out of a note it had no business climbing to ...
it buys nothing an A3 would not have given"*. That is #0389's second symptom, also verbatim:
*"a bass that sinks to the bottom of the compass and then has to leap back"*. He also named
#0416's +11 unprompted, and read both sevenths as one root: *"the chord tone was chosen and the
octave was not -- the cadential joint is assembled from harmony, so the line is free to land
anywhere"*.

Two dead ends the census killed, recorded in the finding so they are not re-proposed: measuring the
drop from `sop_min` (a descent clausula that dips before its final leap then grounds an octave under
its own tonic -- 20 of 80 gained a `masked_resolution`), and seating the root in the compass window
rather than the planned band (10 of 80, same fault).

#0417 stays OPEN. Its retrieved half was built and REVERTED, because the census showed the mechanism
is wrong. The floor IS a plan-time quantity after all -- the solved register script's own per-bar
window lows over the body, which track the realised body floor to ~3 semitones where the frame's
`home` band misses by 7-16 -- but handing it to `_octave_shift`'s bass-floor safety fires and is then
discarded: on invention C/1009 the safety raises the shift 0 -> 12 and `shared_seat_shifts` reports
the legal set as `(0,)`, so #0481's clamp puts it straight back. That gesture spans MIDI 31-84 across
its two lines in a 29-89 compass and the two-voice frame moves as ONE body, so exactly one seat
exists. On the pieces it COULD move it moved the wrong ones: eleven already-compliant preludes,
toccata preludes and inventions rose a whole octave and not one offender changed. The retrieved
half's root is therefore the DRAW, not the seat -- and the final is drawn in `plan_spine`, two stages
before the register script that states the floor exists. That ordering is the design work owed.

#0416 also stays OPEN, traced one level deeper. Its medial stamp is seated in the arc's APEX band --
`register_target` returns (72, 80) at the medial bar in all six genre/key probes against (65, 73) at
the final -- while the gait body is anchored on GAIT_MELODY_TARGET_MIDI 67 and
FIGURATION_LOWER_TARGET_MIDI 52, constants, not the arc. In that band the leading tone has exactly
one octave available (D5 in Em, F#5 in G) and the note before it is the span's own register base (E4,
G4), which is the +11 in 78 of 80. Three dead ends measured and written into the finding: seating by
the arrival note alone reproduces [74, 76] exactly because the band admits nothing else; moving every
cadence to the piece's CLOSING band fixes C major and not A minor, and is right only for a gait-bodied
genre since an imitative body is seated from that same arc band; and the band cannot be recentred on
the genre's own register without also moving the final's soprano, which on a C-major descent clausula
drops its arrival from C5 to C4 and takes the bass grounding down with it. The shape that works is
written out with predicted pitches: the model states its body's register centre (the periodic model
already builds its own cadence specs, so it is three files) and `_octaves_for` recentres the arc band
on it, keeping the arc's width -- the arc states the SHAPE, the genre's body states WHERE. It is
coupled to the `_DESCENT_TEMPLATES` seating and moves every dance's final soprano, so it is ear-gated
and its own session.
