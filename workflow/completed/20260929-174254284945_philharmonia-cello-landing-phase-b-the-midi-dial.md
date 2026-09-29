## 2026-09-29 (17:42) — Philharmonia cello landing, phase B: the MIDI dialect is the patch's, named by each mix; --target retired; the render gate

Phase B of the Philharmonia cello landing (PLAN.md; designs/edge.txt with its critique's amendments and
PLAN.md's re-validation against master 7a374ab19). The id map is phase 1's entry 20260929-153045968800:
the ported #0486 (no-target dynamics guard) is FIXED here and never filed. One commit on
s/cello-philharmonia, master still 7a374ab19.

**The MIDI dialect is the PATCH's, declared where the patch is named.** A voice's dialect (loudness by
velocity or on a CC; articulation by note length or switch keys) used to come from an operator flag,
`--target`, applied to every voice alike, with a target-level fallback switch map. Leaving it out was
legal and silent (every VPO voice dead-flat, #0486); no single name could serve a mixed consort; and
humanise_midi armed the violin's 36/40 on the Philharmonia cello (full-level C2/E2 notes).
- DATA: every `data/humanisation/mix/*.yaml` carries a REQUIRED `target:` (vpo_ks x11, philharmonia x1,
  vcsl x10); NEW `targets/philharmonia.yaml` (field for field vpo_ks, its own file so a retune of one
  never moves the other); `vcsl_recorder` -> `vcsl` (every VCSL patch); `vpo.yaml` DELETED; every target
  `articulation.map` removed and now REFUSED (the keys are each patch's, in its mix).
- MODEL: `RenderTarget.keyswitch` and `flat_dynamics_allowed` deleted (a target is hashable);
  `InstrumentMix.target` required, with `keyswitch` present exactly when the target is keyswitch-mode and
  naming all four labels. The target <-> target_loader import cycle (the critique's refutation) is broken
  at its root: target no longer re-exports its loader; callers import `load_target` from target_loader.
- WRITER, DIALECT SEPARATE FROM PHRASING: `_build_mid`/`_write_mid`/the MidiWriter port lose `target` and
  gain `dialects` (one InstrumentMix per voice, the consort's `mixes`); NEW `exordium/exordium_dialect.py`
  (`voice_dialect`, `roll_dialect`: voices that disagree on the chord roll are refused, never silently
  unrolled). A voice the dialects do not cover, a MixPlan with no dialects, and an unmapped label are
  refused. `_build_render_curves(dialects, ...)` builds a curve only for cc voices.
- EDGES: compose, `--publish`, `publish.cmd`/publish_folder, humanise_midi and reaper_render take no
  target. `--target` stays HIDDEN on each and refuses as it is parsed, naming the fix
  (`tools/retired_target.py`). `humanise_midi.py` REQUIRES `--consort`: channel i is voice i (exactly
  0..n-1), each voice humanised as its consort row's profile through `_effective_humanise_profile` (the
  2026-08-24 ruling; the mismatch assert NOT reintroduced), style from `--profile`, melody on the
  consort's formation, programs from the parts' instruments via the scoring; it writes the dialect but
  does NOT phrase (no MixPlan), so the violin V1 recipe is byte-identical.
- RENDER GATE: NEW `publisher/render_dialect.py`, run by `reaper_render.assert_render_speaks` for every
  rendered voice BEFORE `_consort_specs` (a refusal writes nothing, not even a tuned copy): no arm
  outside the voice's mix map; a cc voice's dynamic CC moves over its first 100 SOUNDING notes; a
  keyswitch voice arms at least once there; the patch its fx_source loads rides the declared CC, holds
  every mapped key in `sw_lokey..sw_hikey`, and a velocity/duration patch rides no CC and has no switch
  range. `--allow-flat-dynamics` survives only as a manual flag for a flat measurement scale
  (measure_key_evenness --scale-mid): it waives the curve and the arms, never a foreign arm or the patch
  rule, and no code passes it. `assert_dynamics_present` and tests/reaper_dynamics_guard_test.py are
  deleted, their three fixtures carried into tests/render_dialect_test.py. All 22 shipped patches pass.
- **This REVERSES archived #0488's resolution**, which deliberately kept "no target lifts the guard"
  (pinned in compose_render_flag_test and publish_performance_test): no edge lifts the gate now, and a
  velocity voice needs no waiver.
- DELETED: tools/perf_render_audition.py (dead: the `chaconne` genre, Pianoteq, `compose(target=)`);
  data/recorder_duo.yaml (a stale duplicate of data/consorts/recorder_duo.yaml, read by nothing);
  data/canon_contrary.yaml (the canon_contrary GENRE file, moved out of data/genres/ by a187dd67f's
  `ship`; nothing loads a data/<name>.yaml, so the genre composes nowhere and the file is an orphan --
  git history keeps it).
- Surfaced and fixed: pyproject.toml's py-modules lacked `driver_resolve` (master's K1 module), which
  failed tests/packaging_test.py on master.

**Screen (predicted before running; baseline = `git archive HEAD` c57fc87fa + PYTHONPATH, module __file__
probed; same checkout).** Every .note/.mid/.brief/.formation/.trace/.artefacts/.ly/.mxl identical in
every case; the PDFs differ only in LilyPond's timestamps, /ID and XMP uuid (the .ly is identical).
- cello_prelude Fm 1006, new `--humanise cello/cantabile` vs old `--target vpo_ks --humanise
  cello/cantabile`: all identical, .human.mid 324da0a8... (= the delivered OURS_cello_philharmonia_P).
- violin_prelude B 1004 V1 recipe, `humanise_midi --consort violin_unaccompanied --profile violin/baroque
  --intensity 0.4` vs `--target vpo_ks`: IDENTICAL (903e28bb...). Compose default vs old `--target
  vpo_ks`: identical; vs old default (no target): track 1 changed as predicted (gains CC1, arms 36/40,
  pin 74).
- invention C 1000 (no consort) and prelude C 1000 (harpsichord, vcsl): all identical.
- sinfonia C 1000 (wind_trio) vs old default: the flute and bassoon tracks gain CC1 + arms (36/40,
  84/88) + pin 74; the bass recorder track identical. vs old `--target vpo_ks`: flute and bassoon
  identical; the recorder loses its CC1 (317 events) and the 74 pin (29 distinct velocities back).
- canon_fifth C 1000 (violin_cello: vpo_ks + philharmonia) vs old `--target vpo_ks`: all identical.
- cello humanise_midi Fm 1006, `--consort cello_solo` vs `--target vpo_ks`: the old file with every arm
  36 -> 24 and 40 -> 25 equals the new one, message for message.
- Render gate through `reaper_render --no-render` (no REAPER): 12/12 as predicted -- the old humanise_midi
  cello REFUSED naming [36, 40]; the old target-less violin and sinfonia REFUSED (no moving CC1); an
  invention through violin_duo REFUSED; every new compose, the V1 recipe, the old `--target vpo_ks`
  sinfonia and the keyboards PASS; the refused renders wrote no .rpp. Every consort's temperament
  certificate is still current (the key hashes no mix content); `harp` cannot be keyed because its
  tuned patch copy is not on P: (pre-existing, B touches no patch).

**Tests.** Targeted: 65 files (the new render_dialect_test plus every test file importing a changed module,
import_root, packaging), 0 failed. Must-reject fixtures: target map refused; the retired `vpo`; the
loader-first import in a fresh interpreter; a mix without / with an unknown target; a keyswitch map on a
duration target and none on a keyswitch target; a partial map; foreign arms; a flat, absent or
wrong-CC curve; a keyswitch voice with no arms; arms counted as notes; every patch mismatch; half a switch
range; a vcsl voice beside a vpo_ks one keeping its velocities; an uncovered voice; a MixPlan without
dialects; an unmapped label; mixed chord-roll dialects; the retired --target on compose and
humanise_midi; a missing --consort; an unbound channel; the render command never waiving the gate.
lawcheck (full and --new-only) clean on all 43 changed modules. M008: exordium_buildmid 77 -> 75
(`_build_channel_track` 30 -> 27), exordium_dialect 19, render_dialect 49, exordium_shape 11, exordium_ccrender
54, exordium_perf 78, driver_sidecar 61, driver_outputs 68, publish 56 (publish_piece 27), render 16,
compose_flac 22, compose_render_args 11, compose_run 73, publish_folder 44, retired_target 5, humanise_midi 32
(main 28); instrument_mix 80 -> 86 and target_loader 42 are grandfathered (added before the cutoff).
validate OK.

Docs in the same commit: runbook (violin/cello recipes, --render, the render gate, publish), render_mix.md
(1, 1.1, 5.1, 5.2, new 5.6, test row 13), performance_render.md (2, 2.1, 2.2, 3), bowed_string_dynamics.md
S5/S6, humanisation.md, performance_render_model.md, render_mix_model.md, vocabulary.md (Render target),
consort_hand_binding.md (record), weaver_algorithm.md and cello_prelude.md (records annotated),
compose_pipeline.html, the data/src readmes, the composition guide (rebuilt). Dated notes to the two
lane owners that `--target` is gone: cello_prelude_passage.md S7.7 (C4, paused -- s/cello-c4 untouched)
and violin_prelude.md. nvoice_parts.md:1715 still names `--target` in a record; that file is the N-voice
lane's and was left alone.
