## 2026-07-28 (13:12) — --db for the mined-artefact tools; ids are portable, membership is not (#0201 steps 2-3)

#0201 steps 2 and 3. Every device/grammar tool can now address the repaired corpus BY NAME.
Steps 1 and 4 (re-curation, regeneration) remain the operator's call; nothing was regenerated.

THE PREMISE I WAS BUILDING AGAINST WAS WRONG, and measuring it first saved the work.
Discovery JSONs carry bach.db piece ids, so joining them to a different corpus looked like
the #0200 failure class -- I was heading for a corpus fingerprint stamped into each discovery
and verified on read. Measured instead: 877 ids shared between bach.db and bach_clean.db,
877 with an IDENTICAL sourceFile, 0 different; the 5 pieces p3_segment added took ids
1884-1888, past bach.db's max of 1883. bach_clean.db is a copy-then-delete build, so a
survivor keeps its row id and the new rows cannot collide. An id either means the same piece
or is ABSENT. It never silently means a different one. The fingerprint machinery was
unnecessary and was not built.

This also corrects #0201 itself, which says an explicit-id workset "cannot be moved at all:
its ids are bach.db row ids". They are valid ids in both. bach_prelude 54->47 is seven
NAMEABLE pieces filtered out -- a subsetting decision, not the re-curation the finding
describes. bach_concerto 7->0 stands as a real musical call.

WHAT SHIPPED. --db on device_probe, analyse, extract_type_grammars and build_samples;
device_relations_cli keeps the one it had, now sharing worksets.DEFAULT_DB so the filename
"bach.db" is written once, as a default rather than a fact. device_probe's __main__ moved to
argparse (its positional CLI is unchanged). extract_type_grammars had no CLI at all and now
takes --discovery/--corpus/--db/--out-dir.

THE RESIDUAL RISK IS ABSENCE, and it is gated: corpus_reader.assert_pieces_present guards
every discovery-to-DB join and NAMES what is missing. Ungated, the first absent piece
surfaced as total_bars' "missing/bad metre" -- a lie, since the metre is fine and the piece
is simply not there. Real-corpus proof: extract_type_grammars --db bach_clean.db refuses with
"7 of 54 pieces are not in bach_clean.db: 1612, 1746, 1777, 1797, 1803, 1804, 1810", writing
nothing. An empty join is refused too (the bach_concerto 7->0 case must not analyse nothing
and report success).

THE PAYOFF IS VISIBLE. Piece 45 (BWV942) sampled from each corpus: bach_clean.db yields
0.1875 -- a dotted eighth -- where bach.db has no such value at all, having flattened those
notes to 0.25/0.125. Repaired timing reaching a .note for the first time.

M008: build_samples was at exactly 80 statements, so one added assert tripped the cap. Split
at its natural seam rather than trimmed -- the PURE serialisation half (pitch_name, safe_stem,
header_lines, data_lines, HEADER/META_FIELDS) moved to tools/note_format.py, testable without
a corpus.

#0203 FILED, and it is why the no-regression check earned its place. Re-running
extract_type_grammars with NO arguments and NO code change rewrites 34 of 54 member lines --
only the `bars:` field, every id/mode/path/schedule byte-identical. Not my change: the
untouched total_bars on the untouched bach.db returns exactly the new values. Cause is metre
metadata, not timing -- solving each committed value for the bar_len that would produce it
gives ~0.25 (a bogus 1/4 metre) for every changed piece, and EXACTLY the current bar_len for
every unchanged one, which is only possible if MAX(Offset) never moved. Spec §5.5 is intact;
bach.db's offsets were not repaired and show no sign of it. The regenerated files were
REVERTED -- a corpus-artefact refresh is not a side effect of adding a flag.

Tests: analysis 150 passed, gestures 82 passed. 6 new synthetic checks (no corpus needed, so
they never skip) with reject fixtures per E007: absent ids, empty join, capped id list, and a
gate-ordering check that fails if the gate is removed OR moved after the mining loop, since it
requires the MEMBERSHIP wording that the ungated "missing/bad metre" path cannot produce.
3 new build_samples checks incl. --db with two composers refused. lawcheck clean over all 10
touched files. Corpus opened mode=ro throughout; never written.
