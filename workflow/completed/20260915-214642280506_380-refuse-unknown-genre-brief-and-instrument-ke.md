## 2026-09-15 (21:46) — #380 Refuse unknown genre, brief and instrument keys

Implemented the operator's #0380 ruling (worktree s/f0380-unknown-keys, uncommitted, commit pending approval).

Genre YAML and briefs: new src/brief/brief_keys.py holds one allowlist per file kind, a set per reader,
enumerated by reading every reader (brief_resolver_genre + vector_resolver, brief_resolver and its
helpers, the split resolvers, the Forms' resolve_knobs/emit_warnings/journey_labels, and the brief-dict
readers incl. driver_scoring.resolve_tension_curve). A genre file may carry only merged-dict keys; a
brief may add the per-run keys. _load_and_overlay refuses borrow_mine-in-file, retired knobs (message
kept), composition_model (assert moved from _validate_core, message verbatim), then any unknown key
naming the file, key(s) and legal set. codetta/bass_idiom kept legal citing #0375; genre `name` is
present in all 17 files and read by nothing - kept legal (#0380 comment), operator question.

Instrument YAML: validate_instrument_data refuses undeclared keys at top/actuator/reach(per method)
level, checks gm_program int 0-127 and tessitura bounds (shared with Instrument.__post_init__ via
assert_tessitura_in_compass). New playability_schema_fields.py (breath checks moved there, M008).
load_instrument_data is now the one validated read, used by the reach loader, driver_scoring (3 sites),
brief_resolver_instrument and exordium_octave - so compose validates what it reads.

No notes change (validation only; all shipped files pass). Tests: new tests/brief_keys_test.py
(controls over every shipped genre and brief; reject fixtures; allowlist-vs-reader source scan both ways
with its own reject fixture) and instrument fixtures in instrumentation_playability_test.py. 149 targeted
tests passed; lawcheck clean; SLOC max module 72, max function 25; validate.py OK. Docs updated: genres
and instruments readmes, brief/playability readmes, playability.md s7/s9/s10, grammar.md.
