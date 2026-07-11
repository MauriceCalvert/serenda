## 2026-07-11 (20:57) — WTC tonal-arch DIRECTION + spacing ceiling removed

Resumed gesture-stream (#118) with the newly-available WTC prelude catalogue
(docs/Tier3_Design/wtc_prelude_analysis). Operator chose the WTC tonal-arch
DIRECTION thread over P4 imitation.

DIRECTION reshape (composition_model/gesture_stream_direction.py): replaced the
generic symmetric arch with the WTC prelude's verified single tonic-arch
(form_dossier.md):
- melody = late-apex arch (climax ~70%, the dominant-preparation seam, not mid);
- bass = register-descent pedal-gathering (sinks to a low pedal and holds it, 846
  bass 59->36), monotone, never an arch;
- density = uniform busy for the whole body, thinning only in the final phrase
  (846 terminal collapse 16->9->0.2 n/bar), decoupled from register.
Kept _needs (tonal, peak-keyed) and _lead_schedule (P4 conversation). Added
falsifiable tests (gesture_realize_test): peaks-late, gathers-to-held-pedal,
uniform-busy-then-thins. compose seed 1001 -> 35 bars, 0 errors.

Spacing ceiling removed (operator ruling): the wide WTC spread raised 131
_check_spacing warnings. Measured Bach: all 48 WTC preludes exceed 30 st (pooled
p99=36, max=44; BWV869 20% of instants over 30) -- the gate flagged real music.
Deleted _check_spacing + its wiring + the `spacing` fault kind; kept
PIECE_MAX_SPACING_SEMITONES as a generator voicing guide only. Inverted the test
to check_wide_spacing_is_not_a_fault. Recompose seed 1001 -> 0 warnings. Docs
updated (piece_checker.md, strasheela.md, constants_piece.py comment).

Rendered mechanical harpsichord to D:\Downloads\gesture_stream_WTC_C_1001.flac.
AWAITING AUDITION. If it reads hollow, the next lever is the realiser (figure
should span the gap like 846), not the ceiling -- mine measures wider than Bach
(median gap 28 vs 18). Tests: 91 pass (checker+planner+gesture). No commit yet
(awaiting approval).
