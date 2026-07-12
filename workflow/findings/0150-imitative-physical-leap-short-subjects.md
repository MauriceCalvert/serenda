---
id: 0150
slug: imitative-physical-leap-short-subjects
severity: medium
disposition: implemented
scope: composition_model/imitative / driver_scoring
rules: [L003]
blocked_by: []
---

# Short imitative genres overshoot the harpsichord's physical leap ceiling

After #0149 retired the genre-authored `instrument_profile` (the per-voice
`max_leap` a genre used to cap subjects with), the per-actuator leap ceiling now
comes from the instrument YAML: `data/instruments/harpsichord.yaml` declares
`max_leap: 24` per hand, and the checker's `physical_leap` rule (voice-melodic,
L003 Tier-1 physical bound) rejects any single-voice leap above it. **Short
imitative genres now produce entry-seam leaps of 25 semitones and fail.**

## Repro

```
python tools/compose.py --genre fughetta       --home-key Dm --seed 42   # 1 error
python tools/compose.py --genre fantaisie_canon --home-key Dm --seed 42   # 1 error
```

Both report, at the exposition (`fantaisie_canon`, bar 3.1):

```
[error] physical_leap -- voices (0,): leap 52->77 = 25 semitones exceeds the
        instrument's physical ceiling 24 on voice 0
```

`fughetta` is a **master genre** (this is not a fantaisie-branch defect); it errors
on the same code, so this is a regression surfaced by #0149's retirement, not by the
Telemann fantaisie work. `fantaisie_canon` (a short 18-22-bar imitative genre)
inherits it; the longer `fugue` and `invention` do not error at seed 42.

## Cause

The leap is at an ENTRY SEAM, not inside the subject: the imitative model places the
subject/answer/development entries at chosen octaves, and a low entry abutting a high
next-note produces a boundary leap the model does not clamp to the actuator's physical
ceiling. Raising `opening_octave` does not help (verified 4 vs 5) -- the seam, not the
initial register, is the source. Because `instrument_profile.max_leap` (formerly 12)
no longer caps it, the 24-ceiling is the only guard, and entry placement can cross it
by a semitone or two.

## Fix direction

The entry-octave chooser (entry_planner / entry_renderer) must respect the per-voice
physical leap ceiling when placing an entry's first note relative to the preceding
voice-0 note -- pick the octave that keeps the seam leap <= the instrument's `max_leap`
(the same ceiling the checker enforces, D010: generators prevent, guards detect). One
fix clears both `fughetta` and `fantaisie_canon`.

## Until fixed

Do not publish `fantaisie_canon` (the erroring seed-42 render is unplayable); the other
three fantaisies (moto, cantabile, dacapo) are 0-error. The three-model distinctness of
the set is unaffected -- the canon's grammar and knobs are correct; only the imitative
model's entry placement needs the ceiling clamp.

**This caveat is now LIFTED (see Resolution): `fantaisie_canon` composes 0-error.**

## Resolution

The original diagnosis assumed both genres broke at the same "entry seam" in the entry
planner. They do not -- the two repros breach the physical leap ceiling at **two
different section seams, in two different renderers**, so one fix could not clear both;
the fix is the same PRINCIPLE (choose a section's entry octave within the actuator's
`max_leap` of the preceding note) applied at both true sources. The ceiling is read from
the SAME place the checker's `physical_leap` fault reads it -- `VoiceCapability.max_leap`
<- the harpsichord actuator's `max_leap: 24` -- never a hardcoded literal (L017).

1. **`fantaisie_canon` -- the EXPOSITION seam (bar 3.1).** The exposition is realised by
   the exordium recipe, not the entry planner. Voice 0's subject descends low (E3=52);
   when the answer enters, voice 0's counter-subject is placed high to sit above it, and
   the exordium's collision-dodge octave picker (`_find_safe_octave`) chose the octave
   that lands the CS first note at F5=77 -- a 25-semitone seam. Fix (generator-side,
   D010): `_find_safe_octave` now excludes any candidate octave whose first note leaves
   the actuator's `max_leap` of the voice's preceding sounded note whenever a compliant
   octave exists (mirroring the existing R014 in-band hard filter). The preceding pitch
   and the ceiling are threaded from `render_exordium` through `dodge_octave`. Files:
   `src/exordium/exordium_safe_octave.py`, `exordium_section_octave.py`,
   `exordium_section.py`.

2. **`fughetta` -- the FINAL-CADENCE seam (bar 31).** Not an entry defect at all: a voice
   that led the last episode's UPPER line (a voice exchange, excursing to A#4=70) then
   grounds as the cadence bass (G2=43), a 27-semitone plunge. The cadence stamps render
   BEFORE the adaptive episodes (the #0008 seam contract reads their opening verticals),
   so the cadence bass octave is fixed before the episode preceding it is realised -- the
   cadence planner cannot see the 70. Fix (D002, constraints propagate upward): after the
   episodes render, `reseat_cadence_seams` finalises the final cadence's whole-octave
   placement from its now-realised predecessor, re-rendering the stamp from the corrected
   spec (never patching a realised pitch, D008). It fires only on a breach, so a reachable
   cadence is byte-identical; the final cadence is the last section, so a reseat cannot
   open a new trailing seam. File: `src/driver_cadence_reseat.py` (wired in `driver.py`).

**Verification (Dm, seed 42):** `fughetta` 0 errors (was 1), `fantaisie_canon` 0 errors
(was 1). `fugue`/`invention` remain byte-identical (both fixes fire only on a breach).
`ricercar` improved 2->1 errors (the final-cadence reseat cleared its cadence seam); its
remaining error was a distinct, pre-existing **episode-internal voice-exchange** rep seam
(not a section seam, out of this finding's scope) -- the rep-seam class is now fixed
under **#0159**; the residual leaps on some seeds turned out to be a pre-existing
voice-0 register bug, filed open as **#0160**. Seed sweep (7/1000/1001)
carries no
`physical_leap` for either genre (residual `parallel_perfect` on some seeds is
pre-existing and unrelated). Falsifiable regression test:
`tests/imitative_seam_leap_test.py` (FAILS on pre-fix code with the exact seam faults).

**Out of scope / follow-up:** the development-entry realisation gate
(`entry_planner_build._search_anchor_grid`) still does not pass `voice_max_leap` to
`check_piece`, so a development-entry seam is not yet prevented (no observed repro hits
it) -- a separate seam class for a future finding. (The episode-internal voice-exchange
rep seam that was ricercar's residual is now fixed under **#0159**; the remaining
leaps sit inside a pre-existing voice-0 register bug tracked by **#0160**.)
