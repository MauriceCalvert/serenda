## 2026-09-16 (14:14) — #0410 dwell lane and refusal built, ear-gated

**#0410 built on `s/f0410-dwell-apex`, ear-gated -- the woven dwell holds between its weaving pair, under its apex.**

Corpus first (`tools/mine_sinfonia_dwell.py`, 303 inner-voice holds under two weaving voices in the 15
sinfonias): a hold of a dotted crotchet or more starts under the treble in 129 of 129 cases and never under
the bass (0 of 303 at any instant); it sits a median 10 semitones under its voice's top note; the line moves
into it by at most an octave (302 of 302).

Built: `weave_dwell.dwell_lane` / `dwell_candidates` / `dwell_note` -- the dwell's lane runs from the lower
weaving voice's attack to the upper's, capped by the planned apex; consecutive dwells of one device lie within
an octave; a copy with no lawful gate-clean dwell refuses its march model or stretto delay (None) instead of
playing without its middle voice (the pre-existing silent rest).

One confirming batch, same checkout: Example A and `prize_Am_1013_08` byte-identical; the flute_harpsichord
repro loses every dwell above the apex (6 -> 0) or above the flute (8 -> 0), its largest step between copies
falls 26 -> 9, flute under the right hand 6.94 -> 3.88 whole-notes, 0 errors; `prize_C_1010_13` and
`prize_C_1022_24` change at the refused episodes. MISSED prediction (hard stop, no iteration): bars 1-4 were
not byte-identical -- rest-pass clip moves in the C anchors, and the repro's bar-4 statement took its first
candidate once a following march cleared its seam.

Bob (isolated): not fit, for faults outside this change; the middle voice no longer rises over the lead, but
"has no line of its own" -- its dwells hug the lane's floor while its entries seat at the apex -> filed #0430.
Blind harpsichord A/B of the two changed anchors and the repro: `d:\downloads\serenda\f0410_dwell_ab`.
