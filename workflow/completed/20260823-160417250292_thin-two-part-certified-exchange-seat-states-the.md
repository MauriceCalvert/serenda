## 2026-08-23 (16:04) — thin-two-part: certified-exchange seat states the episode grid chord (chord_not_stated)

Thin two-part / #0314 chord_not_stated family. Corpus verdict (planner_authority_measurements
S8.11, new): over the strict-2-voice slice (294 movements / 23,470 tHarmony windows) Bach omits
the ROOT 0.0%, the dim-fifth 0.0%, the seventh 0.0%, and the chordal THIRD 17.6% pooled but only
4.7% over a sustained (>=0.5) window. So the checker's calibration (root/dim5/7th essential, perfect
fifth omissible, third omissible only in a directed free tail) MATCHES Bach exactly -- NO
checker-narrowing is warranted. All the sweep's chord_not_stated are a GENERATION gap.

Root cause (traced): every failing episode slot seats via the CERTIFIED development path. The
arpeggio route states root/third/fifth by construction and seats when it can; when it cannot it
falls through to certified-exchange, whose seat gate (counterpoint.certify_slice.seat_faults) calls
check_piece WITHOUT the harmonic grid and filters to TWO_VOICE_HARD_ERROR_KINDS -- which excludes
chord_not_stated -- so it deploys a voice-leading-clean development that leaves the moving half-bar
slot's root or third silent. The joint-solve completion path is essentially never reached here.

Fix (operator ruling 2026-08-23: implement in the certified path). episode.render_certified_exchange
gains an ADDITIVE acceptance criterion _states_grid_chords (pure predicate _slot_stated): a certified
candidate is refused if, over the accumulated context, its two voices do not sound every covered
slot's essential chord tones (root + third + any dim-fifth/seventh; perfect fifth omissible), with
the leading-tone/modal-mixture raise emulated via raised_/lowered_natural_pcs so it matches the
spelled note the piece checker reads. The selection reorders to a chord-stating diminution variant;
if none qualifies it falls through to the joint solve (no fabrication, L030). Mirrors the existing
_clears_seams / clears_cross_rep shape; a slot already stated is byte-identical.

Result (invention --seed 1000, bars 30): chord_not_stated 44 -> 29 across the 8-piece sweep
(Am+prize_Am_985_00 1000-1005, C, Cm); errors 99 -> 74. C_1000 reaches ERROR-CLEAN (1 -> 0). No
regressions (voice_crossing unchanged everywhere; one Am crossing SHRANK 8.3->8.4 while its VII root
got stated), no crashes. Residual chord_not_stated = certified fall-through (no chord-stating variant
existed AND the joint solve drops -- this task, not fully closed) plus Cm bar 32 V/V = the #0314
literal_repeat tile (separate session). Am seeds keep out-of-scope voice_crossing (prize_Am subject).

Bob (blind, C_1000): "Purposeful. Not inert." Real imitation, invertible CS, coherent tonal arch,
clean V-I. Nod not a bow. Faults named -- bar-15 entry crossing+unison collapse (pre-existing;
undetected by the checker = the known unison-collapse gap), the E4->G5 rocket leap (entries), and
repeated-note padding -- ALL trace to entry/CS design, none to the episodes the change touched.

Tests: new tests/render_certified_exchange_test.py pins _slot_stated with must-reject fixtures;
78 targeted tests pass; lawcheck clean; M008 fine. NOT committed -- awaiting operator ear + approval.
