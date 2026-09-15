## 2026-09-15 (09:45) — Werckmeister III restored: the render plays the temperament as a per-note pitch bend (#0366)

Every FLAC since 2026-07-08 was EQUAL-TEMPERED at A4=415 while every doc, the runbook, the publish
bundle and the audition memory said Werckmeister III. Found by measuring, not by ear.

ROOT CAUSE. fc765ea1 (2026-07-08) replaced the FluidSynth MTS chain of 62017f15 (FFT-verified:
A4 415.25, C4 248.50) with REAPER + Sforzando and assumed Sforzando's Scala microtuning carried the
temperament. It never did. Five renders measured by FFT against their MIDI, validated first by a
synthetic Werckmeister signal (0.03 c vs 8.00 c): committed state, operator re-save with a correct
path, GUI render, GUI render with the scale explicitly SET -- all equal, the last two MD5-identical.
globalTuning (the A4=415 reference) DOES apply. Red herrings recorded in the finding: the stale
scala= path after 73fcd79f (real, irrelevant), and repointing it by state rewrite (silences the
render -> filed separately as #0367).

FIX. The render plays reaper.yaml's temperament itself as a per-note pitch bend on each voice's own
channel -- the mechanism performance_render_model.md S9.3 named. A-anchored like the verified MTS
chain, so the fx_sources' reference pitch is never moved.
- reaper.yaml `tuning:` REQUIRED, no default (TuningSpec in mix/reaper_host).
- src/publisher/temperament.py: offsets from the .scl (gives publisher/scala.py its first live
  caller), temper_midi puts a wheel event before each note on the same tick, timing byte-exact.
- tools/reaper_render.py: tempers the consort AND --template paths. `pitchwheel` added to the event
  serialiser -- it was DROPPING wheel events, so no bend could ever have reached REAPER.
- Refused, never approximated (L021): a voice already carrying wheel data (vibrato collision);
  concurrent notes on one channel needing different bends; a patch declaring a wheel span other
  than bend_range_cents. All 21 patches declare none (SFZ default 200) -- checked statically.
- The falsifier (E007): src/publisher/temperament_measure.py + tools/measure_temperament.py, exit 0
  only when a recording is in the declared temperament. Finds the reference pitch, does not assume
  it. Must-reject fixtures: equal-tempered signal, silence, truncated recording.

VERIFIED, one confirming render, prediction written first:
  pre-fix render      RMS vs equal 1.94  vs WIII 4.28  A4 414.74  EQUAL, exit 1
  with the retune     RMS vs equal 4.51  vs WIII 2.09  A4 414.55  IN TEMPERAMENT, exit 0
Same ~2 c real-audio floor under the winning hypothesis both ways, so the bend is the right size.
Offline first: tempered invention note events identical tick-for-tick; bends match per pc.

TESTS WERE WRONG, NOT THE CODE, three times -- recorded because each was a prediction failure:
separation threshold guessed at 5 c where the C-major pitch classes give exactly 3.97 c (now
derived from the temperament); F# tolerance 1e-9 finer than the scale's written precision
(888.26999 rounded vs exact 1024/729 = 5e-6 c apart); and the silence refusal passed through a
0/0 that would have put a NaN into a PARTLY silent recording's reference search -- a real bug,
fixed by skipping signal-free windows.

NOT COVERED (in the finding): a released note's tail retuned by the next note's bend (<= ~12 c);
chords within a voice refused until per-note channels (MPE); only the harpsichord consort measured.
Every ear verdict formed on a FLAC 2026-07-08..now was in equal temperament -- operator's call.

DOCS same commit: publisher/_readme.md S4/S5/table/troubleshooting, data/tuning/_readme.md,
render_mix.md S3 (+ render_format literals fixed: inherit|flac), performance_render_model.md S9.3,
render.py, publish.py, runbook S3, reaper.yaml comments.

SURFACED, NOT FIXED: KEY_PC is defined twice, identically (common/keysignature.py and
theory/harmony_scale.py) -- L002; imported the common one, added no third.

Gate: 62 targeted tests, lawcheck 0, validate 360 OK, M008 measured directly (71/72/31/69 of 80),
touched .py ASCII. Deliverable: d:\downloads\serenda\invention_C_1000\invention_C_1000.flac.
