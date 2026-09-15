## 2026-09-15 (21:32) — #373 FULL_MIDI_RANGE named once; every (0, 127) compass built from it

Finding #0373 implemented on s/f0373-full-midi-range (uncommitted, commit pending operator approval).

- common.constants_piece: MIDI_DATA_MIN = 0 (hoisted from humanisation/target.py's private _MIDI_CC_MIN) beside MIDI_DATA_MAX, and FULL_MIDI_RANGE = (MIDI_DATA_MIN, MIDI_DATA_MAX); both re-exported by common.constants.
- 12 shipped sites + 6 test sites re-grepped and rebuilt as dict.fromkeys(<own voice ids>, FULL_MIDI_RANGE) (certify x2, subject_dcp_statement_gate, register_driver_step walk sentinel, weaver_tables, weave_displace x2, weave_entry/episode/stretto, tools/weave_demo). Key sets unchanged per site: check_piece defaults an absent voice to PIECE_DEFAULT_RANGE, so merging the 3-key and range(8) weave compasses would be a behaviour change.
- Guard: theory_constant_single_home_test holds the three names to one definition and rejects a re-typed (0, 127) under src/, with a must-reject self-test.
- Docs: weave_realizer_wiring.md no longer describes an inlined literal. todo.md had no remaining item.
- Prediction: value-identical, no piece changes (dicts equal, same key order). No compose run. 112 targeted tests passed (16 files); lawcheck --new-only clean; M008 constants_piece 35->37, target 40->39, rest unchanged; validate OK.
