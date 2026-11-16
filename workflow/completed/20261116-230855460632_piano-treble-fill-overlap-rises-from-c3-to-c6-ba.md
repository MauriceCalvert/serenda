## 2026-11-16 (23:08) — piano treble fill: overlap rises from C3 to C6, base 50 ms, reverb 0.15

Supersedes the values of the "piano finger legato: fill 5/4" entry the same day; the operator tuned on by ear.

1. "still a bit plinky > c4" at a uniform 5/4. Of a fill rising with pitch (5/4 at C4 to 7/4 at C6) and a uniform
   3/2 he chose the rise, then "a bit stronger" (to 2 at C6), then "start the effect at c3, reduce overlap to 50ms".
   Built as an instrument-mix setting, not a MIDI edit: treble_fill {from_key, to_key, fill}
   (src/mix/mix_treble_fill.py), read in exordium_played_length._performed_note between the role's fill and the
   player's shaping. Only a connecting fill (> 1) rises; a detached fill is untouched; the repeat-pitch ceiling still
   applies after it; a rise from a fill above the block's is refused. Piano: {48, 84, 2}.
2. Base overlap 50 ms: a fill is proportional to the gap, so 1.16 (52 ms on the auditioned invention's eighth at 93
   bpm, 26 ms on a sixteenth) in data/humanisation/mix/piano.yaml (default, legato) and the piano consort's duck.
3. "too much reverb": the piano consort's send 0.25 -> 0.15 per hand (the plucked keyboards keep 0.25).

Measured on invention D seed 2, consort piano (notes identical throughout): median gate by register 1.18 (<= C4),
1.48 (C#4-F#4), 1.60 (G4-C5), 1.74 (C#5-F#5), 1.88 (G5-C6), 2.00 (above). Delivered
d:\downloads\serenda\invention_D_2_piano_consort\ (invention_D_2.flac = the final; ABa-ABe the steps). Tests:
tests/treble_fill_test.py (19, must-rejects included). Docs: data/humanisation/mix/_readme.md, src/mix/_readme.md,
docs/Tier4_Specs/render_mix.md S1.
