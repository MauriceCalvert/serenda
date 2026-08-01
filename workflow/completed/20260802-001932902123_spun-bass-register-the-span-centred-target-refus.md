## 2026-08-02 (00:19) — Spun bass register: the span-centred target refused by the ear, the support clearance landed

The operator's span-centred target (#0229/#0244) was built exactly as ruled, measured over
36 pieces and the reported repro, and REFUSED on the blind ear.

Built: `_span_centre_lift` seats the chord root half the cell's net diatonic reach above the
register target, so the target names the SPAN's centre. Plus a second cut, because the seat
alone does not reach the notes -- `rotation_anchors` preferring the chord-tone anchors whose
whole statement stays inside the voice's planned band, an ordering and never a filter.

The numbers were good. Running lower-voice notes below the planning floor 220 -> 142 -> 8
over 36 pieces; the reported four semiquavers at MIDI 32/34 gone; hard faults unchanged at
23; 36/36 composing.

Bob, blind, on unlabelled A/B pairs, rejected it twice in the same words: "the section has no
foundation", "the exchange barely reads as an exchange", "the one place the bass register is
non-negotiable". His second pass named the mechanism -- the carrier swap is invertible
counterpoint and must invert at the DOUBLE octave, so the figure's lowest note per bar is the
real harmonic bass; seated a span-centre above its target it inverts at the seventh, lands in
the tenor, and the section is rootless. He named the opening's own B1/D2/E2/F2 as the
foundation the raised reading throws away -- below the planning floor this finding wanted to
enforce.

Both cuts reverted. The planning floor is now refused for the spun bass by BOTH routes: in
the reservation (an unprepared dissonance, previous session) and through the target (the ear).
`_fig_seat_window`'s docstring described the reverted experiment as if it had shipped; it
records both refusals now.

What did land is the mirror defect the same A/B exposed one voice up. Over a bass-led figure
the slow line only had to clear the figure's bar-extreme by a semitone (L004), so it sat a
tone above thirty-two re-articulations a bar -- "the two parts stop being two things", "a
shape you can see and cannot hear". The seat already declares the intent
(_BASS_LED_SUPPORT_LIFT, "clear of the low figure, not hugging just above it") but the seat
only AIMS and the note is chosen in figuration_spun_support, which never asked. A minor sixth
of clearance is now a ranking term there, below consonance, never a filter.

The interval is the ear's, not a tuning: gaps of 1, 2 and 5 semitones rejected in the A/B,
8 accepted without comment. An octave was tried FIRST and refused on the same evidence -- it
lifts lines that were already clear, breaking a descending sequence at its seam and spending
the piece's ceiling mid-episode. 6 of 36 pieces move, all bass-led; hard faults unchanged;
the piece whose descent Bob preferred is byte-identical.

Both findings stay OPEN. Every route to the spun bass register except one has now been built
and refused, and the one left is #0229's own item 2: a planner-stamped per-bar trajectory.
The accessor has been wired since the previous session and nothing has ever stamped one, so
it returns the module constant every time. #0244's trace says why that is the right shape --
the four low notes are a DRIFT down the falling-fifths circle, not a height, and no single
target can answer a drift. That needs an operator decision; it is a planner build.

Pre-existing and unrelated: tests/variation_ground_test.py::check_passacaglia_uses_a_distinct
_bass_ground is red on master (expects ground (1,4,7,5), gets (1,7,6,5)).
