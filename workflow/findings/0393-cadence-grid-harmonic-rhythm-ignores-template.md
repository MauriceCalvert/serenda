---
id: 393
slug: cadence-grid-harmonic-rhythm-ignores-template
severity: medium
disposition: open
scope: planner.harmonic_planner_cadence
rules: [L017, L010]
blocked_by: []
---

# The cadence grid's harmonic rhythm ignores the stamped template's own

Surfaced 2026-09-15 while fixing #0387 (the minor Picardy double raise), as the second observation
the #0346 A/B left untraced: "the approach G4 falls in the planned iv half, so no leading tone is
spelled". It is NOT the same defect as #0387 and is filed separately so that fix stays one change.

## Problem

`harmonic_planner_cadence._cadence_bar_protos` builds every 2-bar full cadence (PAC/IAC/DC) with ONE
fixed harmonic rhythm: the approach bar split at the HALF bar (`PD | D`), and the resolution bar
split at the half bar as the composta-style held dominant (`D | T`). The cadence renderer then
stamps whichever template the family drew, and spells it against those slots. Two drawn templates
do not have that rhythm:

1. **Triple metres put the dominant before the half bar.** `final_neighbour` (and `final_ninth`,
   `cadenza_finale`) in 3/4 play bass `4 (1/4) 5 (1/2)`: the dominant starts on beat 2 (rel 1/4),
   but the grid's D slot starts at bl/2 = 3/8. The soprano's degree 7 in `final_neighbour` also
   starts at 1/4, so `spell_line` looks it up in the PD (iv) slot and leaves it NATURAL. The same
   holds in 3/8 (7 at 1/8, split at 3/16), 9/8 (3/8 vs 9/16), 6/4 and 3/2 (1/2 vs 3/4). 4/4, 2/2,
   2/4 and 6/8 are aligned. So every minor `final_neighbour` close in a triple metre -- octave or
   tenth -- closes WITHOUT its leading tone (a minor-v cadence), and in the Picardy tenth the soprano
   then leaps G natural -> C# (an augmented fourth).
2. **Downbeat-landing finals against a held-dominant resolution half.** `final_neighbour` lands the
   tonic on the resolution downbeat for the whole bar, but a non-Picardy resolution bar is planned
   `D | T`. The Picardy branch alone was re-planned as `T | T` (the 2026-08-20 grid warrant), which
   is why only it is warning-clean.

The root is one: the cadence's harmonic rhythm is authored twice -- in the template's durations
and again as the planner's half-bar protos -- and the two copies disagree (L017).

## Repro

Master `ff98a95f`, `tools/compose.py --genre sarabande --home-key Am --no-pdf`:

- **seed 1003** (final `final_neighbour` IAC, minor tenth): bar 20 soprano A4 G4, bass D2 E2 --
  G natural, no leading tone; bar 21 C5 over A2. Checker: `chord_not_stated` (bar 21 beats 1-1.5,
  "the V of A minor plans E G# B, but E G# B never sound") and `unrooted_arrival` (bar 21, bass A
  on a planned V).
- **seed 1022** (final `final_neighbour` IAC, Picardy tenth): bar 23 soprano A4 G4 over D2 E2 --
  again G natural; the #0387 fix makes bar 24 C#5, so the soprano leaps an augmented fourth.

Exposure, from the pure final draw over seeds 1000-1999 (minor, `authentic`, 3/4): `final_neighbour`
octave 300 + tenth-minor 84 + tenth-Picardy 98 = 482 of 1000 minor 3/4 finals lack the leading tone.

## Impact

Every minor sarabande and minuet (3/4) and hornpipe (3/2) whose final draws `final_neighbour` ends
on a leading-tone-less cadence. Major keys are unaffected in pitch (the leading tone is diatonic) but
carry the same slot misalignment.

## Fix sketch

Derive the cadence bars' slot boundaries from the drawn template's own bass rhythm (the onset of
each bass degree), so the grid and the stamp state ONE harmonic rhythm -- rather than a fixed half-bar
split. Needs its own analysis first: which templates share `_cadence_bar_protos`, what the corpus says
about the minor triple-metre final's leading tone, and the byte-identity blast radius (every
triple-metre full cadence re-spells).
