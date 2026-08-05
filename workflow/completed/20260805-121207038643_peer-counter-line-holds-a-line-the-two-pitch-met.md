## 2026-08-05 (12:12) — Peer counter-line holds a LINE -- the two-pitch metronome is gone; identity is now the binding fault

Campaign 8 item 6, the peer's ranking key. Bob's blind read this morning called the second
voice "not a companion, a pitched metronome" -- B-C-B-C, F-E-F-E for twenty bars. Root cause
confirmed by reading _ranked_peer_positions: every objective is local to ONE onset and `step`
is MINIMISED, with `prev` itself a candidate. So a strong beat whose previous note is
consonant and clear takes step 0, the weak 8th steps one away (melodic prefers a real 2nd),
and the next strong beat minimises straight back onto the note it just left. Two pitches, by
construction. Nothing in the module held a contour, a phrase shape, or a direction.

FIX: a direction-persistence term (prev_dir) -- prefer continuing the peer's OWN previous
direction. It is deliberately a TIE-BREAK, ranked under the metric primary and under the
#0264 clearance, so it can never make a strong beat dissonant or push the peer onto the
figure; it only chooses among candidates the texture already accepts. Bounded by the existing
_PEER_BAND, and scoped WITHIN the bar (restarted per bar), so no cross-bar state is threaded
and no signature changed.

MEASURED on the two pieces, voice-bars with only TWO distinct pitches, and the mean longest
same-direction run:
  C/1000   7 two-pitch bars -> 0    run 1.90 -> 2.47
  G/1002   6 two-pitch bars -> 2    run 1.95 -> 2.64
Note counts unchanged (the peer's rhythm table is untouched), 0 errors both.

BOB, BLIND, RE-JUDGED: still fit_to_audition FALSE on both, but the second-voice fault has
MOVED and that is the result. He now grants real lines and quotes them -- C/1000 bar 5
"B4 C5 D5 E5 B5 C6 B5 A5", bar 13, bar 17, "all genuine ascents"; G/1002 bar 28, bar 35,
"real descending lines, not pedal-thumping or broken-chord filler, and I will grant that
much". The oscillation is gone by his own ear. What he names instead is the layer beneath:
"it holds a line, but never a voice -- it has shape without identity", "it owns no material",
no answer, no stretto, no motif of its own. That is vocabulary, not contour, and it is
exactly the unwired `conversation` section of the mined gesture_grammar.yaml -- so the ear
independently confirms the ordering: the ranking key had to be fixed before wiring the
conversation vocabulary would mean anything.

TWO THINGS BOB CAUGHT THAT ARE WORTH RECORDING.

(1) He heard the peer's period-4 rhythm table from the ear side: "metronomic four-bar
periodicity -- bars 6, 10, 14, 18 drop to plain quarters exactly every fourth bar ... a loop
the listener can count". That is _PEER_RHYTHMS cycled by bar index, and it corroborates
campaign 8 item 5's mechanism perceptually.

(2) He called MY OWN diminution wave a graft: C/1000 bars 25-26, "an unearned cadenza ...
thirty-second notes appear for the first and only time in the piece ... neither prepared nor
returned to; it reads as a graft." The placement law is not wrong -- the wave sits where the
corpus says, at the tonal far point. The problem is that this engine's far point is at 89% of
the span, two bars from the end, because the key journey has exactly one late departure. A
climax device placed correctly against a degenerate key journey lands as a cadenza. Same root
as everything else: gate 1.

Tests: 105 passed, 1 failed across the surface sharing this code path -- the failure is the
deliberately red check_prelude_arch_spin_does_not_repeat_bars_verbatim, red at HEAD too.

NOT COMMITTED: this is an ear-gated texture change reaching all six device_schedule genres,
which the standing ruling says the operator's ear gates, not Bob's.
