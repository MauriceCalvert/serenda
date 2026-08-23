## 2026-08-23 (08:47) — overnight #0314: corpus-warranted checker over-fire corrections (sweep 4->1)

A triage workflow (3 corpus-warrant investigators over canonical.db + a blind perceptual panel +
synthesis) classified the 4 residual invention faults. Two were corpus-warranted checker OVER-FIRES
with verifiably-safe scoped fixes -- landed @e97f05e3, mirroring the retrieved-gesture/omissible-fifth
exemptions and the unrooted_arrival retirement precedent. Two are the operator's.

FIX A -- free-tail chord_not_stated (cleared 1002 30.3, 1004 24.3, +1013 bonus). Direct corpus over 504
strict-2-voice movements / 23,470 tHarmony windows: Bach omits the ROOT 0.00% but the chordal THIRD 17.6%
(11% fast), root present 100% of third-absent windows. Fix: `_omissible_third` + `check_chord_stated
(free_tail_spans=)` makes the third omissible ONLY in an episode's directed free-tail span (root + dim-fifth
stay essential). Plumbed render_episode(tail_span_out=) -> _render_episodes -> driver -> check_piece.

FIX B -- retrieved-final unprepared_dissonance (cleared 1001 34.1). The final is verbatim BWV 606, rigid-
transpose seated, so its opening compound-9th is Bach's spacing (3-5% of stored finals open on a 2nd/9th).
Fix: _check_pair_dissonance(retrieved_spans=) skips a vertical whose BOTH members are in-span; the seam
still fires. Provably safe (a rigid transpose cannot alter an internal interval).

OPERATOR'S CALL -- masked_resolution / exposed_second_over_sustain (1004 24.5): the workflow FALSIFIED the
"Bach produces ~0" memory (Bach: masked ~4.7/movement in 63% of gold-standard 2-voice movements -- Goldberg
a-2, Art of Fugue canons). So family-3 is idiomatic Bach, strengthening the demote case -- BUT a frequency
proxy does not overturn the 2026-08-19 perceptual ruling folded into the DCP gates. Staged, held.

Result: sweep 1000-1004 = 0/0/0/0/1 -> 4 -> 1 (only the family-3 masked remains). Zero regressions across
1000-1013. Ships 7 must-reject fixtures; tests + lawcheck + M008 clean. Session arc: 38 -> 1. Branch
s/0318-voice-crossing not ff'd -- awaits the operator's ear + the family-3 tiering ruling.
