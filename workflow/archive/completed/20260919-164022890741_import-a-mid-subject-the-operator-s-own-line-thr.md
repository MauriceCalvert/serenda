## 2026-09-19 (16:40) — Import a .mid subject: the operator's own line through the whole DCP pipeline

The operator asked for the subject generator to accept a `.mid` holding one monophonic soprano
subject and derive its CS, answer and CS2, usable as a custom subject for a piece later.

THE SEAM. The sweep composes a subject, FREEZES it, and solves its countersubject
(`subject_dcp_complex` -> `counterpoint.library.fill_library`). An import replaces only the
composing. Everything downstream is the sweep's own code, unchanged: the countersubject solve, the
derived tonal/real answer, the statement and answer-clean gates, the invertibility certification at
8/10/12, the stretto measurement, the ranking, the manifest, the demo family. No existing module
changes behaviour.

BUILT. `subject_import_{read,grid,degrees,zones,build}.py` -- the mido edge, the 1/16 grid and
bar-exact frame, the degree/contour/alteration reading, the head's note count, the frozen
`Subject`. `subject_dcp_import{,_layer,_write,_run}.py` -- the run over every admitting skeleton,
CS2 layering, the MERGE into the imported tree, the shell. `tools/dcp_subject_import.py`.
`subject_dcp_bridge.frozen_subject_pairs` is the one new engine entry: the complex product's second
half against an already-frozen subject, solved on an invertible frame and CONSTRUCTED on a line one.

THE INVERSION IS EXACT, NOT APPROXIMATE. `subject_import_degrees` inverts
`theory.harmony_scale.diatonic_pos_to_midi` by ENUMERATING it, so the two cannot drift. Round-tripped
over 800 committed rows (both 1-bar frames), 182 of them carrying alterations: zero mismatches.

THREE OPERATOR RULINGS (2026-09-19), all as recommended:
 * the imported tree is its OWN, PIN-ONLY library (`data/counterpoint/imported/`), reached by
   `--subject-library imported --subject <stem>`. No blind seed draw reads it; a re-sweep of a
   committed frame cannot delete it. It ACCUMULATES (a second import merges beside the first, every
   stem stable), which is the one contract whose failure loses his work silently, so it is tested
   directly against real committed rows.
 * only STRUCTURAL rules refuse -- polyphony, a second channel, an anacrusis, an off-grid onset, a
   line past its frame, an opening degree other than 1 or 5, a close off the final slot's triad, an
   ambitus beyond a twelfth. Every other `gesture_legal` check is the COMPOSER's accept/reject and is
   REPORTED by name, not enforced: `is_legal` was refactored to `legality_faults` so the verdict and
   the names are one check.
 * the head's note count is derived (a head arrives on its first longest note, bounded by
   HEAD_MAX_NOTES; `subject_zones`' own proportional split stands in when the rhythm gives no signal)
   and `--head-notes` overrides. It is not bookkeeping: `derive_answer_type` reads the head, so it
   decides whether the answer comes out TONAL or REAL.

TWO THINGS MEASUREMENT CHANGED. (a) Voice 0's sustain cap makes every solve INFEASIBLE for a subject
holding longer than the window's crotchet -- a frozen voice is pinned cell by cell, so the cap on it
is a feasibility artefact; `frozen_subject_pairs` lifts it to the subject's own longest note. Without
this an import would have reported an empty, unexplained result. (b) An import writes BOTH frame kinds
by default: the INVENTION draws the line frame, every other genre the invertible one, so writing one
alone puts the subject out of reach from half the roster.

CONFIRMED END TO END. Probe `.mid` (a committed subject re-notated in D major, 90% gates): read back
note for note, 1 bar, head 2, one admitting skeleton ['I']; 120 solves -> 87 certified rows on the
invertible frame, 120 on the line frame, ~30 s; `--voices 3` gave 44 triples over the top 12 rows.
Then `compose.py --genre invention --seed 1000 --home-key G --subject-library imported --subject
import_probe_00`: 37 bars, 631 notes, **0 errors**, 3 warnings, engraved; the `.brief` carries
`subject_library: imported` / `drawn_subject: import_probe_00` and the trace says `gesture
imported(probe)`. A 1-unit sweep still runs unchanged (233 pairs, 12 invertible).

NOT AUDITIONED, deliberately. The music is entirely the existing engine's and the probe subject was a
copy of a library row, so a Bob checkpoint would be judging the engine, not this change. The audition
that matters is HIS, on HIS own subject.

NOT DONE / KNOWN: a rest inside the subject cannot be committed (a manifest row carries no per-note
sounding length, `emit_gesture` refuses one) so gate times are ignored entirely and a source rest reads
as a longer preceding note -- stated in the readme, not hidden. A 1-bar import is unreachable from an
invention seed that drew a 2-bar subject. `dcp_finalize_manifest.py` would rename imported rows by rank
and must not be pointed at that tree (documented, not guarded).

Tests: 27 new (every refusal ships an input it rejects; the merge contract tested against real rows).
149 targeted tests green, lawcheck clean, M008 measured directly (worst module 44/80, worst function
20/30), validate 453.
