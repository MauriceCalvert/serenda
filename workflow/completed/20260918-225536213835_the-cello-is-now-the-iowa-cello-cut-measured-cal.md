## 2026-09-18 (22:55) — The cello is now the Iowa cello: cut, measured, calibrated key by key

Operator: *"go for iowa exclusively"*. Built. The cello's fx_source no longer loads the VPO
blend; it loads a patch we generate from the University of Iowa Musical Instrument Samples
(Lawrence Fritts, University of Iowa Electronic Music Studios, free of restrictions).

**What was wrong with the patch we left.** Its sustain layer was a looped VIBRATO recording --
nine samples stretched over the whole range, one covering the octave above A4 -- whose upper
samples had NO attack (560 ms swells, bow-noise -5 to +0.4 dB where the low ones speak in
60-97 ms with +6 to +12). It answered one CC1 with levels spanning 12.1 dB, the top of the
instrument up to 12 dB louder than the bottom (`volume=-30` on keys 65-68 where every
neighbour had -36.5), which is what the operator heard as *"you're trying to separate the
voices by making the soprano half louder"*. It had one dynamic, so loudness changed level
without changing timbre. And it randomised pitch by +-12 cents per note, against a temperament
we tune into the patch key by key.

**The chain built (three tools, two pure modules, all measured, nothing guessed).**

1. `tools/slice_iowa_cello.py` + `publisher.sample_{run_name,slice}` -- Iowa publishes chromatic
   RUNS (one file per dynamic, string and range, notes played one after another). Cut into 272
   single notes by ONSET, and the onset test is the one the data supports: a bowed attack lifts
   the envelope 105-144 dB inside 60 ms (it starts from silence) while every swing inside a
   sustained note -- vibrato, a bow change, a chair -- stays between 10 and 34 dB. Nothing was
   measured in between. Two independent checks refuse rather than write: the run's NAME says how
   many notes it holds, and each cut's pitch is measured. Both earned their keep --
   `pp.sulC.C3C4` holds 12 notes for a 13-note range (no E3) and was refused; assuming would
   have mapped every note above the gap a semitone wrong, silently.
2. `tools/build_iowa_cello_patch.py` + `publisher.sfz_build` -- the patch: 123 regions, one per
   key per dynamic. Each carries **its own measured level correction** (to its layer's median;
   the layers keep their own medians, so pp stays quieter than ff) and **its own measured pitch
   correction** (the notes run -27 to +62 cents; the open C is +1 played pp and +33 played ff).
   The three dynamics CROSSFADE on CC1, so loudness changes timbre as bow pressure does. Two
   samples wanted more than the 12 dB the calibration may move one sample and are reported
   rather than lifted -- they are slow swells, not level outliers.
3. Every region also carries an `offset`: the frame at which its note has actually SPOKEN. These
   are long expressive notes and the player leans in, 220-813 ms to full tone, so a figure of
   100 ms notes played from frame 0 is nothing but fade-ins -- which is the "electronic" itself.
   Started where the tone stands, a short note speaks at once.

**The certificate caught a bug nothing else could.** My pitch measurement read every note +40
cents sharp: the window each partial is read through (what lets vibrato be averaged rather than
chased) makes the best score a PLATEAU, and taking `max` off it picks whichever end the sort
favours. The slicer's own checks compare notes with each other, so they passed it; the
temperament certificate compares the render with A440 and reported A4 at 404.19 Hz against the
declared 415. Fixed by taking the plateau's midpoint. A second fragility surfaced from the unit
test: a SUM over six partials lets one absent partial decide the answer (39 cents out on a
five-partial tone), so the score is now the MEDIAN partial. That moved the low C's ff reading by
40 cents -- confirmed against an independent four-partial measurement.

**Certified, and better than anything before it**: A4 414.86 Hz against 415 (0.4 cents), every
band tracking the temperament with fits of 0.02-0.06 cents and slopes 0.999-1.002. The VPO patch
managed 0.65-0.81 cents and 0.955-1.045.

**What Iowa does NOT have: a short bow.** Its arco notes take 220-813 ms to speak, so this patch
has no attack transient either -- measured on the render, -3.1 dB of attack noise against +1.4
for the VPO keyswitch patch, whose staccato samples are the only ones on this machine with a
real bite (+15 to +28 dB) and which are a blend, not Iowa. The `offset` recovers the tone but
cannot invent a transient nobody recorded. If the ear still wants the bite, the next step is a
short-bow layer -- and that means a source that recorded one.

Delivered: `d:\downloads\serenda\cello_iowa\` (F, seed 1001, `--target vpo --humanise
cello/cantabile`, 0 errors, 0 warnings). Its inter-note dip measures 18.6 dB against the VPO
render's 11.3: the new patch releases in 0.4 s where the old one rang for 1.8, so the line is
drier. That release is the one number in the patch chosen by judgement rather than measurement,
and it is the lever if the line wants more connection.
