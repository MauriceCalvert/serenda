## 2026-07-31 (22:21) — Finding 0222: orphaned certify family deleted, loss recorded

Operator ruling 2026-07-31: DELETE ALL, ACCEPT THE LOSS. Finding 0222 closed
`implemented` with a Resolution that records the loss rather than pretending it
was covered.

DELETED (11). Under src/corpus/tools/canonical/: certify_agreement.py,
certify_counts.py, certify_junk.py, certify_structure.py, certify_selection.py,
certify_loss.py, certify_recount.py, certify_determinism.py, encoding_quality.py.
Plus tools/corpus/canonical_reselect.py and canonical_dbio.window_notes -- the
half-open tick-window read, which joined tNote -> tTrack -> tSource, none of which
exist. Pre-deletion grep over src/tools/tests/docs/*.cmd for every module name AND
every public name each defines found no live importer outside the deletion set. No
test existed solely for any of them; no test file was deleted.

--adopt ON canonical_build.py: REMOVED, because it was inert. build() calls
create_db (asserts the target does not exist) then create_schema (asserts the DB is
empty), and file_writer states outright that `preferred` stays 0 until selection
runs -- so canonical_select._candidates' `previous` list is always empty, the
would_change/continue branch is unreachable and `adopt` is never read.
build_canonical.cmd never passed it. The flag, the build(adopt=...) parameter and
the dead would_change logging loop are gone; in their place is an assert, because a
non-empty would_change in a from-scratch build means a pass wrote `preferred` early
and the selector's response is to SKIP the write, surfacing far away as certify inv
5. select_preferred keeps its adopt branch (tests exercise it); its docstring now
says no entry point sets it.

THE FINDING'S OWN A007 ARGUMENT WAS WRONG and is corrected in the Resolution. It
claimed canonical_reselect duplicated canonical_build's --adopt. Since --adopt could
never fire, the two entry points were DISJOINT, not duplicates -- reselect was the
only way to re-select over an existing corpus at all. It was deleted as unreachable
dead code, not as duplication. There is now NO entry point that re-runs selection
over a built corpus.

THE FOUR RULES NOW PERMANENTLY UNCHECKED, each re-verified against source:

1. tFile.sha256 is never re-verified against disk. certify_fields checks only
   length(sha256) = 64. Invariant 3 re-reads whatever is at the path NOW and
   compares actuator counts without asking whether it is the file that was loaded,
   so a swapped source passes on the wrong evidence or reports a spurious elision
   failure. What died was certify_determinism's re-hash -- which was SAMPLED (stride
   50, ~38 of 1,884), so the corpus never had a full re-hash and now has none.
2. Notes dropped outside every planned marker window are silently lost and
   uncounted. segment_plan.plan_marker_windows builds
   `bounds = [m.at_tick for m in markers] + [max_tick + 1]`, so the FIRST window
   opens at markers[0].at_tick, not 0; a note earlier than the first marker matches
   no window and plan_file never stores it. `if not mine: continue` drops a whole
   window with no reject row. Invariant 3 cannot see it -- its span is
   MIN/MAX(onset_tick) OF THE STORED NOTES. certify_loss held the only file-side note
   denominator. Bounded: only the marker-split path; filename/track_name/single all
   use (0, max_tick + 1) and lose nothing.
3. Nothing cross-checks the loader's junk / release-doubt CLASSIFICATION against an
   independent implementation. midi_load/note_pairing.py decides
   percussion/out_of_range/zero_duration/overlap_truncated/hanging and nothing
   verifies it. Worse than first stated: certify_fields constrains tNoteJunk.reason
   and tNoteReleaseDoubt.doubt only to non-empty TEXT, not to their vocabularies, so
   an invented reason string certifies green too.
4. The corpus has no parser-independent reader. Invariant 3 imports
   midi_load.source_reader.read_source -- the loader's OWN parser -- so it is
   independent of the database but not of the reader, and a parsing bug cancels out
   on both sides. certify_recount called mido directly and re-implemented the S8
   pairing as a parallel automaton precisely so a loader bug surfaced as a mismatch.

DOCS (doc drift is a defect): canonical/_readme.md chain listing rewritten to the
modules that exist (it still named movement_segment.py, segment_writer.py and
segment_index.py, none of which are on disk); src/corpus/_readme.md;
canonical_corpus_spec.md -- SS10 restated for the gates that actually run
(inv 1..11 described from canonical_certify's own source, 12 recorded as a GAP not
renumbered, with an explicit note that the list is not a superset of the old one),
plus the phase-5 row, the window_notes note at the schema, and SS11's reject-fixture
list brought to reality with a caution not to infer coverage from its length;
canonical_corpus_population.md SS5 and the D7 adoption flag marked superseded /
unreachable; canonical_entity_model.md E14 -- its claim that "tFile.path + sha256 pin
the files exactly" is FALSE and is corrected in place.

NOT DONE, deliberately: certify_decoration.py:24 still cross-references certify_counts
in a docstring analogy. It is owned by another session this cycle and was left alone.
