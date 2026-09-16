## 2026-09-16 (14:29) — #0412 implemented: consorts certified in temperament by probe (16 of 17; harp hard stop #0421)

#0412 implemented by operator ruling (A): every consort is certified in temperament by probe, and a
render refuses before REAPER runs unless its consort holds a current certificate and every note is
sent its bend on its own voice's channel. #0409's per-voice audio gate is retired to a diagnostic.

- Probe (publisher.temperament_probe): each voice's sounding compass (instrument compass cut to the
  keys its patch has samples for, publisher.sfz_keys) tiled by octave bands; 40 notes a key, back to
  back, 0.5 s, voices in turn on their own channels; rendered dry twice, with the Werckmeister bends
  and with none.
- Sizing, before any render: Sforzando's pitch_random is unipolar (0..+12), so a pair differs by a
  triangular +/-12, SD 4.90; the mean of 40 pairs is good to 0.775 cents; a band's through-origin
  slope on the declared offsets to 0.037. Rule: |slope - 1| + 3 SE < 0.25, fit RMS < 1.52 cents,
  A4 within 50 cents of reaper.yaml's new tuning.reference_hz (an A4 check nothing made before).
- Reading (publisher.probe_shift): log-frequency cross-correlation of each note's two windows over
  nine partials; recovers known shifts to 0.01 cents on the VCSL deep-bass and VPO flute samples.
- 16 of 17 consorts certified (data/tuning/certificates/): randomising VPO voices (flute, violin,
  cello, bass) slope 0.940-1.074 at SE 0.034-0.042; VCSL, bassoon and oboe 0.983-1.007 at SE <= 0.0004;
  harpsichord deep bass 0.998; A4 414.4-416.5 Hz. Predictions held except harp.
- HARD STOP, harp: its undamped strings (ampeg_release=30) pile up under 40 repeated plucks, the two
  renders stop being spectral translates, 2 of key 36's pairs fall on the search edge. Each key's
  first pluck reads its bend exactly. Filed #0421; no genre binds harp.
- Premises of #0412 corrected: bassoon and oboe do not randomise in the layer they play; the deep
  bass's fundamentals (0.5-4 % of the spectrum) defeated the per-piece reading; #0409's flute A/B
  slope 0.42 was noise (probe 1.02 / 1.04 / 0.97).
- Filed #0420: the harpsichord (85-89) and organ (90-96) compasses reach keys their patches cannot
  sound; invention C/1000 plays one silent D6.
- Confirmed, one render each: #0412's repro through sinfonia_trio, invention C/1000 through
  harpsichord, sinfonia C/1000 through flute_harpsichord -- each "temperament certified", rendered,
  exit 0.
- Probe audio: 21.9 h of FLAC, 4.41 GiB, under output\temperament_probe\; 24 min wall clock.
- 140 targeted tests green; validate.py clean.
