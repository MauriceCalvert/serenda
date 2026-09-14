---
id: 360
slug: minor-altered-degree-chords-built-on-the-natural-root
severity: high
disposition: implemented
scope: planner.harmonic_planner_resolve
rules: [L026, D010]
blocked_by: []
---

## Problem

In a MINOR key, a chord quality that is locally complete only through an ALTERED scale form is
built on the **natural** degree pitch instead of the altered one. The engine therefore constructs
`vii` and `vii7` -- the central dominant-function chords of minor -- on the wrong root, and has
done for as long as the quality draw has existed.

In G minor the harmonic form raises degree 7 to F-sharp, and the diminished triad that makes
`diminished` locally complete there is **F-sharp / A / C**. `quality_pcs` is handed the natural
degree-7 pitch (F) instead, yielding **F / A-flat / C-flat** -- pitch classes {5, 8, 11}, where
both the third and the fifth sit a semitone BELOW their own tertian stack references.

Measured exactly (analytically, over the full palette -- no composing):

| mode | degree | quality | correct chord | what the engine builds |
|---|---|---|---|---|
| minor | 6 | `diminished` | E-natural / G / B-flat (melodic 6) | E-flat / G-flat / B-double-flat |
| minor | 7 | `diminished` | **F-sharp / A / C** (`vii`) | F / A-flat / C-flat |
| minor | 7 | `dim7` | **F-sharp / A / C / E-flat** (`vii7`) | F / A-flat / C-flat / E-double-flat |

**3 of 37** locally-complete `(mode, degree, quality)` combinations are affected. Major mode: none.

## Why it was invisible

The flat-side alteration channel absorbed it. `declared_alterations` read the chord's tertian
stack, found each offending member one semitone below its reference, and declared that reference
`lowered` -- so the slot said "A lowered, C lowered" and every downstream consumer agreed. The
chord looked coherent because it was described in a spelling the engine is forbidden to hold
internally.

That channel is now gone (operator ruling 2026-09-14: *"its existence is the bug, remove it and
its consumers"*). Internal spelling is sharp-only (CLAUDE.md "Musical Notation"; definitions.md
S9, L026): a non-diatonic pitch class is a RAISED natural, and the flat reading is an ENGRAVING
decision taken downstream. With the flat side removed these three chords become **inexpressible**,
which is the correct diagnosis -- they were never the chords the palette meant.

## Repro

```
compose --genre prelude --home-key Bb --seed 1023
```

Bars 14 and 16 plan `numeral=VI` in G minor with `chord_pcs={3,6,9}` -- an E-flat DIMINISHED
triad, the degree-6 row of the table above. Before the flat side was removed the slot carried
`lowered_natural_pcs={7}`, so pitch class 6 was declared "a lowered G" while `pitch_name` -- an
unconditional sharp table -- named the sounding note F-sharp. `piece_checker_chromatic._natural_form`
licensed that F-sharp via the flat reading and the piece reported **0 errors, 0 warnings**.

Two distinct failures, both real, and neither is the "raised seventh over the submediant" this
finding was originally filed as (that reading was wrong; see History):

1. the chord is built on the wrong root;
2. nothing could detect it, because the alteration channel could describe any pitch class either
   way and no invariant tied `chord_pcs` to `numeral` or to a tertian stack.

## What "statable" means, and why it is the invariant

A chord is statable internally iff every member is diatonic to the local key **or exactly one
semitone ABOVE its own stack reference** (root = degree d, third = d+2, fifth = d+4, seventh =
d+6). A member a semitone BELOW its reference requires a flat, which the engine has no internal
way to say. This is a cheap, total predicate over `(root_pc, quality, local_key)`, and it is what
the removed `declared_alterations` assert was really testing -- it just answered "which direction"
instead of "is this legal at all".

## Fix

Operator ruling 2026-09-14, direction (a): fix the chord vocabulary first, so the flat-side
removal lands clean.

* **Root an altered-form quality on its altered degree.** When the chord rooted at the natural
  degree pitch is not statable, root it a semitone higher -- which is exactly the harmonic or
  melodic alteration that put the quality in the palette. `vii` in G minor becomes F-sharp / A /
  C, whose only non-diatonic member (F-sharp) is a RAISE of F: statable, and correct.
* **34 of the 37 combinations are untouched**, so every chord that works today keeps working
  (additive, never replacing).
* **Add the statability invariant as a construction contract** at slot build, so a chord that
  cannot be stated sharp-side is rejected where it is built rather than described away downstream
  (D010: guards detect, generators prevent).

**Ear-gated.** It changes which pitches sound wherever minor-mode `vii`/`vii7`/`vi` is drawn --
and it should: the engine gains a correct minor-key leading-tone harmony it has never had.

## History -- two earlier roots, both wrong

Recorded so they are not re-proposed, and because the error class repeated:

1. **"The raised seventh sounds over the submediant."** Filed from the trace label `Gm:D#`, read
   as an E-flat MAJOR triad. It is not; that label is a root name, not the chord.
2. **"The chord is `D#dim`, so F-sharp is a chord tone and the cross-relation guard is cross-voice
   only."** Taken from the MusicXML annotation. Also a label.

Both readings mistook a LABEL for the DATA. The slot object is the authority: read `chord_pcs`,
`raised_natural_pcs` and `local_key` off `result.plan.harmonic_grid`, never the trace or the
annotation.

## Relation

- The flat-side removal (`lowered_natural_pcs`, `declared_alterations`, `spell_line` pass 3, the
  checker's flat licence) is the ruling this finding now serves. Landing it WITHOUT the root fix
  regresses pieces: measured on six prelude seeds, five changed pitch, and bar 14 of seed 1023
  stopped sounding its chord's third entirely with the checker still reporting clean.
- **`raised_natural_pcs` is now derivable** from `chord_pcs` + `local_key` and need not be stored.
  Storing it is what makes "the chord and the alteration channel disagree" possible -- a class
  `spun_cell` and `spun_weave` both carry asserts for. Deriving it would make that class
  impossible by construction. Separate, additive simplification; not done here.
- **Nothing validates `numeral` against `chord_pcs`.** `VI` naming a diminished triad passed
  unremarked. Also separate.
- Bob flagged, in the read that started this, that seed 1023's **close has no root-position
  dominant**. That sits in the crowded #0346 area and is NOT filed here.

## Resolution

Implemented 2026-09-14 on `s/raised-seventh`, in four parts. Parts 1 and 2 are the operator's
ruling; 3 and 4 are what landing it honestly required, each surfaced by a fault the previous part
exposed rather than by a search for work.

1. **The flat side is gone.** `HarmonicSlot.lowered_natural_pcs` and its paired `__post_init__`
   guard; `alterations_from_chord`'s `lowers` parameter and lowering branch (it now returns ONE
   set); `declared_alterations` entirely; `spell_line` pass 3; the lowering branches in
   `emission.spell`, `counterpoint_spelling`, `render_certified_chord`, `spun_cell._sounding_pc`;
   and the checker's flat licence in `piece_checker_chromatic._natural_form` -- the branch that
   licensed the original repro. No production code ever passed `lowers=`; the engine's only
   producer of a lowering was `declared_alterations`.
2. **The root fix.** `_drawn_chord` roots a quality on the ALTERED degree when the natural root
   leaves a member unstatable. `theory.locally_complete.unstatable_members` is the predicate.
   `vii` in G minor is now F-sharp / A / C. 34 of the 37 locally-complete combinations are
   untouched.
3. **The stepwise-descent exception yields to the harmony.** Required: the corrected melodic `vi`
   had its own ROOT deleted by the exception and reported `chord_not_stated`. It now applies only
   where the raised form is NOT a chord tone -- which, with `raised_natural_pcs` derived from
   `chord_pcs`, makes it unreachable under the current producers. Stated explicitly rather than
   deleted.
4. **The figure's seat reserves the raise.** Required: with the exception no longer shielding
   raises, a figure seated on the instrument's top key was spelled a semitone above it and tripped
   `range_guard` (prelude Bb/1005, MIDI 89 -> 90). `register.seat_window.fig_seat_window` returned
   the bare `sounding_high`; it now reserves `CHROMATIC_RAISE_SEMITONES`, which its two sibling
   seats (`spun_parallel`, `register_script_costs`) already did. A latent defect this change made
   reachable, not one it created.

**Corpus grounding.** 5,953 `diminished` chords in minor local keys across `vHarmony`: degree 7
RAISED 1,755 (29.5%), degree 2 1,393 (23.4%), degree 6 RAISED 706 (11.9%) -- against degree 7
NATURAL, what the engine used to build, at 91 (1.5%). Bach roots these on the raised degree 95%
of the time at degree 7 and 70% at degree 6. An earlier proposal to VETO the three combinations
instead was killed twice: by the corpus (degree-6 diminished is the third most common) and by a
Q3 dead end (vetoing leaves degrees 6 and 7 with `major` as their only short-span option, so an
adjacent VI->VII cannot satisfy "no quality twice running" at all).

**Ear gate: PASSED 2026-09-14**, weakly. A/B on four A minor preludes
(`d:\downloads\serenda\minor_sharpside_ab`, seeds 1014/1016/1023/1001). Operator: *"A and B are
both fine, slight preference for B - coin toss."* The audible change is that minor-key chromatic
content moves from the flat side to the sharp side -- B-flat largely leaves A minor, F-sharp (the
raised 6th) increases. Taken as acceptable, not as an improvement the ear can hear.

**Verification.** 15 viable A minor prelude seeds compose error-clean on both sides (many minor
seeds fail on master for an unrelated pre-existing reason: `no Bach final fits mode=minor
metre=2/4`). 10 Bb prelude seeds error-clean. 142 targeted tests pass. M008 clear on all changed
modules.

**Tests.** Three suites existed only to exercise the flat channel and were deleted with it:
`lowered_channel_test`, `checker_mixture_is_a_warrant_test`,
`spelling_lowering_survives_a_minor_third_test`. Four checks in `spun_snap_states_the_seventh` and
`spun_weave` were re-pointed one degree: C7's seventh is pitch class 10, which sharp-side is a
raised A (degree 6), not a lowered B (degree 7) -- same sounding pitch, different rung, and the
snap and weave work in degrees. No property was weakened.
`harmonic_planner_test.check_spell_line_keeps_the_descending_natural_form` asserted A -> G -> F
over V of A minor; it is now `..._lets_the_HARMONY_win_over_the_descent` and asserts A -> G-sharp
-> F, because G natural against an E major chord is a false relation, not a melodic-minor
inflection.

## Residuals -- recorded, not regressions

- **`chord_not_stated` warnings** (never errors) on some seeds: the figure does not always sound
  the now-correct raised root. Previously the INCORRECT chord was stated fully. Correct harmony
  imperfectly stated beats incorrect harmony stated well, but this is the honest cost and it is
  the same pre-existing "planner plans, figure cannot state" class.
- **`raised_natural_pcs` is still a stored field** though it is now fully derivable from
  `chord_pcs` + `local_key`. Deriving it would make "the chord and the alteration channel
  disagree" impossible by construction -- a class `spun_cell` and `spun_weave` each carry an
  assert for. Additive simplification, not done here.
- **Nothing validates `numeral` against `chord_pcs`.** `VI` named a diminished triad throughout
  this investigation and no guard objected.
