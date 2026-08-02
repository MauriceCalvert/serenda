---
id: 0264
slug: the-figure-seat-picks-its-octave-without-looking-at-the-other-hand
severity: high
disposition: implemented
scope: src/figuration/figuration_spun_vertical.py, src/figuration/figuration_spun_peer.py, src/figuration/figuration_spun_suspension.py, src/figuration/figuration_spun_support.py, src/figuration/figuration_spun_seat.py
rules: [L004, L017, A007, E003, E007, D008]
blocked_by: []
---

# The ruled hand clearance lives in ONE of the four spun second-voice textures, and in one direction: the other three never ask the question

**This finding was filed on 2026-08-02 naming the SEAT as the cause. The seat was measured on
2026-08-03, before anything was built on it, and it is not the cause of the bars this finding
cites.** The refuted version is preserved at the end. The evidence Bob gave is unchanged and
still correct; only the mechanism moved.

Found by Bob, blind, on an unlabelled A/B of six readings (2026-08-02). He was told only that the
readings differ in where the lines sit, and he flagged it unprompted in BOTH directions -- it is
not a property of either reading:

> the left hand holds C-sharp 4 for half the bar and E4 for the other half -- already high for a
> left hand -- and the right hand, instead of sitting above it, sits **on** it. At beat 3.50 the
> right hand plays F-sharp 4 against a held E4. **Two semitones. Sustained.**

and, on a different piece and the other reading:

> the running left hand climbs to D4 underneath a right hand on F4. **Three semitones between the
> hands**, the tightest point in either reading of any of the six files.

His diagnosis: *"Whatever chooses the octave is not looking at what the other hand is doing that
bar."* That is right about the SYMPTOM and points at the wrong layer, which is the one thing a
blind evaluator cannot be expected to get right and the reason Chaz exists.

## What was measured

`prelude_fortspinnung` Dm/1000 bar 13 -- the second bar Bob names -- rendered and read note by
note:

| | |
|---|---|
| span owning bar 13 | bars 13-14, family `spun_dialogue`, **bass-led** |
| figure (v1, the bass) | 16ths, sweeping 48 -> 62 across the bar |
| peer (v0, above) | 8ths at 65-70 |
| tightest sustained pair | **v0 65 held from 3/8, against v1 62 attacking at 7/16 -- 3 semitones** |

Three semitones, sustained, exactly as reported. And the two SEATS are a clean octave apart: the
collision is the figure's rotation sweeping UP into the peer, not the two bases meeting.

Re-running the seat rule this finding blamed -- each voice's own argmin to its own target, blind
to the other -- over `prelude_fortspinnung` G/1000, Dm/1000 and `wtc_prelude` C/1000, every spun
bar: **zero collisions**. The seat never once put the two lines inside the ruled clearance. The
mechanism named in the original could not have produced either bar.

## The actual mechanism

`figuration_spun_vertical` exists precisely so the spun textures "cannot drift into three
readings of one law" (its own docstring, L017). They had drifted, on the axis it does not cover:

| texture | second voice | own-side test | ruled clearance |
|---|---|---|---|
| `spun_gesture` | `figuration_spun_support` | own copy | **bass-led only** |
| `spun_dialogue` | `figuration_spun_peer` | own copy | **none** |
| `spun_suspension` | `figuration_spun_suspension` | own copy x2 | **none** |
| `spun_parallel` | `figuration_spun_parallel` | n/a -- locked 6th | by construction |

The expression `(m >= clear_midi) if fig_is_upper else (m <= clear_midi)` appears **four times**,
and `clear_midi = min/max(fig_pitches)` **three times**. That test is L004 and nothing more: it
admits a semitone. Only the held support then asked for more than a semitone, and only under a
bass-led figure, on the stated premise that *"a high figure over a slow bass is already a wide,
idiomatic spacing and needs no extra gap"* -- an assumption about spacing that was never measured,
and that the blind ear refuted in a soprano-led span.

So a `spun_dialogue` peer could sit one semitone past the figure's bar extreme and sustain there,
and nothing anywhere would object. That is bar 13.

## Resolution

One authority, in the module that exists for it (`figuration_spun_vertical`):

* `figure_clear_midi(fig_notes, fig_is_upper)` -- the figure's whole-bar extreme (was 3 copies).
* `on_own_side(midi, clear_midi, fig_is_upper)` -- L004, and only L004 (was 4 copies).
* `clears_the_figure(midi, clear_midi, fig_is_upper)` -- the ruled gap, **symmetric**.

The gap is `FIGURATION_SUPPORT_CLEARANCE = 8`, hoisted from
`figuration_spun_support._BASS_LED_SUPPORT_CLEARANCE` to `common/constants_figuration.py` (L002:
used across modules now). The number is unchanged and is still the ear's, from the #0244 A/B where
1, 2 and 5 semitones were rejected and 8 accepted -- this finding does not re-rule it.

Callers:

* `figuration_spun_support` -- ranking term, as before, now **symmetric**. This reverses a prior
  scoping and the reversal is measured, not argued (see below).
* `figuration_spun_peer` -- **new**: ranks under the metric primary (a consonant strong beat, a
  stepwise weak one) and over the melodic tie-breaks. Every peer note sustains to the next peer
  onset -- an 8th over a 16th figure -- so this is the sustained case, not a passing brush.
* `figuration_spun_suspension` -- **new**, as a FILTER on the suspension path: the suspended pitch
  is carried from the previous bar, so the only choice is whether to lean on it at all. A
  suspension is a dissonance in interval CLASS, which an octave and a second satisfies; sitting
  inside the figure's churn is not what makes it ache, it is what makes it inaudible. Declining
  falls through to the plain support path, which ranks for the same clearance.
* `figuration_spun_parallel` -- deliberately NOT a caller: a locked diatonic sixth already meets
  the gap, and widening it would destroy the idiom.

### The direction scoping, reversed on measurement

`spun_support_clearance_test.check_a_soprano_led_support_is_untouched` asserted the opposite of
what shipped here: the clearance is bass-led ONLY, because *"a running figure high over a slow
bass is already a wide, idiomatic spacing"* and a symmetric gap *"would deepen every soprano-led
bass"* -- concretely, would demote A3 under a figure topping at C4 and return A2, *"a fifteenth
down, deepening the bass for nothing"*.

That is a real argument and it was reasoned from a bar constructed inside that test. It was never
measured on a piece. Measured on three (`prelude_fortspinnung` G/1000 and Dm/1000, `wtc_prelude`
C/1000, 30 bars, every soprano-led spun bar), bass-led-only against symmetric:

| piece | support min | support mean | tightest sustained pair |
|---|---|---|---|
| fortspinnung G | 38 -> **38** | 53.8 -> 53.6 | **2 -> 9** |
| fortspinnung Dm | 38 -> **38** | 52.5 -> 52.2 | 7 -> 10 |
| wtc_prelude C | 35 -> **35** | 45.2 -> 44.2 | **2 -> 8** |

**No bass gets deeper.** The support's lowest note is identical in all three; its mean moves by a
tenth of a semitone to a semitone. What moves is the TOP of the left hand (57 -> 52 in
`wtc_prelude`): the clearance does not push the bass down, it stops the bass riding UP into the
figure. That is Bob's own words -- *"already high for a left hand"*. And with the scoping restored,
`prelude_fortspinnung` G/1000 bar 15 measures **exactly the two semitones he quoted**, plus a third
instance nobody had seen (`wtc_prelude` C/1000 bar 5, also 2).

#0244 ruled the GAP -- a minor sixth, "the two parts stop being two things" below it. The
direction was an inference laid on top of that ruling, and it is what left bar 15 sounding.

**The seat change was kept and is NOT claimed to fix these bars.** `_bar_bases` now picks the
support's octave against the figure's chosen one (`_support_octave`) rather than beside it. The
hole is real and reachable -- the role targets are an exact octave apart (64/52), so two argmins
over one 12-spaced lattice normally land an octave apart, but a soprano-led `ascend` develop span
opens the figure's home an octave BELOW its role target (`_DEVELOP_HOME_LIFT = -12`), landing it
on 52, the support's target exactly -- and no shipped genre in the sweep currently reaches it. It
therefore ships with a UNIT reject fixture rather than a piece-level one, and this is said rather
than dressed up as a fix (E007: a checker that has never rejected anything proves nothing).
Only the SUPPORT yields to the clearance, because the figure's octave is the planner's (L025,
#0229) and re-deciding it in the seat is the failure #0229 measured in 35 of 60 pieces.

Gate: `tests/spun_hand_clearance_test.py`, 10 checks green. The load-bearing ones:

* `check_the_bars_the_ear_rejected_now_clear` -- G/1000 bar 15 and Dm/1000 bar 13 by name. Dm bar
  13 measured 3 semitones before and clears the ruled 8 after.
* `check_no_sustained_note_hides_inside_the_other_hand` -- no sustained vertical pair inside half
  the clearance anywhere in the three pieces (Dm/1000 had one, at bar 13).
* `check_the_ruled_clearance_rejects_a_bare_non_crossing` -- the predicate must REFUSE what
  `on_own_side` admits, or it is the bug restated.
* `check_the_independent_seat_rule_collides_where_the_targets_coincide` -- the seat's unit fixture.

## Acceptance

Ear (E003), and it is not yet given. The clearance interval itself is already ruled (#0244), so
what needs the ear is the *reach* of the change: the peer and suspension textures move in every
`spun_dialogue` / `spun_suspension` bar where they were sitting inside the figure, and the
suspension declines to lean where it would have leant inaudibly. Auditioned with the harmonic
grammar campaign's Step 6 A/B, blind, `.note` only.

---

## The refuted original (2026-08-02, kept because it was committed and cited)

The original claimed the mechanism was: *"`figuration_spun_seat._bar_bases` returns two base
positions and computes them independently... Neither reads the other. Each is individually correct
and in compass, and L004 (voice 0 above voice 1) holds because the ROLE frame guarantees it -- but
'above' is satisfied by two semitones as happily as by two octaves"*, and that the fix was that
*"`_bar_bases` must choose the two octaves together, so the pair is born clear"*.

Everything it OBSERVED stands and is reused above: Bob's two bars, the reading that "above" is
satisfied by two semitones, the note that the existing clearance mechanism "is one layer too low
to help" and "ranks the NOTE inside an already-chosen octave", and the trap it named (the fix is
not to move the colliding note after the fact -- D008, L025), which the resolution respects.

What was wrong was the LAYER, and it was an inference presented with the confidence of a
measurement: the seat was read and found to compute two things independently, and independence was
taken for collision without either being measured. It is the same error as #0265's refuted
original, made the same day, in the same file cluster -- and the campaign's own second guard
(`harmonic_grammar_campaign.md` S0: *a premise about our own code is measured before it is built
on*) is what caught it. Third time in two days that a plausible, standard, musically-sensible
premise about this codebase was asserted and was wrong.
