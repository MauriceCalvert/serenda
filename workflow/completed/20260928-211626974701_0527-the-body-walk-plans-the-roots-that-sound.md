## 2026-09-28 (21:16) — #0527: the body walk plans the roots that sound

#0527 implemented on `s/f0527-tail-roots` (uncommitted, awaiting the operator's commit approval).

The device-schedule body walk now plans the roots that SOUND: its state is the sounding pitch class and its
run/alternation laws compare root sets across key seams (a minor 6/7 carries the #0360 raise); every bar a later
pass fixes -- the final prep's V/V then V, each voiced seam pivot, the gather's arc -- reaches the walk first as a
`FixedRoot` through the predicate its pass fires on; the bar before the final V/V obeys an approach law (I/iii/vi,
i/III); closes are drawn to fit; the gather's bars are authored (no prep, no pivot arrival); a guard refuses a grid
that does not sound its plan. A completion lookahead keeps a minor-home walk from cornering itself before the V/V
(Am seeds 320/453; 20,000 walks clean).

Gates: targeted tests 1156 passed (72 files); lawcheck clean, M008 measured (phrase_plan 80/80); other genres
byte-identical (15/15). Confirming compose, prelude + toccata_prelude seeds 1-30: repeated-root barlines outside the
gather hold 32 -> 0; G/1 and G/20 errors gone; P3-P7 held exactly. P2 refuted by ONE new error, toccata F/10 b10
`literal_repeat`: the leaping bass's standing two-pitch-class ping-pong (`spun_leapbass._strike_order` ranks from
the previous strike only), 17 such runs on master seeds 1-30 and 32 on 31-90, never in BWV 850 (movement 1569:
long bass alternations are octave bounces only). Bob blind 2/7 FIT -- Bb/1 and 006, the two the operator approved;
Chaz: none of 54 faults has its mechanism in the new code (31 pre-existing, 23 standing mechanisms re-triggered by
new roots). Record: prelude_break_plan.md S5.3, the #0527 note.
