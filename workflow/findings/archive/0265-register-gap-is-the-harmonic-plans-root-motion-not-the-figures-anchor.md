---
id: 0265
slug: register-gap-is-the-harmonic-plans-root-motion-not-the-figures-anchor
severity: high
disposition: implemented
scope: src/device_schedule/device_isa.py, src/planner/harmonic_grammar.py, src/common/constants_harmonic_grammar.py
rules: [E003, E007]
blocked_by: []
---

# The register gap is the HARMONIC PLAN's root motion, not the figure's anchor: our roots move by a fifth on 66% of bars where Bach's do on 19%

**This finding was filed on 2026-08-02 with the wrong cause and is rewritten here the same day,
before anything was built on it.** The original said the figure is anchored at the chord ROOT
where Bach re-voices a held chord by step, and located the 2.46-vs-5.00 register gap in the
anchor. The first half is true and irrelevant; the second half is false. The operator asking
whether this was a dead horse is what prompted the check that refuted it. The refuted version is
preserved at the end.

## The measurement

`vHarmony` on `canonical.db`, one root per BAR (the harmony sounding at the bar's first note) for
the 49 WTC preludes, against our own planned grid over the same 36-piece sweep. Bar-to-bar root
motion, folded into [-6, +6]:

| bar-to-bar root motion | Bach | ours |
|---|---|---|
| same root | 0.156 | 0.086 |
| step (1-2 st) | **0.351** | **0.059** |
| third (3-4 st) | 0.256 | 0.065 |
| **fifth/fourth (5 st)** | **0.187** | **0.657** |
| tritone | 0.051 | 0.132 |

Six times less step motion than Bach and three and a half times more fifths. Our harmony is a
descending-fifths cycle (`device_isa._FIFTHS_CYCLE`, `constants_prelude.STATIONS_SPIN`) and it
runs for the whole piece.

## Why that IS the register statistic

A figure anchored at the chord root moves, per bar, by exactly the root motion folded into the
octave. So the root-motion distribution PREDICTS the register statistic with no free parameters:

| | predicted from root motion | measured off the notes |
|---|---|---|
| Bach | median 2, mean 2.65 | median 2.46, mean 3.26 |
| ours | median 5, mean 4.41 | median 4.06, mean 4.45 (emitted); 5.00 (the seat) |

Both fit. **Bach's running figure is root-anchored too** -- his register is calm because his ROOTS
are calm, not because he re-voices more cleverly. That is what kills the original diagnosis: there
is no re-voicing gap to close, and changing the figure's anchor would have been building on sand.

It also explains, at last, why six successive register cuts all failed
([#0229](0229-spun-seat-ignores-the-planned-register-trajectory.md)'s table). Every one of them
worked on the figuration/seat layer. The register was never decided there.

## What this actually says

Bach uses the descending-fifths sequence as an EPISODE. We use it as the entire fabric. On 66% of
our bars the harmony takes the one root motion that forces the biggest possible register step
(a fifth folds to 5 semitones; a step folds to 1-2), and it does so bar after bar for thirty bars.

That is also, in plain terms, the operator's standing "boring" complaint stated as a number, and
Bob's second named failure mode from the blind A/B -- *"a sequence written to rise a fourth,
placed so it falls a fifth"* -- is the same fabric seen from the surface.

## Reject fixture (E007)

Falsifiable and failing today, on the emitted notes and the planned grid, with no reference to
intent: over a sweep, the bar-to-bar root-motion mix must move toward the corpus's -- step motion
up from 0.059, fifth motion down from 0.657 -- and the figure's median per-bar register move must
follow it down from 4.06 toward 2.46. The prediction table above is what makes this a gate rather
than a hope: if the register does NOT follow the root motion, this finding's mechanism is wrong
too, and that must be said rather than patched.

Confidence note: `vHarmony` is a Tier-2 INFERRED layer, not ground truth, so the Bach column is a
reading of Bach and not Bach. It is corroborated independently -- its predicted register matches
the register measured directly off the notes, which the harmony layer never saw -- but a
disagreement here should re-examine the inference before re-examining the conclusion.

## Acceptance

Ear (E003), and this one needs it more than most: a fifths cycle is what the fortspinnung genre
IS, and it was ear-approved in that role (the circle-of-fifths minuet, the fortspinnung wheel).
The question is not whether fifths sequences belong -- they do -- but whether they should be 66%
of every bar of every prelude. That is a proportion question and the ear owns it.

---

## The refuted original (2026-08-02, kept because it was committed and cited)

The original claimed: *"the figure is anchored at the chord ROOT, so its register steps by the
harmony's own fifths -- a median 5.00 semitones a bar against Bach's 2.46, and no register target
can touch it"*, and located the cure in the anchor, since *"Bach's running figure is a CHORD
VOICING held by voice-leading"*.

Everything it MEASURED stands and is reused above: the corpus register table, the octave-lever
ceiling (median 5.00 at every leash AND under a globally optimal unleashed choice), and the fact
that our register BAND already matches Bach's (sd 3.62 vs 3.85, reach 13.01 vs 12.93).

What was wrong was the causal attribution, and it was an inference presented with the confidence
of a measurement -- "Bach re-voices by step" was never measured, only assumed, and the corpus says
his figure is root-anchored like ours. The lesson is the cheap one: the register was measured on
both sides and the HARMONY was measured on neither.

## Resolution — implemented by the harmonic-grammar campaign (2026-08-14)

The cure this finding demanded landed in the harmonic-grammar campaign (step 3): the
descending-fifths cycle and its shared cursor were **excised entirely**. `device_isa._FIFTHS_CYCLE`
is gone (only a tombstone comment survives at `src/device_schedule/device_isa.py:39-59`); the
prelude body's roots are now planned ONCE for the whole piece by
`src/planner/harmonic_grammar.py plan_grammar_progression` / `plan_phrased_progression` (fed by
`src/common/constants_harmonic_grammar.py ROOT_MOTION_TARGET`) and SLICED per device —
`realise_device` receives a `progression` slice and spends it, deriving no harmony of its own
(wired at `src/composition_model/device_schedule_model.py:209/260`).

**The E007 reject fixture now passes.** Measured over the 18-piece sweep
(`docs/Tier3_Design/harmonic_grammar_campaign.md §5.1`): step motion up from 0.059 to 0.373
(Bach 0.381), fifth motion **down from 0.657 to 0.166** (Bach 0.178) — a complete inversion of
the pathological fabric, essentially on Bach's marginals. The register-follows-root-motion
prediction is confirmed on the same sweep.

Also carries #0244's reject fixture (movement 1564, Cm, seed 42, `spun_dialogue`, bars 17/19 at
MIDI 32/34), which #0244 forwarded here on close.

Residual is ear-acceptance (E003), which belongs to the campaign's step 6, not to a code change
— the engineering is done. **Two adjacent issues are deliberately NOT folded in and are tracked
separately:** (a) the shipped root-motion TRANSITION table (`ROOT_MOTION_TRANSITION` +
`MOTION_REVERSAL_P`) was refused by the campaign's own adversarial pass (§5.23) yet is still used
live in `harmonic_grammar._next_degree`/`_pick_direction` — only `ROOT_MOTION_TARGET` was to be
adopted — filed as [#0297](0297-live-root-motion-sampler-uses-the-refused-transition-table.md);
(b) the step-3b phrasing TRADE (§5.1: emitted fifth back up to 0.295, thirds halved) is a
documented operator-ruling-pending PROPORTION question the ear owns — logged to `workflow/todo.md`,
not a repro-defect.
