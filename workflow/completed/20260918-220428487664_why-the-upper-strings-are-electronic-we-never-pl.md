## 2026-09-18 (22:04) — Why the upper strings are electronic: we never played the library's short-bow cello

Operator, on the reverted render: *"ligature much better but the upper strings still are
electronic, why is this?"*. Measured from the samples on disk rather than reasoned about.

**The sustain samples of the upper register have no bow attack.** Measuring each of the nine
`NoBudgetOrch/SoloCello/Vibrato` samples the patch maps (10%->90% rise, and the >4 kHz energy in
the first 40 ms against the same band in the note's body -- the bow's scratch):

    sample        plays    attack   bow bite
    2_Gb-PB       36-42     97 ms    +5.9 dB
    2_A-PB        43-46     60 ms    +7.1 dB
    3_Db-PB       47-50    131 ms    +1.4 dB
    3_F-PB        51-54    255 ms   +11.9 dB
    3_A-PB        55-57    580 ms    -5.2 dB
    4_C-PB        58-61    111 ms    +6.9 dB
    4_Eb-PB       62-64     97 ms    -5.0 dB
    4_G-PB        65-68    559 ms    -1.2 dB
    4_Bb-PB       69-81    563 ms    +0.4 dB

The three samples covering most of the A string were recorded as half-second SWELLS with no
transient at all. The prelude's median note up there is 95-100 ms, so what sounds is the first
sixth of a slow fade-in: a soft pitched blip. A note with no attack transient and a steady
periodic body is, acoustically, a synthesiser note -- the ear names an instrument from its
attack. The C and G string samples speak in 60-97 ms with a real +6 to +12 dB scratch, which is
exactly the ranking he reported twice ("the bass string is barely acceptable").

**The library has a second cello we have never played.** `cello-SOLO-PERF-KS-C6.sfz` -- the patch
our fx_source already loads -- bundles a STACCATO set behind switch key e6 (88), built from the
University of Iowa samples: one per diatonic step c2..c5 (against the sustain set's nine over the
whole range), two round robins, and measured attacks of 23-107 ms carrying **+15 to +28 dB** of
bow noise. Everything needed to reach it is already in place and has been for months: the mix
declares `keyswitch: {legato: 84, tenuto: 84, non_legato: 84, staccato: 88}`, the `vpo_ks` target
exists, and our own labels call 732 of 1003 notes `staccato`. We simply never rendered the cello
through it -- `--target vpo` sends no switch key, so the patch plays its `sw_default` sustain
layer for every note, short ones included.

Composed through `--target vpo_ks`: 732 switch-key events select the staccato samples, 271 the
sustain. Attack noise in the rendered audio, measured at 299 onsets: median +1.4 dB / p90 +12.1
dB, against +0.1 / +5.5 for the sustain-only render and +0.4 / +5.6 for the one he first judged.

Delivered both for his ear: `d:\downloads\serenda\cello_bow\sustain_only\` (what he just heard)
and `...\staccato_samples\` (the same notes through the keyswitch patch).

**If the staccato set is the answer, the render TARGET has to become data.** Today it is a CLI
flag (`--target`), so "this consort is played through its keyswitch patch" is written nowhere and
the correct render cannot be reproduced from the repo -- the same gap as #0486 (no `--target` at
all silently disables the dynamics guard) and as the humanise STYLE, which is also flag-only. The
fx_source already knows which patch it loaded; the consort should say which dialect drives it.
