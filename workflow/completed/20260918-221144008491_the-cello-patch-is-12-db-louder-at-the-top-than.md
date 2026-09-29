## 2026-09-18 (22:11) — The cello patch is 12 dB louder at the top than at the bottom

Operator on the keyswitch render: *"you're trying to separate the voices by making the soprano
half louder"*, and on the other: *"still electronic upper strings"*. Measured. He is hearing the
patch, not the mix.

**The MIDI asks for almost nothing.** Mean dynamic level by string in both renders: C +0.0, G
+0.3, D +0.3, A +1.0 dB; pitch against level r = +0.23, +0.6 dB per octave. The humanisation's
contour term is not what he is hearing.

**The PATCH answers one CC1 with wildly different levels by register.** A-weighted loudness of
each sample plus the `volume=` trim the patch applies to it:

    SUSTAIN layer (the `sustain_only` render)
      keys 36-42  2_Gb    +0.0 dB      keys 58-61  4_C    +6.6 dB
      keys 43-46  2_A     +3.4 dB      keys 62-64  4_Eb   +6.0 dB
      keys 47-50  3_Db    +3.4 dB      keys 65-68  4_G   +12.1 dB
      keys 51-54  3_F     +3.8 dB      keys 69-81  4_Bb   +6.8 dB
      keys 55-57  3_A     +5.0 dB      spread: 12.1 dB

    STACCATO layer (the `staccato_samples` render): one group `volume=-50` and NO per-region
    trim at all, so the sample IS the level -- 9.7 dB spread, the A-string notes averaging
    +3.7 dB over the rest, e4 +6.9, c5 +4.8.

So the top of the instrument speaks up to 12 dB louder than the bottom for the same dynamic. The
F4-G#4 region is the worst: its sample is already +2.2 dB and the patch trims it -30.0 where every
neighbour gets -36.5. That is the "soprano half louder" exactly, and it is also why a compound
melody cannot balance -- the bass anchor is fighting a 5-12 dB handicap.

**Provenance, which explains how it got that way** (his question, "University of Iowa samples"?):
the patch header says so itself -- the staccato layer is *"built from a blending of Iowa and
NoBudget Orchestra solo cello samples"*, crediting University of Iowa Electronic Music Studios.
So our cello is two different recordings spliced by articulation: NoBudget sustains (nine samples
stretched over the range, looped vibrato, the A-string ones recorded as 560 ms swells) and Iowa
staccatos (one per diatonic step c2-c5, two round robins, real attacks). The two sets were never
level-matched to each other, and within the staccato set the notes were never level-matched at all.

**The fix is the one we already own.** Since #0469 the render loads a GENERATED copy of the patch,
tuned key by key to Werckmeister III, and refuses any patch that is not exactly that copy. The
same generator can carry a measured per-key `volume=` trim, so one CC1 gives one level across the
range -- which is what the VPO author did by hand for the sustain set (-35 to -37.5) and never did
for the staccato set. Then register balance becomes a musical decision instead of an artifact of
which note happened to be recorded loudest. Cost: a measuring tool, the trims as committed data,
the patch writer, and re-certifying the consort's temperament certificate (it hashes the patch
files). Not started -- his call.
