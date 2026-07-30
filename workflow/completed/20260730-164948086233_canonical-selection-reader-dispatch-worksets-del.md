## 2026-07-30 (16:49) — Canonical selection + reader dispatch: worksets deleted

Operator rulings 2026-07-30 (all three §13 decisions): resuscitate the whole Tier-1/Tier-2
stack against canonical.db; delete the unreliable work-sets and redo them later; extend
the canonical pipeline rather than writing a sidecar; and the durationDoubt flag must be
carried AND its consumers forced to decide. Bottom line: one `.cmd` under tools/ running
the complete analysis engine, with any unexercised code flagged and explained.

This entry covers phase A (selection) and the harness half of phase B (reader dispatch).

DELETED -- `analysis/io/worksets.py`, the six descriptors, `worksets_test.py`. Two of the
six pinned raw bach.db piece ids, which is exactly how they died: ids are reassigned by
every rebuild. The dedup tiebreak (`most_tracks`/`max_id`) was not repointed but REMOVED --
`tEncoding.is_canonical = 1` already picks one encoding per movement by the §6 quality
vector, which is strictly better. `selection_test.check_no_duplicate_encodings` asserts
that precondition rather than assuming it, so if a future corpus broke it the deletion
would be caught rather than silently wrong.

BUILT -- `analysis/io/selection.py`: movements addressed by CATALOGUE (`BWV 846`), never
by row id, because the catalogue survives a rebuild and ids do not. `Slice` +
`select_movements` + shared argparse wiring (`add_slice_args`/`slice_from_ns`) so ten CLIs
do not each hand-roll the flags. `analysis/io/reader.py`: `load_any`, the ONE place that
chooses between the two readers, extracted from `piece_digest`'s private copy (A007 -- the
second copy is the one that drifts) and dispatching on the DB's schema rather than on a
caller's flag, since a wrong flag misjoins ids instead of failing.

FLIPPED -- run.py, features.py, form_digest.py, piece_digest.py and six device tools.
Verified end-to-end against the live corpus, not just unit-tested: features/form_digest/run
all execute over a `--catalog BWV --numbers 846` slice, and piece_digest reads movement 480
as "BWV 846 1.Prelude, 36 bars" -- the rebar is right (the legacy corpus reported 145).

Doc drift fixed in the same change: four modules and `io/_readme.md` named the deleted
`analysis.io.worksets`. `tests/import_root_test.py` pinned `analysis.io.worksets` as a
must-resolve module and correctly went red on the deletion -- repointed to
`analysis.io.selection`.

BLOCKER FOUND (sequencing, not a defect): `analysis/gesture/gesture_regions.py` selects on
`vPiece.Tracks` and reads `vPiece.InferPitch`. Canonical.db has neither -- §13 rules
InferPitch/InferMode/Polyphony to be decoration-layer judgements that are NULL "until that
layer lands, never back-filled". So the gesture leg cannot repoint until decoration exists;
phase B is not independent of C/D and must follow them. `build_samples.py`/`build_mini.py`
carry their own legacy SQL and are still to do.

Checks: 200 tests pass (197 analysis + import root) against the real corpus, zero skips;
lawcheck clean on every touched file. Tests repointed off the deleted work-sets:
corpus_reader_test picks any legacy piece straight from vPiece (it tests the LEGACY
reader's ordering contract, so its corpus must stay legacy); features_test and run_test
moved to a canonical BWV-846 slice, keyed on counts never on ids; the #0155 rebar
regression stays on the retired bach.db deliberately, because canonical rebars correctly
and moving it would make the check vacuous.

No audition: harness infrastructure, emits no music.
