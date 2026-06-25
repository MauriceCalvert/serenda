---
id: 80
slug: chordal-voice-leader-the-3c-build
severity: medium
scope: composition_model, episode/solve
rules: [D004, D008, D010]
blocked_by: []
disposition: implemented
---

# Phase 3c — the chordal homophony generator (needs the joint voice-leader)

## Origin

v1.7 Phase 3 (2026-06-23). Phases 3a (the `simultaneity` knob) and 3b
(the max-coincident-attacks rule + checker guard) landed; this is the
remaining 3c — the generator that actually realises a chordal texture on
the keyboard. It is filed rather than rushed because a *correct* chordal
generator couples to the deferred approach-A joint solver, exactly as the
v1.7 plan foresaw ("chordal texture is the case most likely to force
approach A").

## What is already in place (the scaffolding)

- **3a** `ResolvedBrief.simultaneity ∈ {independent, chordal, mixed}` —
  the declarative Texture knob, validated, defaulting to independent.
- **3b** `piece_checker._check_max_coincident_attacks` — the D013
  common-offset guard (at most `voice_count − 1` voices share an attack,
  cadence-exempt), gated on chordal/mixed; the driver passes
  `brief.simultaneity` + `plan.voice_count`.
- **2b** `forces.playability.vertical_veto` — the keyboard two-hands /
  span feasibility check a chordal vertical must pass.
- The `HarmonicGrid` exposes `root_pc` / `chord_pcs` per slot, so the
  chord *tones* are already available.

## What is missing (the build)

A generator that, over the harmonic grid, voices a homophonic texture:

1. **Chord voicing as a unit.** Each slot's `chord_pcs` placed across the
   voices in their registers, the bass on the continuo root (the
   continuo-bass exception, OD-1: the chordal bass is *prior*, frozen
   context, not a co-equal contender).
2. **Voice-led, not stamped.** Block chords moving in parallel make
   parallel fifths/octaves — `piece_checker` flags every one. The chord
   progression must be *voice-led* (minimise motion, avoid parallel
   perfects and spacing breaches between successive chords). This is the
   vertical the joint solve must voice as a unit (D004: separate the
   melodic approach from the harmonic formula) — a greedy chord
   voice-leader at minimum, the joint-3 DP at best. **This is the
   approach-A coupling**: a naive stamp is not shippable.
3. **The 3b rhythm.** One voice held off each shared attack (e.g. a
   syncopated continuo bass under on-beat upper chords) so the guard
   stays clean and the texture never reads as a wooden tutti.
4. **Playability (3c proper).** Each chordal vertical passes the 2b
   `vertical_veto` for the keyboard Forces — hand-reachable and
   reconcilable to two staves.

Likely shape: a `chordal` composition_model (or a Texture-conditioned
render path on the figuration spine — it is subject-free, grid-driven),
whose `render_body` voices the grid chords through the voice-leader.

## Acceptance

A chordal genre composes end-to-end: audibly homophonic, zero
`coincident_attack` faults (3b satisfied at source, D010), zero
`parallel_perfect`/`spacing` errors (the voice-leader works), every
vertical passing the 2b veto, and **operator-accepted by ear** (the
texture is the deliverable; taste is the operator's call —
operator-cannot-read-music). Falsifiable fixture: a block-chord stamp
without voice-leading must FAIL the parallel check (proving the
voice-leader is load-bearing).

Related: 3a/3b (committed), #0075 (the 2b veto), voice_instrument_model.md
§2 (Texture) / §4 (the continuo-bass exception), v1_7_plan.md Phase 3 and
Phase 5c (the joint solver this shares).

## Resolution

Built the chordal homophony generator as a new `chordal` composition_model
(registry-dispatched, no orchestrator edits) plus a `chorale` genre. The
3-voice keyboard chorale composes end-to-end with **0 coincident_attack,
0 parallel_perfect, 0 spacing errors**, every vertical passing the 2b veto;
the existing 5-piece byte-identity corpus is unchanged.

**The model / path.** `composition_model/chordal.py:ChordalModel` subclasses
`FigurationModel` — it inherits the figuration spine (the progression-driven
key journey, the cadence plan, and the figuration spans that cover the body
and build the grid: chordal is subject-free and grid-driven) and overrides
ONLY `render_body`, the realisation seam. The body renderer is the new
`chordal/chordal_renderer.py:render_chordal`. Genre `data/genres/
chorale.genre.yaml` (`composition_model: chordal`, `simultaneity: chordal`,
`voice_count: 3`, default keyboard Forces) and brief `briefs/chorale_probe
.yaml`; genre geometry registered in `formal_planner.GENRE_MIN_BARS` /
`GENRE_BARS_RANGE`.

**The voice-leader (the approach-A frozen fold, OD-1, D004).** The continuo
bass (voice `voice_count-1`) is the chord ROOT per bar, voice-led by step to
the nearest chord tone, rendered FIRST as frozen PRIOR context (an
`InteriorOuter`), never a contender. The upper voices are voice-led against
it through `episode.render_middle.layer_interior_voice` — the shared
free-line-vs-frozen-context solve that is the per-voice core of the
approach-A joint solve (`solve_episode_voice(frozen_neighbours=...)` folds
every pairwise parallel / spacing / strong-beat-dissonance veto over the
frozen voices). The upper voices are placed top-down so each is voice-led
against the bass AND every already-placed upper voice (the chord voiced as a
unit). `layer_interior_voice` was generalised with two opt-in, default-off
parameters (so every existing caller is byte-identical): `register_target_
midi` (anchor a voice ABOVE the frozen context in its own band, not the
mean-of-outers interior position) and `boundary_imperfect_against` (pin the
top voice's span-boundary chords IMPERFECT against the bass — the
figuration model's imperfect-endpoint invariant, which closed the only
remaining defect: a parallel octave at the chordal-span -> cadence-stamp
seam).

**The 3b held-off-voice rhythm (D013, prevented at source D010).** The
continuo bass attacks on the bar downbeat and holds the WHOLE bar (gapless,
on the harmony); the two upper voices attack TOGETHER an eighth after the
downbeat and again at the mid-bar (two half-note chords). The bass falls on
no upper-chord offset, so no offset is ever a full-tutti attack; and because
the bass moves only where the uppers hold and the uppers move only where the
bass holds, every upper-vs-bass motion is OBLIQUE — no upper-vs-bass parallel
is even possible, and the gapless bass keeps the checker's common-offset walk
dense so it reads the oblique steps rather than a false parallel across a
silence.

**The 2b veto wiring.** `render_chordal._veto_chord_verticals` groups every
realised vertical's pitches by physical body and calls `forces.playability.
vertical_veto`; on the keyboard (one `harpsichord` body, all three voices)
this is the two-hands / hand-span check. The upper voices are held in a tight
non-overlapping band (targets 69/64, +/-2) so the two-voice spread stays
inside one hand (<=10 semitones) and the soprano cannot cross below the inner
voice; `driver.harpsichord_scoring(voice_count)` seats all three voices on the
one harpsichord body (the duet default stays byte-identical).

**The falsifiable fixture.** `tests/chordal_renderer_test.py:
CheckVoiceLeaderIsLoadBearing` stamps the same progression as bare
root-fifth-octave chords moved bodily (no voice-leading) and asserts the
parallel-perfect check REJECTS it — proving the voice-leader is load-bearing.
Plus the end-to-end fault-clean assertions, the homophonic-structure
assertions, and the keyboard-scoring/brief tests (10 cases). `validate.py`
OK; `tests/byte_identity_guard_test.py` and `tests/piece_checker_test.py`
green; the existing corpus byte-identical.

**Cascade.** The voice-crossing warning at the cadence stamp (bars 17-18) is
in the shared `render_cadence` 3-voice path, not the chordal renderer — a
pre-existing cadence behaviour (a warning, not an error). Operator ear is the
remaining gate (taste, per operator-cannot-read-music).
