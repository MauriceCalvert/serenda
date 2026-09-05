## 2026-09-02 (23:53) — Canon engine: the accompanied canon (free bass carries the journey), operator-approved

The 2-voice octave canon was "aimless" (operator's ear). Root cause, established this session:
the octave pair has NO harmonic freedom -- both voices are one line, the self-consonance gate
decides the walk, and a register-target cost on the dux changed the output byte-for-byte nothing.
So the journey cannot be steered onto the pair; it lives in a composed FREE BASS (R-5, the Goldberg
accompanied-canon model). Operator ruled the free-bass direction and approved the result by ear.

Built (canon_engine Form, additive; shipped `canon` untouched, R-1):
- `octave_accompanied` preset (voice_count 3, consort harpsichord3): the strict octave pair
  (voices 0-1) + a free bass (voice 2). key_plan stays `single`; the journey is functional-in-key.
- `canon.canon_bass_plan` (the plan): `plan_journey` read as a functional per-bar progression; an
  ALTERNATING grid -- motivic subject statements (subject rhythm + contour, root-anchored) and free
  running passagework (Goldberg-gait walking cells) -- so all three voices share material.
- `canon.canon_bass` (the realisation): seat the bass an octave below the pair centre, resample the
  fixed pair as two FrozenNeighbours, solve one line via the shared episode CounterpointSolver
  (`solve_voice`, figure_targets = the subject shape). Gate-checked, never derived -> the strict
  derivation invariant (image voices only) is untouched.
- `canon_engine.py`: the dux subject is drawn at voice_count 2 (the pair is a 2-voice subject; the
  bass is composed, not drawn), decoupling the subject frame from the sounding voice count.
  `body_bars = lag x 4` documented as a FEASIBILITY ratio (body/lag cycles; ~4 fast, ~8 thrashes),
  so a shorter lead-in gives a shorter piece. Shipped lag 2 bars -> ~10-bar piece.

Findings that corrected the design: the octave pair can't journey (soft cost is a dead lever);
length is coupled to the lag by the solve; the bass is motivic+alternating, not a mined-rhythm walk.
figure_targets is a soft pull -> the bass reproduces the subject rhythm exactly, contour gesturally,
not a literal pitch-quote (a literal quote would need a cell-placer, unbuilt).

Gate: canon_engine C seed 1000 = 10 bars, 0 errors, 13 warnings (voice_crossing/chord_not_stated,
tolerated R-4/R-5); seed 42 = 3 warnings. Strict invariant clean. 49 canon tests + 4 new bass-plan
tests green; full lawcheck green; M008 clean (canon_bass 56 / canon_bass_plan 57 SLOC). Docs updated
(canon_engine.md 11.1, presets _readme). Renders: d:\downloads\serenda\accompanied\canon_engine_C_{1000,42}.
