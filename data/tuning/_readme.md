# tuning

The performance renderer gets its tuning and patch measurements from here. The declared audition and publication tuning is Werckmeister III on C at A4 = 415, using `werck3.scl` and the reference in `reaper.yaml`.

- [Regulation](regulation/_readme.md) holds sampled-rank level trims.
- [Calibration](calibration/_readme.md) holds starts, levels and pitches for generated patches.
- [Balance](balance/_readme.md) records the relative loudness of the instruments in a consort.
- [Certificates](certificates/_readme.md) report the temperament measured for each consort.

## The `.scl` format

Scala (http://www.huygens-fokker.org/scala/scl_format.html) describes one octave of a scale:

- Lines beginning `!` are comments. `werck3.scl` carries its description in the comment block
  rather than as the description line.
- The first non-comment line is a free-text description (may be absent); the next non-comment
  line is the note count `N`; then `N` pitch lines follow.
- Each pitch is EITHER **cents** (the token contains a `.`, e.g. `192.18000`) OR a **ratio**
  (`a/b`, e.g. `256/243`, or a bare integer `n` meaning `n/1`). `werck3.scl` mixes both:
  Pythagorean ratios for the pure degrees, cents for the tempered ones.
- The implicit first degree is `1/1` (0 cents) and is NOT listed. The listed degrees are the
  12 intervals above it; the last is the octave `2/1`.

## How the engine uses it

**This file is a live runtime input** (finding #0366). `reaper.yaml` `tuning.scale` names it,
and every render parses it with `src/publisher/scala.py` (`parse_scala`) and tunes each voice's
patch to it key by key (`src/publisher/temperament.py`, finding #0469): every voice loads a copy
of its library patch, `<patch> (werck3 on C).sfz`, whose keys carry their tempered offsets,
anchored on A so the fx_sources' A4 = 415 reference pitch is kept. Before REAPER runs, every
render checks that each voice loads its current tuned copy and that its consort holds a current
**temperament certificate** in
[`certificates/`](certificates/_readme.md) (finding #0412). The certificate hashes this file,
and its offsets are in every tuned copy, so editing the scale stales every certificate; re-certify each consort with
`tools/certify_temperament.py`. `tools/measure_temperament.py` still prints a per-piece reading
of any recording, as a diagnostic.

It used to be applied inside each fx_source's Sforzando Scala microtuning instead. That never
reached the audio: from 2026-07-08, when the REAPER pipeline replaced the FFT-verified FluidSynth
chain, every render was equal-tempered while the documents said Werckmeister III, and nothing
measured the output. See `src/publisher/_readme.md` §5.

A byte-identical copy lives at `src/publisher/werck3.scl`. It is only what the inert Sforzando
Scala field in the fx_sources names; nothing in the render reads it. Two copies of one
temperament are a standing duplication — retire that one once no fx_source names it.
