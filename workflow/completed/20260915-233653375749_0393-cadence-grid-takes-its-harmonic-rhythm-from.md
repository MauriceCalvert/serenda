## 2026-09-15 (23:36) — #0393 cadence grid takes its harmonic rhythm from the stamped template

Branch s/f0393-cadence-grid-rhythm, uncommitted, commit pending operator approval.

Root (L017): a cadence's harmonic rhythm was authored twice, in the template durations and in the
planner's fixed half-bar protos. In triple metres final_neighbour's beat-2 dominant, and the soprano
leading tone over it, fell in the iv slot and stayed natural. Every downbeat-landing final planned
a held V under its tonic.

Authority: the template's bass line (cadence_template.bass_harmonic_rhythm). The planner keeps
WHICH harmonies each cadence type plans; each starts where the bass moves. The renderer refuses a
grid split where the bass does not move. Retrieved finals keep their half-bar annotation. The
trace tags off-barline slots with the exact offset (bar N+1/4). Corpus basis, from data/mined
decorated: every minor triple-metre final sounds the raised 7 on a beat and lands the tonic on
the downbeat.

Confirmed once against the pre-change worktree:
- sarabande Am/1003 and 1022, minuet Am/1020 and 1023, hornpipe Am/1052 and 1059: the approach
  G4 becomes G#4 as the only .note change (2 .mid bytes), 0 errors.
- 1003 and 1020 lose their chord_not_stated and unrooted_arrival warnings.
- bourree Am/1003 (4/4) and minuet C/1000 (3/4 grande) are byte-identical in .note and .mid;
  the bourree also loses its 2 warnings.

Pitch exposure over seeds 1000-1999: 182 of 1000 minor finals in sarabande, minuet and hornpipe
(the tenths; octave closes draw a suspension). prelude_arch in triple metres: 482 of 1000.

Tests (targeted): 247 passed, with the new cadence_harmonic_rhythm_test (91) carrying the
must-reject fixtures. Lawcheck new-only is clean; cadence_render_pipeline stays at 80 statements.

Bob -> Chaz on sarabande Am/1003 (Bob inline, NOT isolated; the background read returned nothing):
- Y (the branch) is chosen over X.
- Neither is fit, for faults that are byte-identical on both sides (gait rhythm, re-struck bass,
  fifths at bars 13-14, the final bass drop).

Open for the operator:
- The tenth close's 7 now leaps a diminished fourth to 3 in triple metres too (pre-existing in 4/4).
- One forced line of canon plumbing: canon_grid_infer forwards metre.
