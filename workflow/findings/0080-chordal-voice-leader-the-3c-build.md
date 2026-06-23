---
id: 80
slug: chordal-voice-leader-the-3c-build
severity: medium
scope: composition_model, episode/solve
rules: [D004, D008, D010]
blocked_by: []
disposition: open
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
