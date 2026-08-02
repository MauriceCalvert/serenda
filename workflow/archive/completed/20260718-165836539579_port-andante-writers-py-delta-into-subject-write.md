## 2026-07-18 (16:58) — Port andante writers.py delta into subject_writer

Folded the missing pieces of andante/motifs/writers.py into serenda's existing
subject_writer demo (the operator confirmed "fold delta", not a literal copy:
serenda already has writers.py's core as subject_writer.py, and copying andante's
file would drag in its whole separate subject-generation engine, breaking A007 and
the mandatory-generator ruling).

Delta ported (what serenda's writer lacked vs andante's):
- Inverted-subject DEMO VOICE: the subject melodically inverted around its head,
  played as a solo section. New pure helper theory.harmony_degrees.melodic_inversion
  (negate the explicit pitch levels around note 0; degrees follow for realiser
  consistency). Inversion is DIATONIC (mirror scale degrees), not chromatic.
- STRETTO PARADE: the subject against a delayed copy of itself at EVERY viable
  delay (tightest first), then against its inversion. Replaces serenda's single
  fixed-onset stretto. Rides the already-ported subject_stretto (beat-strength-aware
  criterion, 6f1953a); new sibling viable_inversion_stretto_offsets for the mirror
  follower.
- REAL stretto data in the .yaml: stretto_offsets was hardcoded []; now emits the
  viable (offset, quality) list plus a new inversion_stretto_offsets key. Round-trips
  through subject_library_yaml's parse; passes subject_library_validation.

Files: theory/harmony_degrees.py (+melodic_inversion, re-exported via harmony
facade), subject_generator/subject_stretto.py (+viable_inversion_stretto_offsets),
subject_writer_events.py (_emit_inversion + stretto parade replacing the single
stretto), subject_writer_yaml.py (real stretto blocks), subject_writer.py docstring
(doc drift: fixed the stale section list, added inversion + parade).

Verified (branch s/writers-port, worktree serenda-wt/writers-port):
- 13 new falsifiable tests pass (melodic_inversion concrete MIDI [60,57,53] mirror;
  _emit_inversion end-to-end voice; viable_inversion_stretto_offsets == independent
  oracle over evaluate_stretto_offset; yaml round-trip). Existing stretto_delay /
  note_writer / subject_library tests unaffected.
- lawcheck clean (exit 0); no if-chains, ascii-only, import direction ok.
- End-to-end: subject_writer runs across ~30 real subjects with no crash. Under the
  strict ported criterion few subjects stretto; fughetta Dm seeds 508/512 DO -- their
  .yaml carries stretto_offsets and inversion_stretto_offsets at 1/2, and a real
  written yaml loads back + validates (stretto_offsets=[(1/2, 0.62)]).

Not done (awaiting operator): commit (no commit without approval); no audition render
to Downloads (this is a dev demo tool, not a composed piece).
