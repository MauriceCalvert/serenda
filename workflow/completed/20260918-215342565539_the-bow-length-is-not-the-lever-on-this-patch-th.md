## 2026-09-18 (21:53) — The bow: length is not the lever on this patch -- the ring is

Operator ear, three rounds in one evening on the solo-cello prelude (F, seed 1001).

**Round 1** (`D:\Downloads\serenda\cello_prelude`): *"the attacks are ok but it's a bit too
staccato, i don't hear the bow changing strings when playing broken chords. it needs to be more
like rostropovitch"*.

**Round 2** (my fix: fast notes no longer labelled staccato, every crossing ringing): *"mushy.
the bass string is barely acceptable, the other strings sound like an electronic synthesiser"*.

**Round 3** (ring only where the bow crosses UP, legato/tenuto cut to the violin's numbers):
*"no change. lowest string is barely cello, other strings are electronic. cello_prelude was
better (but higher strings still synthetic) revert to that but just add ringing and
sophistication"*.

**What the ear found that the analysis had not.** Lengthening the notes is what made it
electronic, and it is the sample library, not the articulation: this patch's sustain is a LOOPED
VIBRATO recording (`NoBudgetOrch/SoloCello/Vibrato`, nine samples stretched over the range, one
covering the whole octave above A4, `pitch_random=12` on top, no non-vibrato set). Its recorded
ATTACK is the part that sounds like a cello; every millisecond of held note is more loop. Short
strokes hide it, long ones expose it, and the lowest string tolerates it longest because its
samples carry the most harmonic content -- exactly the ranking he reported, twice. So on this
library note length is not the expressive lever, and reaching for it makes the instrument sound
LESS real. Written into `bowed_string_dynamics.md` section 8.1, where the opposite conclusion had
been recorded an hour earlier.

**Reverted**: `fast_note_staccato` (the profile field, the label-rule threading, its tests and
docs) is gone entire -- the cello was its only consumer and the ear refused it; the cello mix's
legato/tenuto go back to 0.95/0.98.

**Kept, and it is the whole delivery**: `string_ring: 1.5` on the cello mix, firing only where
the bow crosses UP, so the bass note sounds under the figure above it. 197 rings in the piece,
2.3 a bar, none above G3. Against a line of 0.38 dabs it is now the ONLY thing that sustains,
which is what makes it audible as a second voice. Ringing every crossing (440, 307 of them on the
top two strings) was the mush: two sustained upper notes a few cents apart beat against each
other, which is chorus, which is the synthetic tell.

**Sophistication, as far as it goes today**: the render he judged in round 1 carried NO dynamic
curve at all (finding #0486 -- composing without `--target` silently disables the moving-CC
guard). This one rides CC1 through `--humanise cello/cantabile`, the style written in 2026-07-12
for the bowed singing line and which nothing selects: realised span 31 of 127 steps = 8.3 dB,
against 15 (4.0 dB) under `baroque` and 0 in round 1. Velocities 55-93 where round 1 had 63-86.

**Two defects found while reaching for more, both filed rather than shipped.** #0487: the consort
phrasing pass tests for "a real rest follows" against the HUMANISED duration, so past ~0.45
`humanisation_intensity` an ordinary shortened note reads as a rest and skips the mix entirely --
measured at 0.6, two thirds of the piece never reached the mix and the ring fired 66 times
instead of 197. That is why `humanisation_intensity` is HELD at 0.4 with the reason recorded in
the genre file; it is the lever that would take the dynamic ride to 12.9 dB. #0488: the mix
replaces the humanised length with one of four `fill` values, so 530 of 1003 notes play at one
identical length and the whole articulation model (metric lift, phrase breath, leap detachment)
never reaches a consort render. The two want deciding together, by ear, in their own session.

Confirmed once, as predicted: 88 bars, 1003 notes, 0 errors, 0 warnings, 530 notes at 0.38, 255 at
0.97-0.98, 197 at 1.5, one note bypassed, 0 stolen notes, CC1 span 31. Delivered to
`d:\downloads\serenda\cello_bow\`.
