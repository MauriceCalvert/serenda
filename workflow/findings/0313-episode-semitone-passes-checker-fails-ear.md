---
id: 0313
slug: episode-semitone-passes-checker-fails-ear
severity: medium
disposition: superseded
scope: src/episode/render_repetition_solve.py, src/checker/piece_checker_dissonance.py
rules: []
blocked_by: []
---

# An episode vertical minor-2nd passes check_piece's whole-piece tiers but the ear rejects it

Operator ear verdict (2026-08-19, audition of the invertibility-reframe demos): *"prize
dissonance at bar 16 b3+c4."* Confirmed and root-caused; **pre-existing** (the pinned
`prize_C_0_33` compose is byte-identical to the D3 baseline — the reframe is behaviour-
preserving on notes — so this clash is in that baseline too).

## Repro

```bash
python tools/compose.py --genre invention --home-key C --seed 1000 --subject prize_C_0_33 \
  --out output/dbg/semitone
```

Bar 16 of the MIDI, beat 2 (the operator's "b3" = the third quarter-position counting the
bar's B3 pedal; the offending vertical):

```
b1.0  v0 C4 (60, dur 1/8)      <- upper voice
b1.0  v1 B3 (59, dur 1/4)      <- lower voice, sustains under it
```

The upper voice C4 sounds a **semitone ABOVE** the lower B3 (a minor 2nd / the "b3+c4" clash),
beats 2 to 2.5. `check_piece` does **not** flag bar 16 (it is absent from the pinned compose's
13-error list): the C4 is an 1/8 note at the `PIECE_VERTICAL_MIN_DURATION` figuration boundary,
so the whole-piece `unprepared_dissonance` tier treats it as passing/figural. The ear does not.
This is the ear-above-checker case: a texture calibrated on full keyboard pieces under-reports a
bare two-voice semitone that is exposed in an invention.

## Root cause

Bar 16 is an episode/development bar (the 12-note subject is stated in bar 1), so the clash is
produced by the episode counterpoint realisation, not the subject. The developed upper line
steps D4->C4 over a sustained B3 in the lower voice, producing an unprepared exposed semitone
that the whole-piece dissonance tier's 1/8-figuration exemption lets through. Two candidate
fixes, needing operator direction: tighten the episode realiser so it does not seat an
exposed strong-adjacent semitone in two-voice texture, or narrow the checker's figuration
exemption for the subject/episode standard (as the solver already does — the subject standard
is stricter than check_piece, per counterpoint_solver_legal_set.md).

## Why a separate session

A dissonance-tier / episode-realisation question in its own right, ear-gated, with a checker-
vs-subject-standard design decision behind it. Distinct from the invertibility reframe, and
overlapping the D3/D4 episode-texture work.

## Superseded — folded into D3 (operator ruling 2026-08-19)

Root-caused with #0312 as **one** fault and folded into the D3 episode-deployment workstream —
**not** fixed in isolation. Unified diagnosis and D3 acceptance criteria:
`docs/Tier3_Design/counterpoint_solver_legal_set.md` §13.

**The `## Repro` / `## Root cause` mechanism above is WRONG and is corrected here.** The clash is
NOT the `PIECE_VERTICAL_MIN_DURATION` figuration boundary: the C4 is exactly 1/8, and the gate is
`min(dur) < 1/8`, so `1/8 < 1/8` is false — it is **not** exempted as figuration. `check_piece`
misses bar 16 for two other reasons, both verified (bars 15–17 emit zero errors and zero
warnings):

- **Beat 2 is a WEAK beat.** `is_strong_beat_onset` is False at beat 2 in 4/4, so
  `_check_strong_beat_dissonance` never assesses the C4/B3 vertical at all.
- **The weak-beat exposed-second tier forgives a step-approach.**
  `piece_checker_exposed_seconds._voice_leap_isolated` fires only when a voice is leapt in AND
  out. Here the upper C4 is *stepped in* (D4→C4) and only *leaps out* (C4→C5, an octave), so it
  reads as "prepared" and passes. The real gap is a **step-in / leap-out escape tone (échappée)
  that sustains a second over a held note** — unresolved and exposed in bare two-voice texture.

Fixing this by tightening the episode realiser monotonically worsens #0312 (more organum);
changing `check_piece`'s whole-piece tier would over-fire on real Bach's fuller-texture
échappées. So the ear-fix is D3 (episodes seat only certified two-voice-developable material), and
the detector gap becomes a **D3 acceptance test** — an exposed-second predicate extended to the
step-in/leap-out-over-sustain class, with must-reject fixtures, scoped to the episode standard and
deliberately NOT wired into `check_piece` (§13 acceptance criterion 2).
