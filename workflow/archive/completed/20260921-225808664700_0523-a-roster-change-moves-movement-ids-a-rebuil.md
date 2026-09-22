## 2026-09-21 (22:58) — #0523: a roster change moves movement ids, a rebuild does not -- 598 of 598 stable

#0523 closes. The id question is answered: every staged id the engine or a mine can reach is
current, and the one artefact still carrying pre-split ids cannot be reached by any id join.

Measured against canonical.db @ 2026-09-21T16:14:30 (1976 movements, 1507 works, 1823 files,
3,516,907 notes -- confirmed independently).

All six pipeline slices are CURRENT. Only ONE stale-stamped artefact carries raw movement ids:
motion_preludes/break_grammar.yaml, 20 of them. Every other stale-stamped artefact carries
values and no ids. Those 20 ids are all wrong -- resolved through the full join chain rather
than vMovement (preferred-only, which hides a stale id landing on a non-preferred row), 16 now
address a different WORK and the other 4 a non-preferred row of the right work. No live path
joins them: the compose-time reader (planner.break_grammar_vocabulary) keys members by the BWV
label and never touches `movement:`, and mine_half_bar_clock._members stamp-checks first.

The premise "movement ids do not survive a rebuild" is REFUTED. What moves an id is a ROSTER
change, not a rebuild. The 2026-08-03 -> 2026-09-17 cello split moved every id above ~375 by
+37; the 2026-09-17 -> 2026-09-21 same-roster rebuild moved NONE -- 598 of 598 staged ids
re-select to the same id (all 592 across the twelve nvoice/ topics, plus cello_preludes' six
and its BWV 1006 comparator, id 770, which the independently-staged 2026-09-21 preludes slice
also gives).

That matters now: cello_preludes/ and every nvoice/ topic read STALE while their ids are in
fact correct. A session acting on stamp evidence alone would re-mine the live N-voice
workstream's corpus half to change nothing. The wording was corrected in mined_slice's
assertion message, corpus_provenance's identity docstring, src/analysis/io/_readme.md and
data/mined/_readme.md, which now carries the measurement table. The gate was NOT relaxed --
ran_at stays in the identity, and the docstring now says why that conservatism is deliberate:
a stamp cannot tell the two events apart, so it refuses both.

countersubject_span.yaml was both hard-stopped and stale. Resolved without picking a side: its
header read as a present-tense claim about the catalogue, which is false since BWV 873 was
fixed at source, while the DATA legitimately still reads the old key. The header now says
exactly that, the emitter in tools/mine_countersubject_span.py was fixed to match so a future
regeneration writes something true, and _corpus/_readme.md was updated where it described the
header in words it no longer uses. Not one datum changed.

sinfonias/weave_grammar.yaml was missing from data/mined/_readme.md's enumeration of
deliberately-stale artefacts -- it spells its stamp `corpus_stamp:` rather than `corpus:`, so a
grep for the latter misses it. It is values-only but read live at compose time, so it belongs
in that list.

Gates: lawcheck exit 0 on the three changed .py files (proven falsifiable -- a planted
unjustified try/except gave exit 1); validate.py exit 0; targeted pytest 43 passed
(mined_slice, corpus_provenance, span_law, discovery_stamp). No behaviour changed: assertion
messages, docstrings and readmes only, so nothing is ear-gated.

Still owed and NOT filed (the operator approves every finding): the corpus-WIDE tables moved by
the #0461 roster change -- {preludes,inventions}/register_frame.yaml, _corpus/close_shape.yaml,
_corpus/genre_length.yaml, _corpus/countersubject_span.yaml, motion_preludes/{break_grammar,
prelude_journey}.yaml, sinfonias/weave_grammar.yaml. Each is a ruling plus an ear, not a
refresh. The refuted rebuild wording also survives in selection.py, selection_source.py,
workflow_args.py, src/analysis/_readme.md, tools/analysis/analysis_engine.py and five
Tier3_Design documents including canonical_corpus_spec.md S13 -- S13 is NORMATIVE, so softening
it needs a ruling and none were touched.
