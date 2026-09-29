## 2026-09-19 (14:33) — Ghastly: three faults in my own calibration, measured and fixed

Operator on the first Philharmonia render: *"ghastly the note volumes are all over the place"*.
He was right, and all three causes were mine, not the library's. Measured on the render: the
note-to-note level jump was **7.0 dB median, 18.0 dB at p90**, against 2.5 / 5.9 for the Iowa
build it replaced.

**1. The level metric measured the wrong thing.** It took the median of each sample's sounding
frames -- the average of a whole recording. This music's median note is **104 ms**, so what is
heard is the first tenth of a second, and these takes do not all begin there: measured, a
"0.25 s" forte can sit 25-35 dB under its own body for 300 ms while the bow leans in. Two
samples with the same whole-note average can differ by **27 dB** over their first 150 ms
(key 55 forte: -54.2 short against -27.2 sustained). The calibration equalised the averages and
left what you actually hear scattered. Every region now starts where its note has SPOKEN (within
10 dB of its own body) and is levelled over the 200 ms from there.

**2. The dynamic bands were computed per key.** Where the library recorded a fifth dynamic
(`piano`, 30 of 738 samples, on 18 keys), that key got five bands and its neighbours four, so one
CC value meant one dynamic here and another there. Worse: levelling each dynamic to its own
median made a layer's level a property of the keys it happened to be recorded on -- `piano`
landed **3 dB LOUDER than mezzo-piano**, so a phrase sweeping the controller went up, down, up.
The `piano` slot is dropped, the four remaining are the same on every key, and the ladder is
asserted to ascend (a median that fails is lifted and the lift reported).

**3. The crossfade was equal-GAIN.** Two dynamic layers are different takes, so they are
uncorrelated: summed at half gain each they land 3 dB down, and the level dipped at every
crossover. `xf_cccurve=power` holds it flat.

**Result, measured the same way**: note-to-note jump **4.1 dB median / 8.2 p90** (was 7.0 / 18.0),
overall level range 10.1 dB (was 21.7). The two articulations are now level-matched to within
0.5 dB stdev at the same key and band, so a switch from short bow to sustained no longer steps.
Re-certified: A4 415.44 against 415, temperament fits 0.02-0.03 cents.

**The prediction was <= 3.5 dB and the render gives 4.1, so this is reported rather than iterated
on.** The Iowa patch still measures steadier (2.5 dB) because it has one articulation, one take
per key per dynamic and no length variety -- it is more uniform because it is less of an
instrument. Whether the remaining 4.1 dB is the performance breathing or still a fault is an ear
call, and both patches are buildable from committed tools.

Delivered `d:\downloads\serenda\cello_philharmonia\`.
