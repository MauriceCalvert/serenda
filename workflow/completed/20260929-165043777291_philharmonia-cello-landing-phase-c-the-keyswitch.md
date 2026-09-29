## 2026-09-29 (16:50) — Philharmonia cello landing, phase C: the keyswitch arm's velocity reserved and read through one predicate

Phase C of the Philharmonia cello landing (PLAN.md; designs/diag.txt C1 with its critique's
amendments; the id map is phase 1's entry 20260929-153045968800). One commit on
s/cello-philharmonia, master still 7a374ab19.

**The keyswitch arm's velocity is now RESERVED, and read through one rule.** The arm (a note_on
one tick before the note it conditions) is marked in the .human.mid only by velocity 1; that was a
writer-side comment, and every reader re-derived "played note" as `velocity > 0`, which reads every
arm as a note.
- `KEYSWITCH_VELOCITY = 1` and `MIN_PLAYED_VELOCITY = 2` beside MIDI_DATA_MIN/MAX in
  `common/constants_piece.py` (re-exported by common.constants; added to the single-home guard).
- Writer: `exordium_ccrender` emits KEYSWITCH_VELOCITY (its private copy deleted);
  `exordium_shape.shape_for_render` -- the last pass before the writer -- refuses a played note
  below MIN_PLAYED_VELOCITY, naming the event and its possible sources, never clamping;
  `RenderTarget` refuses an attack_velocity below it (the pin is applied later, in
  _build_channel_track, 30/30 and untouched); the profile refuses a velocity_min below it;
  `exordium_perf._ks_velocity`'s duck trim floors at it (was 1). `publisher.patch_intonation`'s
  own `_ARM_VELOCITY = 1` (phase P's probe) now uses the shared constant.
- Readers: NEW `midi.midi_played` (`is_switch_arm`, `is_played_note_on`), scoped by its docstring
  to MIDI Serenda writes. Used by `temperament_measure.sounding_notes`,
  `reaper_render._voice_has_dynamics`, `repetition_load.load_midi` and `perf_render_audition`'s
  counters (which had re-typed `== 1` / `> 1` against the TARGET's map, wrong under a consort map).
- NOT changed, per the critique: `tools/humanise_midi.py` / `tools/midi_read.py` (foreign MIDI plays
  real notes at velocity 1 -- 601 in canonical.db, 53 files -- so they keep `velocity > 0`),
  `temperament_measure._sounds` and `reaper_render._voice_tracks` (the voice-count path).
- #0486 coupling (ported, never filed; see the id map): phase B moves when the dynamics guard runs
  and will run it on every cc consort render, keyswitch ones included -- this commit's arm-count fix
  lands before it, as the critique required.

**Screen (predicted: no byte moves).** Composed before/after in this checkout, same seeds:
cello_prelude Fm 1006 (--target vpo_ks --humanise cello/cantabile; the baseline .human.mid is
byte-identical to the delivered OURS_cello_philharmonia_P file, 295 arms at 24/25) and invention C
1000 (keyboard). All 10 artefacts of each byte-identical, .note/.mid/.human.mid included.
measure_temperament on the delivered P render, old code vs new: identical output (A4 415.02,
295 notes measured, rms 2.46 vs 3.35, IN TEMPERAMENT) -- the arms already failed the prominence
test, so the contamination was latent on a solo render; it is real only where one voice arms on
another's sounding pitch (violin/flute arms at C2/E2 over a cello, bassoon/viol at C6/E6 under a
treble), which the new fixture pins.

**Tests.** Must-reject fixtures: midi_played truth table (velocity 1 is NOT played); a switch arm
is not a sounding note; arms on another voice's pitch are not read into this voice
(deterministic, on voice_notes, not DSP); arms do not shorten the dynamics window (and an armed
flat voice still fails); load_midi skips arms; the writer refuses a played note at 0 or 1;
the duck trim never reaches 1; the target refuses attack_velocity 1; the profile refuses
velocity_min 1. The eight falsifying ones were run against a HEAD export (PYTHONPATH, module
__file__ probed): all eight FAIL on the old code, the HOLD one passes both ways. Targeted gate:
40 test files (the new tests plus every file importing a changed module), 0 failed.
lawcheck --new-only clean; the full run surfaced two pre-existing L028 sites in reaper_render
(ticks to seconds through the tempo), justified in place. M008: constants_piece 50,
exordium_shape 11 (shape_for_render 6), exordium_ccrender 55, exordium_perf 78, exordium_buildmid
77 (untouched), profile_model 51, target 41, temperament_measure 54, patch_intonation 55,
midi_played 4, repetition_load 49, measure_temperament 33. validate OK.

Docs in the same commit: performance_render.md S3.2 (the reservation and who enforces it),
render_mix.md 4.4, bowed_string_dynamics.md, data/consorts, targets and instruments readmes,
src/exordium and src/publisher readmes, src/midi package docstring, measure_temperament.
