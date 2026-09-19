## 2026-09-19 (19:08) — The final slot is drawn: a subject may cadence onto its own tonic

Operator asked, of the refusal of Scarborough Fair's full 4-bar phrase: "problem with the subject or
engine too rigid?" ENGINE. Then: "make final slot drawn and rerun."

THE ARGUMENT WAS INTERNAL, not corpus. The engine ALREADY accepts tonic-closing subjects: on a 1-bar
frame the single slot IS the tonic, arrival {1,3,5}, which is exactly why the 1-bar Scarborough recast
imported and composed. So "a subject closes on V" was never a principle this engine held -- only what
`build_harmonic_skeleton` happened to do once there were >= 2 slots, via a bare
`skeleton.append(_DOMINANT)` with no citation. (I looked for corpus backing and did NOT use it: the
mined `final_degree` is near-uniform 11.6-17.8%, and the geometry file's own caveat says those 1788
"subjects" are opening top lines with no musical end -- that number measures the EXTRACTION BOUNDARY,
not a cadence. Recorded so nobody cites it later.)

BUILT: `draw_final` on `build_harmonic_skeleton` / `enumerate_harmonic_skeletons` /
`enumerate_sweep_skeletons`, default False so the SWEEP's space is byte-identical -- a sweep composes a
subject to fit its harmony, so the pin costs it nothing; an import must fit harmony to a GIVEN line.
The penultimate-slot "can reach V" bias is dropped when there is no V to reach. Tests assert the drawn
space is a strict SUPERSET of the pinned one (additive, never replacing), that every member is a legal
graph walk, and that builder and enumerator still describe one space.

RESULT: 4-bar minor 7 skeletons -> 26; 17 admit Scarborough's tonic close, including `i iv V i` and
`i III V i` -- the authentic cadence inside the subject. **129 certified rows**, previously categorically
impossible. Row 00 inverts at 8, 10 AND 12.

THE SOLVE BUDGET is now per IMPORT, not per skeleton (`draws_per_skeleton`): 24 draws on each of 17
skeletons would cost hours. One skeleton still takes the whole 24, so every earlier import is unchanged.

COULD NOT COMPOSE IT, and not for this reason. #0490 filed: the countersubject figure mine is 4/4-only.
It blocks the LINE frame in 3/4 (so the import wrote the invertible frame and refused the line one), and
-- the wider reach -- the imitative Form's INVERSION device builds its free counter-line through the same
mine (#0368), so every seed of a 3/4 invention refuses identically (verified 1000, 1001, 1007). The
solver has no 4/4 assumption; only the mined figures do.

OUTSTANDING CLEARED (the misdiagnosis I owed from the Yesterday run): `admitting_skeletons` now also
requires that a skeleton can SPELL the subject, asked of `cell_pos_midi_table` itself -- the grid's own
authority, no duplicated rule -- and `skeleton_refusal` names which of the two reasons applied. The
Yesterday subject now refuses INSTANTLY with "note 6 (degree 1 altered +1) ... cannot SPELL", where
before it ran 360 infeasible solves and then blamed the counterpoint. Four tests, including one asserting
the message does NOT say "countersubject".

Docs updated in the same change (imported/_readme.md, runbook 6b). 133 targeted tests green, lawcheck
clean, M008 measured (worst 50/80, 15/30), validate 454.

STILL UNCOMMITTED on `s/mid-subject-import`, with the whole import feature. The delivered piece
(`d:\downloads\serenda\scarborough_invention`, 1-bar recast, 0 errors) is unaffected by any of this.
