## 2026-09-04 (09:42) — SG S3: subject shape verbs + accompanied contrary canon

Session s/subject-shape (SG gesture-first, Session 3). All ear-approved by the operator.

WHAT LANDED
1. Subject SHAPE (the flat-subject root fix). The composer's spin was a fixed sequence+neighbour
   chain that flattened every head into a tonic wiggle -- design sg_engaging_subjects_solution.md
   S4.2 step 2 was only half-built. Added the two SHAPE verbs the design names, in a new module
   `gesture_shape.py`: `leap_fill` (a leap answered by a stepwise run -- an arch) and `arpeggio`
   (a broken tonic triad), keyed to the head's gesture in gesture_compose._CLASS_TAIL (scale/hammer
   -> leap-fill, leap/triadic -> arpeggio, neighbour stays a gentle turn). Both REGISTER-AWARE (arc
   away from the compass boundary they start near), so any head stays in a twelfth. gesture_spin
   keeps the small-motion verbs (sequence, decorate); _draft's tail dispatch factored into
   _spin_tail. All three modules under the M008 80-SLOC cap. Bare subjects now have a ~7th ambitus,
   restate their cell, and arrive on the tonic -- operator "shape is right".
2. Accompanied CONTRARY canon (the strict-canon variety fix). A shaped clean-cell subject turns the
   static canon's repetition into an exact literal_repeat error. A STRICT pair cannot modulate to
   escape it: re-auditioning the parked key_plan:journey on the shaped subjects split into two
   failure modes -- an F-using subject clashes at the seam (unwarranted_chromatic), a chord-tone
   subject dodges the clash but also the modulation and still literal_repeats. Structural. So
   (operator's call) the strict pair gets a free bass: new `contrary_accompanied` preset +
   `canon_contrary_accompanied` genre (the contrary pair + a kind:free walking bass, the
   octave_accompanied model over the contrary pair) on the distinct-body sinfonia_trio. Error-clean,
   no literal_repeat; the free bass carries the variety.

RULED OUT / REVERTED this session
- Canon currency eighth-based (a per-genre subject_currency_slice, canon2v): built, auditioned,
  REVERTED -- it regressed dissonance (canon_third 24%->48%) without the "holds" half and did not
  move the ear (both A/B "boring").
- key_plan:journey for a strict pair: RULED OUT (see above), stays parked as the variety mechanism
  for a freely-composed line only (the free bass), never the strict pair. canon_engine.md S11.3 updated.

DOCS: gesture_spin/gesture_compose docstrings; canon_engine.md S11.3 (journey superseded for the
strict pair); data/canon/presets/_readme.md (contrary_accompanied row); canon_contrary.yaml comment;
finding #0349 Update (kept OPEN -- residual: canon_third/canon_fifth want the same accompaniment).

VERIFY: gesture_shape_test + gesture_compose_test 14 pass; compose canon_contrary_accompanied C
seeds 1000/42/7 --intricacy solo all 0-error, no literal_repeat (3-4 tolerated parallel_perfect/
chord_not_stated warnings). Refactor byte-identical (the .note diff is empty).
