## 2026-09-29 (01:34) — N-voice parts core K1: bodies and scoring from the formation (note-identical)

Stage K1 of the parts-based N-voice core (docs/Tier3_Design/nvoice_parts.md S2.3, S10.2; nvoice_parts_build.md), built under the operator's /goal delegation of 2026-09-28. Bodies and scoring come from the formation. No note moves.

Master moved first: #0527 landed (2a76d8471) and moved 50 preludes and toccatas, all its own ruled move. The lane branch was fast-forwarded and every Q1 set re-composed there as K1's baseline. On that master, `published` gives: 004, 005 and 006 MOVE against their bundles (006 is #0527's move, to report to the operator); 008, 009 and 010 are IDENTICAL; 003 and 007 REFUSE (both pre-existing).

Built (in a second worktree, serenda-wt\nvoice-parts-k1, so the lane tree could compose the baseline meanwhile):
- One scoring builder, driver_scoring.scoring_from_formation(FormationBinding), with one Instrument builder, driver_capability.part_instrument. Deleted: keyboard_scoring, scoring_from_instrumentation, the hand-bound builder, the scoring_from_consort dispatcher, _monophonic_instrument, hand_instrument, RIGHT_HAND/LEFT_HAND/HAND_LABELS (the hand suffix is derived from the actuator name).
- mix.consort_loader returns the FormationBinding from the one consort parse (ConsortVoice.part, Consort.formation). The one-line-per-hand refusal now applies only to band: own parts; the one-keyboard form is retired. The keyboard consorts' rows name their hands.
- A consort-less genre composes on the default binding, data/formations/_defaults.yaml (load_default_binding asserts the voice count). KEYBOARD_DEFAULT_INSTRUMENT is deleted, as are the unused HARPSICHORD_RH_* constants.
- Instrument gains required stem, body and gm_program; the body is the formation's performer, and the `body or name` fallback is gone. The engraved instrument line and the MusicXML group-name print the stem.
- Instrument files: `label:` is required in all 21, and `gm_program: 6` was written verbatim into 12 (data debt). piano.yaml's name was fixed and name == stem is now enforced. Every harpsichord-program fallback is gone: the MIDI writer needs a program per channel; humanise_midi reads the input's programs (else the --profile instrument's), with its reader split into tools/midi_read.py for M008; sidecar replay refuses an old sidecar.
- The `instrumentation:` key is refused at brief resolution.
- S91: playability_vertical_veto became playability_body_reach, and vertical_veto, reach_for_bodies and tightest_voice_compass are deleted.
- Formation types are now tuples, so hashable.
- driver_resolve split out of driver_pipeline for M008.
- Bob's FORMATION line: annotation/formation_line.py and tools/print_formation_line.py (35 literal-line cases from a data fixture), plus the multi-part blind-read protocol in runbook S5 and a bob.md pointer.
- Two M011 known sites converted (the list shrinks by two).
- Test builders: common/testing/scoring_builders.py. About 40 test files re-pointed; the pre-change oracle in consort_hand_binding_test was deleted (E008).
- Docs: an agent swept 30+ files; grammar, laws, readmes, design S10.6 items 18-27 and the build plan's as-built note were updated. The consort guide's stale -3 dB keyboard seats were fixed (unity since 2026-09-18).
- q1 diff now compares a refusal by its message, not its traceback frames. A stage that edits code moves the frames' line numbers and nothing else.

Gate:
- Transient witness: 21 scorings (20 consorts and the default binding), comparing per-voice Instrument (body, planning_body and stem masked), preferences, body and planning partitions, compass, band, capabilities and the engraved label: 0 differ.
- Tests: 1163 targeted, 680 nvoice tool tests and the 5 periodic machinery tests pass.
- lawcheck is clean; the pre-commit hook caught exordium_buildmid at 31 function statements and the duplicate formation_line basename, both fixed. M008 was measured directly; validate OK.
- Q1: every set composed PERFORMED on the K1 tree against the k1 baseline gives 1443 files identical, with refusals identical by message. The prediction (identical) held.
