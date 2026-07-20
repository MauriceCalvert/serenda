## 2026-07-20 (13:25) — Elaboration continuation: applied dominants + snap + suspension-on-sequence + within-span 0175 thread

Continued the elaboration-rhetoric redesign (device_schedule fortspinnung), all four continuation
items, grounded in two corpus passes (bach.db) + code traces. Branch s/elab-continuation.

ITEM 1 -- APPLIED DOMINANTS (the priority, "biggest missing colour"). New opt-in proto pass
_apply_sequence_applied_dominants (planner/harmonic_planner_dominant.py) blooms the descending-fifths
sequence's supertonic->dominant step (degree 2 -> 5) into a secondary dominant V/V, reusing the EXISTING
secondary_target resolve branch so root_pc -- hence the figure seat -- is UNCHANGED and local_key stays
from_key (no "5 semitones off" clash). Wired via applied_dominants=True in device_schedule build_sections
(opt-in; every other genre byte-identical). Corpus (agent A): Bach's steady 2-voice fifths chain is
DIATONIC; one V/V bloom per cycle is the authentic baseline, NOT a full chromatic chain (BWV999/925/779).

ITEM 2 -- NO UNPREPARED DISSONANCE ("fallback is a sin"). The elaborate figure's strong-beat >=8th notes
(relief bars) snap to the nearest chord tone (_snap_to_chord_tone, diminution rule), so the held support
never needs a dissonant fallback. Narrow (only accented long notes; the running 16ths keep the subject's
literal contour, honouring the 2026-07-13 ruling). unprepared_dissonance -> 0 on the audition seed.

ITEM 3 -- SUSPENSIONS ON THE SEQUENCE. Corpus (agent D): the 4-3/7-6 chain's home IS the descending-fifths
sequence; items 1 and 3 are the two guide tones of one seventh chord (raised 3rd resolves up, 7th=suspension
resolves down). D.sequence.down -> spun_suspension; D.modulate -> spun_gesture (kept 3 distinct textures).
NOTE: a held-support family is REQUIRED on the sequence for item 1 -- the locked parallel-6th shadow cannot
carry the raised leading tone without a false relation. Support now excludes the applied-dominant leading
tone (never drone a tendency tone) -> fixes the cross_relation the naive V/V made.

ITEM 4 -- FINDING 0175 (within-span, ear-gated). _thread_bar_octave octave-clamps each bar's figure toward
the previous bar's last note (rigid, shape-preserving), gated on elaborate. All tested seeds now leap <= 2
octaves (the >2-octave leaps are gone); largest remaining seams are intended carrier swaps. The CROSS-span
thread was built then REVERTED (introduced exposed_second on develop seeds for marginal benefit).

STATE: 1007/C (audition seed), 1005/Am, 1007/Am all checker-CLEAN with V/V blooms + suspensions + register
thread. Hard seed 3331/Em keeps a carrier-seam parallel (filed #0177: the legacy device_schedule render path
has no cross-span parallel veto; net fault count vs master unchanged 2->2). Byte-identity verified on
wtc_prelude / invention / minuet. New falsifiable tests (tests/spun_applied_dominant_test.py, 8) + updated
texture-mapping test; lawcheck clean. NOT rendered/auditioned yet -- ear-gated texture change awaits operator.
