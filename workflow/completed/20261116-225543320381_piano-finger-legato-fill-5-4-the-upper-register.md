## 2026-11-16 (22:55) — piano finger legato: fill 5/4, the upper register no longer plucked

Operator: the piano's upper register sounded "like a harp", worsening with pitch, on every piano patch tried (VCSL
Steinway B, VCSL Kawai, a scratch Salamander flat copy) -- "the player lifts his finger too quickly".

Ruled out by measurement: the fx chain (Sforzando only), the tuned patch copy (groups, releases, pedal
conditions intact), the key map (every key plays its own pitch's sample), the temperament (certificate A4 414.5,
slopes 1.000), the damper-release samples (44-52 dB under the notes). A raw render (library SFZ, no reverb, no
normalise) kept the fault. A probe showed the render plays each held sample faithfully to note-off; the decay that
grows with pitch is the piano's own (Steinway C2 -7 dB at 0.5 s, C6 -29 dB), and the notes were released at 0.78-0.90
of their gap, so a high note had decayed to its attack when the damper fell.

A/B for the ear: legato to the next onset (AB2) still harp; legato + pedal per bar (AB3) and a finger pedal (AB9)
"lots of ringing"; an 80 ms key overlap (AB8) "much better, close to piano". AB8 measured as a median 1.26 x the gap.

Fix, data only, the existing fill-above-1 mechanism: data/humanisation/mix/piano.yaml default and legato fill 0.9 /
1.0 -> 5/4; data/consorts/piano.yaml duck default_fill 1.0 -> 5/4 (the following hand too). An adjacent repeat
still releases at its re-attack. Confirmed on the compose route (invention D seed 2, consort piano): median gate
0.90 -> 1.25, 97% of notes on the Steinway's mf layer (the 3% below are ducked notes, velocity_trim 6), notes
identical to the prior piano compose. Delivered d:\downloads\serenda\invention_D_2_piano_consort\.

Not changed: the instrument profile's gates -- the baroque style's default_gate 0.68 wins over them, and on the
compose route the fill sets the length. tools/humanise_midi.py applies no mix fills, so its piano auditions stay
detached. Operator ruling: stay on the Steinway; the Salamander clone on P: is unused.
