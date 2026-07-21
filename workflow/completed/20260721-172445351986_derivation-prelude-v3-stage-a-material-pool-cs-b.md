## 2026-07-21 (17:24) — Derivation prelude v3 Stage A: material pool + CS-body B + rhythm + no minims

Operator v2 feedback (2026-07-21): ideas switch too slowly; needs >= 2 DISTINCT ideas
A+B (B not just the subject reworked); a generational tree (C<-A, D<-B, E<-C, F<-D in
varying voices); ~40 bars no unintended repetition; richer rhythm (dotted/16ths/32nds --
"constraining to 0.5 of the vocabulary"); NO minims ("not a minim anywhere, 2 in a row
bad, 4 awful"); modulate; original ending. Plus genre ruling: subject+CS = imitative;
a prelude is NOT -- use the CS as raw material, not a fugal answer (let it ride for now).

STAGE A built + clean (s/seed-audition), grounded in two mining workflows (CS/modulation/
ending machinery + a 5-prelude rhythm-vocabulary mine: the little-prelude idiom is
DOT-FREE, variety = within-bar 16th passing over an 8th pulse, 32nds are ornament-signs):
- TWO distinct roots: A = subject head (kopfmotiv); B = the countersubject BODY (past the
  inverted-head prefix -> melodically independent, NOT imitative). cs_body_cell/cs_body_seats
  added; dead tail_* adapters removed.
- MATERIAL POOL (planner/derivation_pool.py): ideas carry a generation; draw_parent biases
  to deepen -> a real tree (verified seed 1000 reaches gen 5 with branches: C<-B, D<-C,
  E<-D, plus subdivide/lift branches off D/E). perturb() guarantees no accidental exact
  repeat of a derived cell.
- NO MINIMS: spun_gesture (held-drone = minims in any metre) BANNED from the body; the body
  is all moving textures (dialogue peer / parallel-6th shadow), alternating per pair. Minim
  guard asserted. Result: 5/618 notes >= half-note (all cadence sustains).
- RHYTHM: elaborate=True (developing-variation relief) + subdivide_cell (on-grid passing
  16ths, NOT dotted per the mine) -> 8ths/16ths/quarters, ~2.2 distinct durations/bar.
- 40-bar default; A005 deterministic; seeds differ 855 rows; 0 errors both seeds.
- Carrier-swap (figure-in-bass) DEFERRED: _BASS_LED_SUPPORT_LIFT (octave) + 1-bar spans =>
  2-octave voice-0 seam leaps (physical_leap). Voice variety currently via the moving
  textures; literal figure-in-bass needs cross-span register threading (next).

STILL TODO (explicitly requested, next iteration): (B) MODULATION -- a key journey with
passing modulations, per-bar from_key, no interior cadence (risk = the local_key/degree
frame class that just crashed the fugue engraving, finding 0179); (C) MATERIAL ENDING --
the relaxed LastCadenceIsAudible now permits a decorated non-PAC (Phrygian/IAC) close.
22 tests green; lawcheck clean. Audition: d:\downloads\prelude-derivation-v3\ (Dm 1000/2000).
No commit.
