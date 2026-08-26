---
id: 0297
slug: live-root-motion-sampler-uses-the-refused-transition-table
severity: medium
disposition: wontfix
scope: src/planner/harmonic_grammar_sampler.py, src/common/constants_harmonic_grammar.py
rules: [E007]
blocked_by: []
---

# The live root-motion sampler ships `ROOT_MOTION_TRANSITION` + `MOTION_REVERSAL_P`, the exact two rows the campaign's adversarial pass REFUSED

Surfaced while closing [#0265](0265-register-gap-is-the-harmonic-plans-root-motion-not-the-figures-anchor.md)
(the descending-fifths-fabric cure). #0265 is implemented — the shared cursor is gone and the
prelude body's roots are now SAMPLED from the measured grammar. This finding is the residual: the
sampler is driven by two constants its own corpus analysis refused, and the marginal it was told
to adopt instead is read by no code.

## The defect

`src/common/constants_harmonic_grammar.py` (module docstring §17–51, 2026-08-05) records the
adversarial pass (campaign §5.23) that **REFUSED `ROOT_MOTION_TRANSITION` and `MOTION_REVERSAL_P`
as proposed**:

- the 25-cell transition table carries **no sequential information for three of four classes**
  against a composition-preserving null (only `third` clears; out of sample the previous class
  does not beat the marginal at all, +0.024 bits, CI [-0.063, +0.011]). The verdict:
  `ROOT_MOTION_TRANSITION` should be `ROOT_MOTION_TARGET` plus **one** third-stickiness term of
  ~+0.10, not twenty-five free cells;
- the reversal probabilities **measure the diatonic scale, not Bach**. The shipped
  `MOTION_REVERSAL_P[step] = 0.569` is refuted (corpus 0.4658 [0.4404, 0.4929], on the wrong side
  of chance) and `[fifth] = 0.557` likewise (corpus 0.5052 [0.4803, 0.5299]); only `[third] =
  0.500` is confirmed.

Yet these are the constants the **live** sampler uses:

- `src/planner/harmonic_grammar.py:168` `_pick_direction` — `reverse = ticket < MOTION_REVERSAL_P[cls] * _DRAW_RESOLUTION`
- `src/planner/harmonic_grammar.py:180` `_next_degree` — `weights = ROOT_MOTION_TRANSITION[prev_class]`
- called on the live body-planning path at `src/planner/harmonic_grammar.py:312`

while `ROOT_MOTION_TARGET` — the marginal the analysis says is "the one row to adopt" — is
documented as "**Read by no code**" (constants_harmonic_grammar.py:90). So the generator ships the
refuted model and ignores the endorsed one.

Note this does NOT regress #0265's gain: deleting the fifths cursor and sampling *any* Bach-shaped
grammar dropped emitted fifth motion 0.657 → 0.166 (§5.1). The refusal is about the transition
model being **over-parameterised and unjustified** (25 free cells carrying no signal; reversal
values that are the scale, not the composer), not about its marginal being wrong.

## Why it deserves its own session

It is a model-correctness question with a decisive, already-specified experiment — not a tweak to
fold into #0265. The constants docstring names the one measurement that ends it
(constants_harmonic_grammar.py:49–51):

> The one measurement that would end the row is the DEGREE-conditioned emission table tested
> against a composition-preserving null at corpus power. If it survives, this table is DELETED
> rather than re-tuned; if it does not, the mechanism collapses to the marginal plus one term.

## Fix direction

1. Run the degree-conditioned emission measurement above (the current root's scale degree is the
   better conditioner: +0.076 bits, MI 0.158 vs prev-class 0.054).
2. Per its outcome, either replace `_next_degree` with a degree-conditioned table, or collapse the
   sampler to `ROOT_MOTION_TARGET` (re-authored at ~.185/.285/.205/.289/.036 with the three caveats
   the docstring lists: per-piece overdispersion, tritone zero-inflation + undeliverability, `same`
   being a harmonic-rhythm statistic) plus one third-stickiness term (~+0.10). Delete
   `MOTION_REVERSAL_P[step]`/`[fifth]` in favour of the diatonic-availability baseline.
3. Ear (E003): a proportion change to every prelude's harmony — audition before any default moves.

## Reject fixture (E007)

Falsifiable and failing today: over a sweep, the emitted bar-to-bar root-motion mix must be
reproducible from a model whose parameters each survive the composition-preserving null at corpus
power. The shipped `MOTION_REVERSAL_P[step]=0.569` / `[fifth]=0.557` fail that directly (both on
the wrong side of chance vs the measured 0.4658 / 0.5052).

## Provenance

Filed 2026-08-14 during the high-priority findings drain, on confirming that the constants the
2026-08-05 ruling refused are still imported and called in `harmonic_grammar._next_degree` /
`_pick_direction`. The analysis is not re-derived here — it is the constants_harmonic_grammar.py
docstring and campaign §5.21/§5.23; this finding only puts the known, ruled work into the queue.

## Currency update — findings-remainder 2026-08-25 (defect LIVE, references relocated)

The sampler was refactored since filing: `_pick_direction` / `_next_degree` moved out of
`harmonic_grammar.py` into **`src/planner/harmonic_grammar_sampler.py`**. The defect is unchanged
and live there:

- `harmonic_grammar_sampler.py:100` `_pick_direction` — `reverse = ticket < MOTION_REVERSAL_P[cls] * _DRAW_RESOLUTION`
- `harmonic_grammar_sampler.py:112` `_next_degree` — `weights = ROOT_MOTION_TRANSITION[prev_class]`
- `harmonic_grammar.py:136` calls `_next_degree` on the live body-planning path.

`ROOT_MOTION_TARGET` is still read by no code (only defined in `constants_harmonic_grammar.py:93`).
So the finding stands verbatim; only the scope line's file/lines move to
`harmonic_grammar_sampler.py`.

**Not completed here (deliberately):** the deciding degree-conditioned emission measurement has no
existing extractor -- it needs a bespoke corpus analysis (per-bar roots from `tHarmony`, motion
classes conditioned on the current root's local degree, MI vs a composition-preserving null at
corpus power; `series_null` supplies the null primitive but not the root-motion extraction). And
step 3 is an **ear-gate** (E003: a proportion change to every prelude's harmony). Since the
measurement is a build in itself and the redesign cannot land without the operator's audition, this
stays its own session as the finding says. The collapse target is already specified in
`constants_harmonic_grammar.py` (ROOT_MOTION_TARGET + one ~+0.10 third-stickiness term; delete the
refuted `MOTION_REVERSAL_P[step]`/`[fifth]` for the diatonic-availability baseline), ready for that
session.

## Resolution

WONTFIX — operator ruling 2026-08-26. After two days of diminishing-returns whack-a-mole
toward error-free pieces, the operator closed the entire open-findings queue and demoted the
harmonic-plan checks (`chord_not_stated` / `unrooted_arrival`) from error to warning:
"perfection is not reachable." No code change for this finding. Reopen only on an explicit
operator decision to resume this specific problem.
