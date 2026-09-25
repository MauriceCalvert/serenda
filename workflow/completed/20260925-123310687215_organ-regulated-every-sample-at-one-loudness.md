## 2026-09-25 (12:33) — Organ regulated: every sample at one loudness

Operator, on organ_top_keys_C6-C7: "the high notes are very quiet compared to the bass drone".

Measured (every key 36-96 rendered alone, dry, unnormalised, BS.1770 loudness): the Renaissance Organ spread 6.7 dB across its keys, the top octave (86-96) at -25.6 LUFS against the drone's C3 at -20.6, and +-2-3 dB bumps between neighbouring samples. The pitched-up keys 90-96 were exactly as loud as the E6 they copy: the extension was not the cause, the sample set's levels were.

The organ plays each sample velocity-flat at its volume=, so the sample's loudness plus volume= is the key's loudness: checked offline against the render, a constant 8.9 dB offset with 0.46 dB scatter, and pan-neutral (the hands pan opposite ways). publisher.sfz_regulate + tools/regulate_sfz.py write "Renaissance Organ - Full (up to key 96) (regulated).sfz", every sample's volume= moved to the rank's median (trims -3.1..+3.3 dB). The SFZ parser moved out of sfz_extend into publisher.sfz_blocks, shared; the harpsichord's generated copy still reproduces byte for byte. organ.rpp repointed, re-certified.

Predicted then measured: spread 6.7 -> 1.7 dB (sd 1.72 -> 0.45), C3 -20.6 -> -23.3, top keys -25.6 -> -22.6. Renders: d:/downloads/serenda/organ_reverb_fix/ (organ_top_keys_C6-C7_regulated, 006 prelude regulated).
