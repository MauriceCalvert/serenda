## 2026-09-03 (10:19) — Canon audition-feedback fixes — keyboard raise, register arch

Operator ear feedback on the Stage-3 audition (2026-09-03): (1) 4-bar lead-in never
acceptable, (2) canon_contrary_Am soprano too high (C7), (3) canon_engine an octave too
low. Fixed issues 2+3 at the ROOT (operator: "cap=illegal, find root cause and fix there").

- ISSUE 3 (octave canon too low): canon_compass now DERIVES the keyboard two-hand split from
  the instrument's right-hand tessitura (voice 0 below tessitura_high, voice 1 an octave under),
  read from the consort keyboard or harpsichord default -- instead of a fixed absolute band that
  overflows a tighter keyboard (the footgun the operator flagged) and sat an octave low. The
  octave canon's upper voice rises ~+10 (mean 63.6 -> 73.6), warns 13 -> 4.
- ISSUE 2 (follower to C7): ROOT = the cell-walk dux drifts monotonically (Am: leader descends
  to the cello floor), and the inversion mirrors that into the follower's ascent to the compass
  top. Fix = a register ARCH: canon_solver._within_arch keeps the dux within +-_DUX_ARCH_SPAN
  (7 steps = 2 octaves) of its opening, so it stays in its register (a real dux span, not a
  clamp). canon_contrary_Am follower 96 -> 88 (E6); the Am dux now arches instead of drifting
  61->48. No canon thrashes; all 0-err. Consort canons re-shaped (operator chose this root over
  preserving the approved C canons).
- ISSUE 1 (4-bar lead-in): recorded the ruling. Engine presets all delay 2 bars (compliant);
  the shipped canon's 4-bar is structural (distance == ground period) and a retire-reason.

GATE: 43 canon tests green (+ a new arch-bound fixture); deterministic; M008 clean; ASCII OK.
Re-auditioned all canons to d:\downloads\serenda\canon_stage3. Docs: canon_engine.md 11.2
(audition fixes), spec 21 (derived keyboard band).
