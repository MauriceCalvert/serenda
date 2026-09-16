---
id: 462
slug: minor-subject-raises-a-leading-tone-that-leaps-away
severity: medium
disposition: implemented
scope: planner.harmonic_planner (entry harmony), theory.grid_harmony_warrant, composition_model.imitative
rules: [E010, L026]
blocked_by: []
---

# A minor subject raises a leading tone that leaps away, and the checker refuses it

## Problem

`compose --genre invention --home-key Dm --seed 1000` (line frame, worktree `sg-constructed-cs`, 2026-09-16) has one
checker ERROR, in the subject's own opening:

```
bar 1 beat 1.5: unwarranted_chromatic (soprano) -- the chromatic C#5 is unwarranted in the i (T) slot of D minor:
it is not diatonic, the slot declares neither a raise of C nor a lowering of D, and it is not a figural chromatic
(no semitone resolution to a licit tone)
```

The drawn subject, `subject_Am_2_184`, plays A C# A G Bb G G F F in D minor (degrees 5 7 5 4 6 4 4 3 3, alteration
`[0, 1, 0, ...]`). The raised 7th leaps back down a third and never reaches the tonic.

## The two rules disagree

- `theory.leading_tone.leading_tone_alterations`, which spells every composed subject and constructed countersubject:
  a minor degree 7 is RAISED unless a descending STEP leaves it. A 7th left by a leap, up or down, stays raised.
- The checker's `unwarranted_chromatic`: a chromatic tone in a tonic slot needs a figural semitone resolution.

The pair gate does not see it: `unwarranted_chromatic` is in `TWO_VOICE_NON_ERROR_KINDS` (an abstract pair realises in
one key), so the library certifies subjects the piece checker then refuses.

## Coverage (measured on the committed manifests)

| frame | listed minor subjects | with a raised 7th not stepping up to the tonic |
|---|---|---|
| `4-4_1bar_bar_2v` (invertible) | 255 | 71 |
| `4-4_1bar_bar_2v_line` (promoted 2026-09-16) | 230 | 75 |

It is the same in both frames, so the line frame did not cause it. Not every such row errors: whether the checker
refuses depends on the slot and on what follows. This may be part of the minor-subject problem the operator
deferred on 2026-09-16 (§4.7 ruling 1: five minor pairs "pretty awful" in both versions).

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key Dm --seed 1000 --out output\f0462
```

## Why its own session

The right rule is a corpus question: measure Bach's minor subjects and countersubjects for how a raised 7th is left
(step up to 1, step down, leap), per slot, then fix whichever rule is wrong at its source. Either the speller changes
(every composed subject re-sweeps and both 1-bar frames re-promote), or the checker's warrant widens.

## Measured 2026-09-16: neither rule is wrong -- the harmony under the subject is

Bach, `canonical.db`, minor movements, single-line notes in bars 1-4 (catalogue keys, 207 movements; the MIDI-key
slice agrees):

- **The speller matches Bach.** 224 of 696 raised 7ths leave by leap (32%). A 7th that steps DOWN is natural 312
  times and raised 68 -- the speller's one exception.
- **But a leaping raised 7th is a dominant tone.** With a lower voice sounding, it sits over a dominant-family bass
  86 of 89 times, over the tonic 3. It leaps to 5 or 2 (the V triad) in ~80% of cases and to b6 (vii-dim7) in ~10%,
  with or without a bass. `A C# A` is exactly that gesture: it outlines V.
- **Bar 1 does it, rarely early.** Of 367 minor movements, a raised 7th leaps inside bar 1's first half in 14 and
  its second half in 26; in the first half it far more often steps up to the tonic (59).

So the checker is right that C# over a **tonic** slot is un-Bach, and the speller is right that the gesture is
spelled C#. The defect is the slot. `planner.harmonic_planner_lines._entry_bar_proto` gives a subject bar ONE
whole-bar chord: a key-arrival bar (bar 1 always) is a fixed tonic without reading the subject, and other bars
best-fit only the degrees at beat 1 and mid-bar, so an off-beat raised 7th is never seen. The library's own
`harmonic_skeleton` (`['i']` for such subjects) never reaches the composer. Neither fix named under "Why its own
session" is right; the fix is in the harmonic planner (audible, ear-gated) -- operator ruling owed.

## Repro stale on master `90b1587d`; the class persists (2026-09-16)

The re-sweep (`5b6abde4`) changed the draw: `invention Dm 1000` now opens D E F G A Bb E A, so the C# case is gone.
The piece still has ONE `unwarranted_chromatic`, the same class one step later: bar 2 beat 4, soprano G#5 in the
`v (D)` slot of A minor. It is the countersubject's own raised 7th, carried under the answer as an exact
transposition with its accidentals (#0436), leaping up to C6, over an answer-window slot
(`harmonic_planner_answer`, best-fit at window start / beat 1 / mid-bar) that samples neither it nor the CS.

Mechanism, read from code: the exposition BAKES each line's stored alteration into its pitches
(`exordium_recipe_material.resolve_material`), then `spell_lines` only ADDS raises the grid declares; development
and peroration entries (`entry_renderer`) bake nothing and take every raise from the grid. So the grid under an
entry is (a) the checker's only warrant for a baked chromatic, and (b) the only source of a later statement's
leading tone -- a subject whose raised 7th falls between the sampled beats is predicted to lose it when restated
(not observable on this seed: the drawn subject has no degree 7).

A planner fix must read BOTH frozen lines (subject and countersubject) in the exposition, the answer window, and
later entries -- wider than the subject-only bar proto first named.

## Resolution

Neither rule named under "Why its own session" was wrong (measured above); the harmony under the lines was. Built
per `docs/Tier3_Design/entry_harmony_reads_lines.md` (operator rulings 2026-09-16: "planner listens", "design the
wider fix", then "yes" to dropping §3.2):

- A block-rendered entry bar (invention, duetto) is planned per harmonic window -- its half bars, cut at a tonal
  answer's key windows -- from every note the entry sounds before spelling (`composition_model.imitative_sounding`,
  reading the renderers' own `exordium_raw` / `entry_raw`): every non-figural chromatic must be licensed by the chord
  (`theory.grid_harmony_warrant.pitch_is_licit`, moved out of the checker so both read one predicate) through V or the
  applied dominant whose leading tone sounds; a key-arrival bar's first window is the tonic unless that excludes it;
  the best duration fit wins; an unlicensable chromatic plans on for the checker to report (D015).
- The woven sinfonia keeps its whole-bar subject fit: its weave lays the surface after planning, so nothing it sounds
  can be read (`composition_model.woven.is_woven`, hoisted out of `driver`). `sinfonia Cm 1000` is note-identical to
  master.
- DROPPED: baking stored leading-tone spellings into restatements. The blind Bob read heard the countersubject's
  raised 6th false-relate with the subject's natural 6th at every restatement, a clash the checker cannot see (§8).

Verified: `invention Dm 1000` 1 error -> 0, one note changed from master (bar 14 G# -> G); invention Am/Gm/Cm/C and
duetto Dm seed 1000 compose with 0 errors; `tests/entry_harmony_windows_test.py` falsifiers; 507 targeted tests pass.
Warnings rise (Dm 7 -> 12): `chord_not_stated` on half-bar windows sounding two chord members (§7), warning tier.
Not auditioned (operator): the pieces are not fit for pre-existing reasons Bob named (§8); `invention Em 1000`
(#0438) and `sinfonia Gm 1000` (#0379) crash on master too.
