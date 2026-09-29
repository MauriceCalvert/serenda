## 2026-09-19 (14:24) — The cello is the Philharmonia cello: a short bow and a sustained one, per note

Operator: *"the bite is there and several are nasty scrapes rather than bites. the upper strings,
after attack, are not electronic but still oboe-like. try vsco 2?"*

**VSCO 2 is out, and the answer is why.** Its Community Edition has no SOLO cello -- only a
cello SECTION (several players, spiccato + sustain-vibrato). For a solo prelude that swaps one
cellist for a small group. Checked and recorded rather than assumed.

**The Philharmonia Orchestra library is the answer, and it is better than anything we have
had.** 889 solo cello samples, 49 chromatic notes C2-C6, up to six dynamics, and -- alone among
the free sources -- the same pitch recorded at four LENGTHS: 0.25 s, 0.5 s, 1 s, 1.5 s. Measured
on the decoded files, its 0.25 s takes carry **+14 to +25 dB of bow noise in the attack** where
its 1 s takes carry +1 to +6. That is not a truncated long note; it is a short bow played short.

Both of tonight's failures were the same missing thing. Every source before this recorded only
long notes: the VPO's upper samples were 560 ms swells, and Iowa's arco take 220-813 ms to
speak. A figure whose median note is 104 ms heard nothing but the front of a long note, and no
amount of level, pitch or offset work changes that. Now a short note plays a recording of a
short note.

**Built** (two new tools on the chain from yesterday):

- `tools/prepare_philharmonia_cello.py` -- decodes the library's MP3s, trims the encoder padding
  and room tone from the front of each (where the bow's own start belongs), measures each one's
  pitch and DROPS any that does not sound the key its name gives it. 743 read, 738 written, 5
  dropped (four mezzo-piano F3/F#3 takes reading ~-120 cents, and a C6).
- `tools/build_philharmonia_cello_patch.py` -- 339 regions in TWO articulations on switch keys
  (25 short bow, 24 sustained), chosen per note by the articulation label we already compute:
  732 of 1003 notes in the prelude take the short bow. Within each, the dynamics recorded for
  that key are laid across CC1 as crossfaded bands -- computed per key, because the library
  recorded four dynamics for most notes and three for some, and a key with three should still
  travel the whole range. Every region levelled to the median of its own dynamic across both
  articulations, so the switch never jumps, and tuned by its own measured offset.

`publisher.sfz_build` was generalised from layers to REGIONS to carry that (switch keys, per-key
bands, offsets); `tools/build_iowa_cello_patch.py` ported to the same API rather than left
broken, so both sources stay buildable and comparable.

**The certificate caught another one.** The first Philharmonia build rendered SILENT -- 40 of 40
probe notes unreadable -- because every dynamic band faded in at the bottom of its span (CC 20),
and the temperament probe sends no CC at all. The quietest band now arrives at zero. That is the
second bug this gate has caught that nothing else could (yesterday: a +40 cent bias on every
note), and both are now unit-tested.

**Certified**: A4 415.44 Hz against the declared 415, bands tracking the temperament with fits of
0.03-0.05 cents.

Delivered `d:\downloads\serenda\cello_philharmonia\` (F, seed 1001, `--target vpo_ks --humanise
cello/cantabile`, 0 errors, 0 warnings). Rendered attack noise +0.7 dB median / +6.3 p90, against
-3.1 / +3.8 for the Iowa build. The scrapes he heard were Iowa's -- those takes have no short
bow, so every attack was a splice into a long note.
