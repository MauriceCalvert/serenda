---
id: 121
slug: fortspinnung-accompaniment-engines-walking-pulse-suspension
severity: medium
scope: src/figuration/fortspinnung/bass.py, period.py, prelude.py, full_prelude.py, engines.yaml
rules: [A003, A005, R015, D013]
blocked_by: []
disposition: implemented
---

# Accompaniment engines: walking bass, pulsing/ornamented pedal, suspension chains

The second-voice vocabulary is one gesture at three densities. `bass.render_bass`
emits `held` / `sparse` / `broken` / `running` -- all a broken chord DESCENDING
from the bass anchor, spelling the current chord VERTICALLY (bass.py: "The
arpeggiation DESCENDS from the bass anchor"). None gives the low voice a
horizontal LINE, a re-articulated PULSE, or voice-leading TENSION. The nine
dissected preludes use exactly those three; this finding adds them as the
Tier-1 texture palette #0120 draws on.

Corpus grounding (bach_prelude_grammar.md): BWV 926 = "figure over ACTIVE bass"
(a moving bass line, not an in-place arpeggio) and its resting voice holds an
ORNAMENTED sustained note (mordent) while the other runs; 7-6 suspensions are
the NCT policy at dominant turns (775/784/942/926). Excluded up front: lockstep
(both hands the same 16th cell, 847) was auditioned here and ruled "no good"
(bass.py note); Alberti bass is galant/Classical and reads as anachronistic
under a Bach prelude -- neither is in scope.

## Engine 1 -- WALKING BASS (buildable now, 2 voices)

A directed low line that CONNECTS chord roots by step, instead of arpeggiating
in place. New `render_bass` mode `walking`: given the current chord's bass seat
and the NEXT chord's bass target pitch class, fill the span's 8th-note-grid
slots with a stepwise diatonic line that departs the seat and ARRIVES within a
step of the next target (a genuine continuo bass, the 926 texture). Passing
tones may be non-chord-tones -- R015 governs (approached and left by step, which
the walk guarantees by construction). Reuse `scale.step_below` + a new
`step_above`; the walk interpolates scale steps from seat to target over the
available slots (larger steps if the gap exceeds the slots, a neighbour turn if
it is smaller). Deterministic in (seat, target, slots) (A005).

Threading: `render_bass` currently has no lookahead. The executor
(`period.render_chord` / `prelude.render_prelude`) must pass the NEXT PlanStep's
bass/root pc as `next_bass_pc`. On the final chord (no successor) fall back to
resolving onto the chord's own root.

Falsifiable (E004): consecutive bass notes move predominantly by step
(|semitones| <= 2), and the leg's last bass note lands within a step of the next
chord's target (it APPROACHES the next root). Reject fixture = the current
in-place `broken` (leaps within one chord, ignores the next root -- so its last
note is NOT near the successor's root).

## Engine 2 -- PULSING / ORNAMENTED PEDAL (buildable now, 2 voices)

Two sub-modes that make the pedal live without leaving it (supersedes the
`_pedal_octave` octave-flip hack, which only dodged the "one pitch for a whole
bar" rule mechanically):

- `pulse`: re-articulate the pedal pitch N times across the span, same pitch
  class -- a steady drum-bass drive (toccata idiom). Like `held` but the span
  is divided into N equal re-struck notes. Falsifiable: N > 1 notes, all one
  pitch class (vs `held` = 1 sustained note); reject = `held` (a single note).
- `ornament`: a written LOWER MORDENT on the pedal tone at the attack -- main,
  lower-neighbour (a diatonic step below, `scale.step_below`), main -- as two
  fast notes, then the remainder of the span sustains. A "living drone" (the
  926 resting-voice mordent). Falsifiable: the main-neighbour-main figure is
  present at the attack, the neighbour a diatonic step below the main, followed
  by a sustain filling the span; reject = a bare `held` (no ornament).

Both are chord-agnostic (they decorate the pinned pedal pc), so they compose
with the pedal engines and the held-bass legs.

## Engine 3 -- SUSPENSION CHAINS 7-6 / 4-3 (BLOCKED on the voicing spine)

The expressive Baroque device: an inner/low voice HOLDS a chord tone across the
chord change; over the new chord that held pitch is a 7th (over the new bass) or
a 4th (over the new root) -- a strong-beat dissonance -- and RESOLVES DOWN BY
STEP to a chord tone (7-6: the 7th falls to the 6th; 4-3: the 4th to the 3rd),
each resolution's target seeding the next suspension down a descending-fifths
span. R015 governs with no exception (prepared, struck as a suspension on the
strong beat, resolved down by step).

Gate: this needs a real inner voice AND a 7th/4th to suspend AND a resolution
target -- none of which exist at bare-root 2-voice emission. It is blocked on
the VOICING SPINE (bach_prelude_grammar.md "Step 0 -- chord-voicing spine":
5-pitch voiced spreads with a structural bass; grammar known-gap "#6 >=3 implied
voices"), which the engine skipped and which has no finding yet -- file one when
the voicing spine is scoped and set this finding's `blocked_by` to it. Do NOT
attempt suspensions at 2-voice bare-root: without a voiced 7th there is nothing
to suspend, and a faked one is an R015 fault, not a suspension.

Falsifiable (E004, once unblocked): the suspended tone is a dissonance on the
strong beat of the new chord and resolves down by step to a consonance; reject
fixtures = resolves up, resolves by leap, or is consonant on the strong beat
(no suspension at all).

## Build order + invariants

1. Engines 1 (walking) and 2 (pulse/ornament) now: extend `bass.render_bass`'s
   mode set (A003 -- the accompaniment vocabulary is data, like the intensity
   scale) + thread `next_bass_pc` for the walk. Each is a NEW value; the
   existing `held`/`sparse`/`broken`/`running` outputs are untouched, so the
   `s1_low.mid` repro golden stays byte-identical (default paths never select
   the new modes).
2. Engine 3 (suspensions) after the voicing spine lands.

All modes are the per-section palette #0120's Tier-1 map selects from (drone /
support / trading, now widened by walk / pulse / ornament / -- later --
suspension). Deterministic (A005), no parallel perfects vs the lead (D013),
each ships with its named reject fixture (E004).

## Progress (2026-07-03, branch s/accompany -- ear-gate pending)

Engines 1-2 BUILT (`bass_engines.py`, a dispatch wrapping `render_bass`;
classic outputs byte-untouched; S1 golden green):

- **walking**: 4 notes/chord on the diatonic bass ladder CAPPED strictly
  below the running figure's floor (the register law); greedy stepwise
  moves, two-rung moves only onto chord tones (consonant skips, R015-safe by
  construction), the last note forced onto a chord tone; the D013 veto at
  every move choice against the lead sampled at true common offsets
  (answer.py's `lead_sampler`, promoted public); continuity via
  `PeriodThreads.prev_walk`; the executor aims each chord at the NEXT
  PlanStep's pin-or-root (own root on the final chord). Measured gait: ~60%
  seconds, the rest consonant skips -- 926's mixed active bass.
- **pulse**: 3 re-strikes per chord of the pedal pitch; composes with the
  pedal-octave rock and the voiced dyad (the inner tone sustains above).
- **ornament**: a written lower mordent (main, diatonic step below, main)
  then a sustain; composes with the dyad.

`textures.STATIC_INTENSITIES` widened by the engine names (the uniform arch
ladder stays the density trio). Shipped map (the ear-gate): stillness leg =
ornament, drive leg = walking, lock = pulse + solo tail. Renders
D:/Downloads/full_prelude_engines_{C,Am,G}.mid; guarded by
tests/prelude_accompany_test.py (broken-ignores-successor, bare-held, and
static-lead-vs-veto reject fixtures).

**Engine 3 is now UNBLOCKED**: the voicing spine landed 2026-07-03
(voicing.py, merged @0bb5279 -- 5-pitch spreads, the structural p1 line, the
seventh vocabulary). Suspension chains are the next cycle's build.

**Residual**: parallel perfects at SEAT seams (the lead's re-seat leap over
a chord-boundary bass arrival) are a codebase-wide un-vetoed class shared
with the dialogue answer's stretch starts -- already present in the
operator-approved renders (C=1/Am=4/G=2) at the same order as the engine map
(3/4/5). Filed as finding #0122 rather than contorting the bass into
octave-displaced dodges.

## Resolution

- **Engines 1-2** (walking / pulse / ornament): built as above and
  EAR-APPROVED 2026-07-03 ("all 3 are excellent"), with the requested
  cadence wind-down implemented the same day (the lock grew to nine steps,
  pulse settling to the dyad via `LegTexture.settle_to`).
- **Engine 3** (suspension chains): built 2026-07-03 on the voicing spine
  (audition waived by the operator -- "skip auditions"). The chain rides the
  spread's inner tone: `LegTexture(suspend=True)` (dyad floors only) marks
  alternating ANCHOR (the chord's third) / HOLD (the previous tone kept)
  steps; HOLD chords gain the `seventh` flag, so on the descending-fifths
  pairing the held tone IS the new chord's prepared seventh (3rd-of-j ==
  7th-of-j+1, degree arithmetic), sounding a 7th over the root and falling
  by step to the next anchor's third -- the chained sevenths of Corelli/846,
  R015-clean by construction. The chain is OPPORTUNISTIC: the drone ledger
  and the zigzagging bass-octave window outrank it (a geometrically
  impossible hold re-anchors, never fakes -- test-pinned dichotomy). En
  route the inner voice's ceiling tightened from the worst-case global cap
  to the EXACT per-chord figure floor (`arch_anchor(i) - ladder_half`,
  voice_spreads ``floors``), widening the mid-piece band the chain lives
  in. Shipped map: the stillness leg suspends over its ornamented pedal.
  Fuller chains (unbroken, or in the soprano register) belong to the
  3-voice / figure-model future.
