## 2026-07-11 (16:28) — Gesture-stream P3: direction-in-deploy + realizer + model (finding #118)

finding #118 D3/P3 on s/gesture-stream-d3. Operator held the naive build (D3 deterministic probe
"needs rework"); directed BOTH: (1) DIRECTION into deploy, (2) real realizer. Built both + the model,
rendered a fresh probe (D:\Downloads\gesture_stream\gesture_stream_C_42.flac, harpsichord).

WHAT (steps):
1. A009-forced RELOCATION: the composer cannot import analysis/ (check_a009 forbids src->analysis).
   Moved the grammar CONTRACT + LOADER + DEPLOYER to src/gesture_stream/ (grammar_verbs/grammar/deploy);
   mining (analysis/gesture_mine.py) now emits the YAML dict directly (analysis produces data/), the
   classifiers stay in analysis/. Re-mined YAML is byte-identical (same safe_dump).
2. DIRECTION into deploy (the crux): deploy(grammar, bars, needs) takes a per-voice per-bar need in
   {-1,0,+1}. On a directed bar it DROPS the opposite-direction scalar/skip verbs and ranks the matching
   ones ahead of the directionless (neighbour/leap/repeat), then the position schedule picks within the
   goal-side pool. Deterministic (A005), grammar-faithful, fixes the marginal-top repeat x run stutter
   OPENING. Falsifiable tests: rescues the stutter, net ascent vs descent, backward-identical at need=0.
3. REALIZER (figuration family figuration_gesture + _figures): per bar each voice's tonal verb -> a
   diatonic contour (even index = chord tone, consonant by construction), rhythm verb -> onset pattern,
   seated near the arc register target (voice_base_pos). Melody figures on the chord THIRD (a 10th over
   the held-root bass) so no parallel octaves; bass is a held/pulsed root (oblique; active bass = P4).
4. MODEL GestureStreamModel (mirrors FigurationModel) + GestureStreamPlan (primitive dataclass) +
   gesture_stream_direction (arc arch trajectory in separated bands -> targets + needs -> deploy) +
   registry + data/genres/gesture_stream.yaml + legality.yaml form/occasion + formal_planner bar range.

VERIFY: compose --genre gesture_stream --home-key C --seed 42 -> 32 bars, 183 notes, 0 errors (was 38
parallel-octave faults before the figure-on-third + oblique-bass fixes). lawcheck clean; 26 gesture tests
pass; prelude+minuet still compose 0 errors (FigurationSpec field default None, no regression).

BOB (perceptual, from the .note): the OPENING is a clean ascending 16th run (E5->E6), not the old
stutter -- the direction fix reads. The busy bars climb and arpeggiate with real shape; the register
arch is audible. BUT ~half the bars are a single sustained note (start-stop), two bars (11, 14) are six
identical repeated notes (repeat x run), and the bass is a held/repeated single root -- functional, not
conversant. Shaped and directional, but sparse and mechanical in stretches; a figured upper line over a
static continuo, not yet a 2-voice conversation.

CHAZ (architectural): DIRECTION is wired (tonal plane biased by the arc arch; opening fixed). The
weaknesses are structural and known: (a) the RHYTHM plane is still the pure (bar mod k) cycle -- no
density signal -- so it rotates run/other/sustain mechanically, hence the single-note bars; (b) repeat x
run renders six identical notes (the realizer has no cross-bar variation, A005); (c) the bass tonal
stream is deliberately unused in P3 (oblique held/pulsed root for parallel-safety) -- the active/
answering bass is CONVERSATION, P4. Next levers: a tension->rhythm-density DIRECTION on the rhythm plane;
a less-dead repeat realization; the P4 CONVERSATION bass.

NOT MERGED -- ear-gated. Awaiting operator audition of the FLAC before commit/merge.
