---
id: 104
slug: rehumanise-drops-consort-gm-programs
severity: medium
scope: tools/lab/lab_core (rehumanise_wav), src/driver (build_humanise_sidecar), src/exordium/exordium_writer (_write_mid)
rules: [A006]
blocked_by: []
disposition: implemented
---

# The lab intensity-slider re-render drops the consort's GM programs: consort auditions play back as harpsichord, not the scored instruments

## Repro / evidence

Lab run-0038 (`output/lab/run-0038/`): a recorder-consort sinfonia. Parse the
program changes in the three MIDI files:

- `sinfonia_G_21424639.mid` (base, written by `compose()`): **program 74
  (Recorder)** on all three tracks. Correct.
- `sinfonia_G_21424639.i0.00.mid` and `.i0.35.mid` (the per-intensity mids the
  lab actually renders to the audition wavs): **program 6 (Harpsichord)** on
  all three tracks. Wrong.

The `*.MuseScore_General.wav` / `*.FluidR3_GM.wav` files the operator auditions
are rendered (FluidSynth) from the `.iNN.mid`, so the consort plays back as a
harpsichord across its full G3–G6 span — which sounds awful and is **not** the
scored timbre. (This is the defect that opened the run-0038 investigation: the
externally-played base `.mid` sounded fine, the lab playback did not.)

Trace of the defect:
- `compose()` writes the base `.mid` **with** the per-voice programs:
  `_write_mid(..., programs={v: inst.gm_program for v, inst in
  scoring.assignments.items()})` (`src/driver.py:750`). For a consort that is
  `{0:74, 1:74, 2:74}`.
- The lab does **not** audition the base `.mid`. The intensity slider calls
  `rehumanise_wav` (`tools/lab/lab_core.py:732`), which re-runs the
  humanisation pass from the sidecar and writes a per-intensity `.mid` via
  `_write_mid(events=..., metre=..., home_key=..., path=mid,
  tempo_bpm=...)` — **without** `programs=` (`tools/lab/lab_core.py:760`).
- `_write_mid` (`src/exordium/exordium_writer.py:599`) defaults a missing
  `programs` to `MIDI_PROGRAM_HARPSICHORD` for every channel
  (`exordium_writer.py:634-637`); `MIDI_PROGRAM_HARPSICHORD = 6`
  (`common/constants.py:88`).
- The sidecar cannot rescue it: `build_humanise_sidecar` (`src/driver.py:320`)
  never persists the per-voice programs (keys present: profile, metre,
  tempo_bpm, bar_length, home_key, base_velocity, phrases, thematic_spans,
  notes — no `programs`). So the re-render has nothing to restore the recorder
  assignment from and falls back to harpsichord.

The voices genuinely span G3 (55) → G6 (91) — that range is real and correct
(the bass recorder descends to G3); it is **not** introduced by the lab. Only
the **timbre** is wrong on the audition path.

## Why it matters

- **A006 / truthful audition (TV-3)**: the recorder instrument files declare
  `gm_program: 74` precisely "for a truthful rendered audition — the consort no
  longer plays back as a harpsichord." The intensity-slider path silently
  defeats that, so the operator evaluates consort work through the wrong
  instrument.
- **Acceptance instrument**: consort acceptance is by ear (operator). A render
  path that swaps the timbre corrupts the one instrument used to judge consort
  texture — directly relevant to auditioning the contrapuntal-function model
  (`docs/Tier3_Design/contrapuntal_function_model.md`, FD-13, F0.b), which is
  why this is an F0 unblocker.

## Resolution path

Persist the per-voice programs in the humanise sidecar and thread them through
the re-render:

1. `build_humanise_sidecar` (`src/driver.py:320`) takes the programs (from
   `scoring.assignments`) and writes a `"programs"` field
   (`{str(voice): gm_program}`, JSON-string keys).
2. `compose()` passes the programs in at the existing call site.
3. `rehumanise_wav` (`tools/lab/lab_core.py`) reads `sidecar["programs"]`
   (coercing the string keys back to `int`) and passes it to `_write_mid`.
4. A sidecar predating this change lacks the key → fall back to current
   behaviour (no regression). Keyboard genres are unaffected: their program
   *is* 6, so the re-render is identical with or without the field.

The `.note` is untouched, so the engraved-layer guards are unaffected; only the
re-humanised consort `.mid` program bytes change — and they were wrong.

## Acceptance (falsifiable)

- Re-humanise a **consort** sidecar and assert the emitted `.iNN.mid` carries
  the scored program (74) on every channel. The fixture fails today (emits 6)
  and passes after the fix.
- A **keyboard** sidecar re-renders byte-identically (program 6 either way).

## Related

- `docs/Tier3_Design/contrapuntal_function_model.md` (FD-13, F0.b) — audition
  unblocker for the function-model build.
- Found alongside `#0103` (voice-crossing check topology-blind) in the
  run-0038 investigation.

## Resolution

Implemented 2026-06-25 (F0.b, branch `s/cfunction`), following the resolution
path above.

1. **Persist (`src/driver.py`).** `build_humanise_sidecar` takes
   `programs: dict[int, int]` and writes a `"programs"` field with JSON-string
   keys (`{str(v): int(p)}`), alongside `base_velocity`.
2. **Compute once (`compose`).** The per-voice program map
   (`{v: inst.gm_program for v, inst in scoring.assignments.items()}`) was
   previously inlined only at the base `_write_mid` call; it is now a single
   local `programs` carried into BOTH the base `.mid` and the sidecar (A007),
   so the slider re-render replays the same timbre the base render used.
3. **Read back (`programs_from_sidecar`).** A symmetric reader coerces the
   string keys back to int voice indices, and returns `None` when the field is
   absent — a sidecar predating this change falls back to the harpsichord
   exactly as before (no regression for old runs).
4. **Thread (`tools/lab/lab_core.rehumanise_wav`).** Passes
   `programs=programs_from_sidecar(sidecar)` to `_write_mid`, which already
   stamps a per-channel program (proved by `tests/midi_writer_test.py`).

The `.note` never sees programs (it is timbre-agnostic, A005), so the
engraved-layer guards are unaffected; keyboard sidecars are byte-identical
(their program *is* 6, persisted or not).

Falsifiable fixtures (`tests/humanise_sidecar_programs_test.py`) compose the
exact reader→writer pair `rehumanise_wav` uses:
- `check_consort_sidecar_re_render_carries_recorder_program` — a consort
  sidecar (`{"programs": {"0":74,...}}`) re-renders with program 74 on every
  channel; today's path dropped it and emitted 6.
- `check_sidecar_without_programs_falls_back_to_harpsichord` — a sidecar with
  no `programs` key yields `None` → the harpsichord default (old-run safety,
  keyboard byte-identity).
- `check_programs_from_sidecar_coerces_json_string_keys` — the JSON-string
  voice keys coerce back to int indices so they align with event channels.
