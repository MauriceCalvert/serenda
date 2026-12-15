## 2026-12-15 (19:30) — Harmony first: off-chord beats priced and ranked; CCOCNDXG re-solved to CD25WB6L

Listener fault, publish 025 (Invention in F) bar 2: dominant harmony expected, an implied 6/4 heard, the C-A dyad sounded on three beats, an unmotivated leap to a dissonant G.

Cause: the frozen library row CCOCNDXG (4-4_1bar_bar_3v, skeleton I) put both countersubjects on degree 6 against the subject's held tonic on every beat. The duet objective rewards sixths; nothing in the solve or the library's choices read the skeleton's chord. The B natural is the invention's dominant answer, which this change does not touch (answer_interval 8 against a dominant answer, R12, still unruled).

Fix (his rulings "fix it canonically but keep the subject", "this subject only", "harmony first"):
- counterpoint.law_off_chord: a countersubject SOUNDING off the slot chord on a beat, struck or held, with a one-beat suspension across a chord change excused. Priced lexicographically after the shadow on S x CS1 and on S x CS2 when layered. A first cut counted only struck notes, and the re-solve then held the same 6 across beats 2 and 3.
- subject_generator.subject_dcp_off_chord reads the same rule off stored lines. The per-subject countersubject choice, the receipt's kept combinations and the audition all rank fewest off-chord beats FIRST, then capability. A grail yields to a harmonic ordinary countersubject.
- tools/dcp/dcp_resolve_subject.py (subject_dcp_resolve) re-solves one committed 3-voice line and swaps its rows into the manifest, _readme.csv, provenance.json and the catalogue. Verified: every other row and entry is unchanged, in the same order.
- CCOCNDXG -> CD25WB6L. CS1 is E-F-E, B, E-F-E, C, so every beat is a C-major tone. It inverts at 8 and 10, rung ordinary (was a grail).
- compose_brief_args: the inline-only refusal now names the brief key (subject_stem), not the argparse attribute (subject).

Confirming compose: 025's input.yaml with subject_stem CD25WB6L, seed 4968, 41 bars, 0 errors, 11 warnings. Bar 2: beats 1-3 sound C-E, the subject's G lands under a held E, and its A comes only on beat 4. Delivered as D:\downloads\serenda\025_Invention_F_bar2_chord_fix.mid and .flac.

Owed: a full library re-sweep under the new price and choice (every other row predates them). Seed 4968 without a pin no longer draws this subject, because the brief asks for intricacy grail.
