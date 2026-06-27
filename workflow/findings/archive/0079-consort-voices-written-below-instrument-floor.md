---
id: 79
slug: consort-voices-written-below-instrument-floor
severity: medium
scope: planner/register, episode/figuration
rules: [D010, D011, A006]
blocked_by: []
disposition: implemented
---

# Consort lines are written below their instrument's floor (the prevent side of #0074)

## Origin

Surfaced the instant the #0074 per-voice compass clamp landed
(2026-06-23). With the global union band gone, the three-voice sinfonia
consort (alto / tenor / bass recorders) reports **35 `range` errors** on
seed 42 — and every one is a voice dipping *below its instrument's
floor*, never above the ceiling. The notes were always there; the union
band masked them. #0074 is the detector (driver gate); this is the
generator-prevention side it exposes (D010: guards detect, generators
prevent).

## Current behaviour (the defect)

The register / octave selection that places each consort voice does not
clamp the voice to the *floor* of the instrument actually scored to it.
Measured on `output/p2a_sinf/sinfonia_C_42` (forces = recorder_alto
[65,88], recorder_tenor [60,83], recorder_bass [53,76]):

- voice 0 (alto, floor 65): pitches 59, 60, 62 — a third below the floor.
- voice 1 (tenor, floor 60): pitches 47–59 — up to a seventh below.
- voice 2 (bass, floor 53): pitches 35–38 — a sixth below.

All three voices drift under their instrument. The keyboard genres are
unaffected (one body, the union compass is the whole keyboard), so this
is specifically a consort defect: the per-voice planning bands either use
a register frame wider than the scored instrument, or an episode/entry
transposition pushes the line under the floor with no compass re-anchor.

## Requirement

The generator keeps every consort voice inside its scored instrument's
compass at the point the register/octave is chosen (D010 prevent), voice-
agnostically (D011), reaching the instrument through the scoring model
(A006) — not a downstream transpose-up fix (D008, and "functions that fix
are illegal"). The #0074 gate must then report **zero** range faults on a
clean consort compose.

## Repro

`python tools/compose_cli.py briefs/sinfonia_probe.yaml --seed 42 --out
output/x` → 35 range errors, all below-floor (trace `kind:range`).

## Acceptance

A clean consort compose (sinfonia, several seeds) reports zero range
faults from the #0074 gate; the falsifiable fixture is a consort whose
planned register, before the fix, placed a voice below its floor — the
generator must now lift the plan into compass, and a test asserts the
chosen register/octaves for each voice lie within
`scoring.assignments[v]` range. Keyboard genres stay byte-identical.

Related: #0074 (the gate that exposes this), #0075 (the full reach
model), voice_instrument_model.md §5, playability.md §8.

## Resolution

The register / octave SELECTION is now compass-aware everywhere it is
chosen, reaching each voice's scored instrument through the scoring model
(A006, D010 prevent, D011 voice-agnostic), with the keyboard byte-identical.

**Exposition (the measured defect — 30 of 35 seed-42 faults, all
below-floor).** `exordium_section.render_exordium` now takes `scoring` and
seats each voice in the band of its own body. The first voice picks within
its band (`_pick_voice_octave` parameterised with `floor`/`ceiling`); the
former blind octave stack `first - (voice - first)` becomes a *preference*
that a consort voice anchors into its own band (`_anchor_octave_in_band`),
and the collision dodge (`_find_safe_octave`) prices floor/ceiling against
that band and — for a consort voice — hard-excludes any octave that leaves
the compass when an in-band octave exists (`band_is_hard`, R014: range never
relaxed). Voices that share a body (a keyboard's two hands) keep the historic
shared frame and blind stacking, so the keyboard is byte-identical. The
floor-only fallback in `_pick_voice_octave` (which could park a wide line
above the ceiling) was replaced by a least-breach choice.

**Entry / episode / cadence (the rest #0074 exposed).** The entry planner
(`_fit_and_assign`), the episode emit (`_degrees_to_notes`), the development
entry emit (`entry_renderer.render_entry`), and the deceptive-cadence bass
(`cadence_renderer`) all seat each line in its voice's compass via the new
single-source `Scoring.voice_planning_band()` and the shared
`best_octave_shift_into_compass` (a re-anchored / transposed line whose
stored octave left the compass is shifted by whole octaves into it before
spelling; contour and degrees preserved, L025). The keyboard's wide
single-body band yields a zero shift, so it is byte-identical.

**Result.** Seed 42: 35 → 2 range faults; the 30 below-floor stacking faults
are gone (alto/tenor/bass now sit at medians 77 / 71 / 65, a real bass
floor, no register inversion). Seed 13: 0. The episode/cadence anchor
overflow (mixed above/below, bars 11-30) is gone. The keyboard byte-identity
guard passes unchanged (`-k "not sinfonia"`); all four sinfonia goldens were
regenerated (deliberate musical change — voices lifted / anchored into
compass): `sinfonia_C_42` c0a004f1 → ac38cf15, `sinfonia_C_7` 0677d414 →
106f74aa, `sinfonia_Em_42` d2f5b52d → 28283032, `sinfonia_G_7` 7bdd532b →
65da84f2.

**Residue (filed #0098, not this finding's class).** A subject/answer wider
than the narrow recorder compass can poke one semitone past an edge at every
integer octave — the octave answer's leading tone falling a semitone below a
recorder whose floor IS the tonic (seed 42 bars 4/27), and wide subjects
(seed 256). The octave choice is provably least-breach; the residue is a
generator-side subject-span-vs-compass conflict the diatonic octave grid
cannot remove. It is a different defect class from the blind octave stacking
this finding measured; #0098 owns it.

Falsifiable fixture: `tests/consort_register_floor_test.py` reconstructs the
pre-fix blind octave stack on the real sinfonia consort band, asserts it DID
drop a voice below its floor, and asserts the band anchor now keeps every
voice in compass (`CheckFalsifiability`).
