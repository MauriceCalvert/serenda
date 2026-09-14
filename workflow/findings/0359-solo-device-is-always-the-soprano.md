---
id: 359
slug: solo-device-is-always-the-soprano
severity: medium
disposition: implemented
scope: composition_model.device_schedule
rules: [L029, D018]
blocked_by: []
---

## Problem

A `D.solo` block is **always the soprano**. `render_model_body` seam 3b
(`src/composition_model/device_schedule_model.py:394`) drops the bass with a hardcoded voice index:

```python
if fg.start_bar in solo:                   # a solo device: drop the bass voice
    span_notes = [n for n in span_notes if n.voice == 0]
```

There is no draw, no genre key and no mined artefact behind `voice == 0`. The engine cannot state a
bass solo at all, in any genre, at any seed. Operator's ear raised it directly (2026-09-05, on the
#0344 A/B): *"in both, bars 23-24 are solo soprano, why?"*

L029: a musical decision taken by a literal rather than drawn from the corpus. D018: the choice of
WHICH voice carries an unaccompanied passage is a musical decision, not a mechanical one.

## The corpus says the literal is right 4 times in 5, and wrong the fifth

Measured 2026-09-05 over the preludes slice (`data/mined/preludes/provenance.json`), reusing the
S10.1 instrument verbatim (A007: `analysis.io.canonical_reader.load_movement` +
`analysis.piece.piece_recurrence.bar_streams`). Two-voice movements only -- "which of the two
survives" needs two -- with the streams ranked by median pitch and a solo bar being one where exactly
one stream sounds:

| | |
|---|---|
| two-voice prelude movements | 51 |
| ...with at least one single-line bar | **26** |
| single-line bars, **upper** survives | **121 (81.2%)** |
| single-line bars, **LOWER** survives | **28 (18.8%)** |

> **CORRECTION (2026-09-05, during the fix).** This table is NOT reproducible from the named
> slice and its bar-level share is the wrong statistic; both were re-measured with the same
> A007 instrument before the draw was wired. `data/mined/preludes/provenance.json` holds 96
> movements, of which **35** have exactly two actuators and **36** never exceed two concurrent
> streams -- neither is the 51 reported above, so the selection behind it could not be
> recovered. More importantly the per-BAR share is unstable: **12.8%** (19/149) under the first
> selection and **30.1%** (56/186) under the second, because ONE movement contributes 37 lower
> single-line bars and flips it. The per-MOVEMENT share barely moves -- **19.0%** (4/21) and
> **22.7%** (5/22) -- because the behaviour is bimodal, which is the paragraph below read
> correctly. The draw therefore takes the MOVEMENT share, and 18.8% survives only as a number
> inside the band the two bar readings straddle.

The lower-voice solo is not a rounding error: one WTC I prelude does it **9 times**, and it is
concentrated rather than scattered -- a movement tends to commit to one or the other, which is what a
per-piece draw reproduces and a per-bar one would not.

## Repro

```
compose --genre prelude --home-key Bb --seed 22
```

Bars 23-24 are the `D.solo` block; track 1 is empty. Every other seed that draws `D.solo` behaves the
same way, because the voice is not a variable.

## Fix sketch

Draw the surviving voice per piece (or per solo block) at the measured ~81/19 split, in the PLANNER
(A005 -- the executor draws no RNG), and carry it on the spec so seam 3b reads it instead of
hardcoding 0. The draw wants its own salted stream so it does not perturb the cell, phrase or relief
draws. Two open questions for whoever takes it:

* **Per piece or per block?** The measurement says a movement tends to commit, which argues for one
  draw per piece; the population is small enough that this should be checked rather than assumed.
* **Does the register frame follow?** ~~A bass solo leaves the surviving line in the bass compass
  where the frame's gather target and the S13.7 walk stamp both assume the upper voice carries the
  figure. That interaction is the real cost of this finding and should be measured before the draw
  is wired.~~ **FALSE, checked 2026-09-05.** Neither assumes it. `register.span_frame.span_roles`
  resolves `fig_voice` to the layout's BASS and `fig_target` to `FIGURATION_LOWER_TARGET_MIDI`
  whenever `lead_role == "bass"`, and `planner.register_script_costs._figuration_bars` already
  applies `BASS_LED_SUPPORT_LIFT` for exactly that case (the 2026-08-27 ruling is cited in its
  own comment). The bass-led path is live on every `D.trade` device -- the repro seed's own trace
  runs it at bars 3, 6, 10 and 13 -- so a bass-led solo reuses a proven path. There was no
  register work and nothing to measure. Engraving likewise: the prelude is `grand_staff`, which
  clefs per staff, so a bass solo notates correctly; the treble-hardcoded `single_staff` policy
  is a separate whole-piece layout, not a solo-block one.

## Relation

- **#0344** (solo device texture collapse) is the same block, a different axis: it fixed the solo's
  figure RATE (the liquidation augment stacking on the bass drop). This is WHICH voice is dropped.
  #0344's fix is independent of and unaffected by this one.
- Ear-gated: a bass solo before the close is a genuinely different sound, and the operator's taste
  decides whether the corpus's 19% is worth stating at all.


## Resolution

Implemented 2026-09-05 on `s/solo-carrier`.

**The stated root was half the chain, and the fix sketch would have introduced a bug.** Seam 3b's
`n.voice == 0` is real, but it is the SECOND soprano literal. `D.solo`'s recipe carries no
`swap_period_bars` and `develop: state`, so `device_isa._spin` falls past both the trade and the
rosalia branch into `_spun_spec(..., role="soprano")` -- the span is soprano-led at the SPEC level
too. The two literals agreed, which is why the output looked coherent. Changing seam 3b alone (the
sketch as written) would have kept voice 1 = `walk_voice` on a still-soprano-led span: the slow
support line sounding alone with the figure deleted -- an unaccompanied ACCOMPANIMENT, #0344's
texture collapse in a new place.

**Both layers move together.**

1. `composition_model/device_schedule_solo.py` (new): `solo_lead_role` draws the carrier ONCE per
   piece on its own salted stream (A005), and `solo_figure_voice` resolves a span's surviving
   voice through `span_roles`. A new module because `device_schedule_model` sits exactly on the
   M008 cap (80) and `device_schedule_geometry` at 79 -- `solo_bars` stays in geometry, where
   every doc already names it.
2. `device_isa`: `realise_device`/`_spin` take `lead_role`, applied on the plain-state-spin branch
   only. A carrier swap sets its own per-turn roles and a rosalia is soprano-led by definition, so
   both REFUSE a drawn role by assert rather than dropping it silently -- the accidental-agreement
   failure mode, made loud.
3. Seam 3b keeps `solo_figure_voice(...)` instead of `0`.
4. The trace said "bass tacet" unconditionally; `_op_solo` now names the voice that actually rests
   (D003), and the block gloss drops the claim it cannot see.

**Rate.** `SOLO_LOWER_VOICE_PIECE_SHARE = 0.19` in `constants_two_voice_texture.py`, the
per-MOVEMENT share -- see the correction above for why the pooled bar share is the wrong number
and why the draw is per piece rather than per block or per bar.

**Verification.**

* **Byte-identity where the draw says soprano**: 11 prelude seeds recomposed against `master`,
  all `.note` files identical. Only one of them (22) even contains a `D.solo`, which is itself
  the finding's point -- the block is rare.
* **The bass path**: seeds 1023, 1077 and 1094 (bass-drawing, and carrying a solo) produce
  `realise spun_dialogue 0 v0 / 24 v1` -- voice 0 silent, the figure alone in the lower register
  (midi 41-62), continuous with the surrounding bass and lifted above where the walk sat, which
  is `BASS_LED_SUPPORT_LIFT` working as designed.
* **E010**: 0 errors, 0 warnings on all four.
* `tests/solo_carrier_test.py` -- 7 checks, four of them reject fixtures (a swap, a pedal and an
  unknown role must all throw; the default must stay soprano-led).
* `tests/figuration_trading_test.py` asserted the retired literal ("voice 1 must be tacet"); it
  now pins the surviving voice to the span's role, which is strictly stronger.

**Ear gate: PASSED 2026-09-14.** A/B on seeds 1023/1077/1094 (`d:\downloads\serenda\solo_carrier_ab`,
A = the old soprano solo, B = the drawn bass). Operator verdict on all three:
*"bass is deliberate, fresh, good"* -- the bass solo reads as a CHOICE, not as a dropped voice,
which was the one question the gate had to settle. The corpus's fifth is worth stating, and the
draw stays at `SOLO_LOWER_VOICE_PIECE_SHARE`.

That also settles a dimension this finding never measured. It asked WHICH voice and never WHERE,
and in all three audition seeds the solo block sits immediately before the close -- so a bad
verdict could have meant placement rather than register. It did not: the pre-cadence bass solo is
accepted as heard. Nobody need re-open placement on this evidence.
