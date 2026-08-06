## 2026-08-06 (12:30) — L028 lands: the R1 lawcheck, and the two stops that were spec defects

Step 1 of `docs/Tier4_Specs/planner_authority_specs.md`: L028 and its checker. The law
converts nothing; it stops the tree acquiring a 140th illegal formula.

Four modules under `workflow/tools/lawcheck/`, split by M008's 80-statement cap into three
real seams -- `r1_units.py` (what does this NAME mean, 73 statements), `r1_positions.py`
(WHERE does the expression sit, 31), `r1_rules.py` (is it ILLEGAL, 68), `check_l028.py`
(the walk, the opt-out, the message, 38) -- plus the registry `data/lawcheck/r1_units.yaml`,
the L028 entry in `laws.md`, its grammar in `grammar.md`, and 37 fixtures.

The first transcription was faithful and stopped on two fixtures per S3.7's STOP RULE
rather than making them pass. Both stops were real and both were in the SPEC:

1. Both failing fixtures were PARAPHRASES of the sites they cited. `bar_index` had been
   substituted for `(bar - 1)` and `total_span` for `max(1, spec.bars - 1)` -- names of a
   different unit, so a different rule fires. S3.7 now requires a real site quoted verbatim
   or a declared CONSTRUCTED fixture.
2. `classify` coupled role propagation to unit propagation on a `BinOp`, against S3.2's own
   header ("two independent lookups"). Decoupled: `(bar_index - span_start)` was
   `(time, plain)` and is now `(time, index)`, the commonest spelling of a bar clock.
3. `_CLAMP_CALLS = {min, max}` lets `classify` see through the one wrapper the tree puts in
   a denominator. Without it c4 could not see either real site: both spell the denominator
   `max(1, spec.bars - 1)`.

Measured, not estimated. `src/` sweep: 264 sites as first transcribed -> 270 with
independent role propagation -> **273** with the clamp. Per rule: a 8, b1 30, b2 0, b3 204,
c1 10, c2 14, c3 1, c4 2, d 4. `c3` reaches `planner/arc_planner.py:146` and `c4` reaches
`figuration_arpeggio_voicing.py:267` and `figuration_pedal_scale.py:68` -- the first real
sites either rule has ever caught. Both were at ZERO before, and no fixture said so,
because both fixtures were paraphrases that agreed with the broken rule.

`b2` is at zero and that is DECLARED, not hidden: b1 subsumes it wherever the divisor is
unitless or a count, and b2's own territory (`cells[bar_index % phrase_bars]`, a divisor
carrying a musical unit) does not yet exist in the tree. Its fixture is marked CONSTRUCTED.

Gate: 37/37 L028 fixtures green, 104 passed. `lawcheck_run.py --new-only` exit 0 -- the
tree still commits clean, so no pre-existing site blocks anything. `validate.py` green.
The one red test, `check_m006_holds_across_the_project` (`roundtrip.py` basename
collision), is pre-existing on `master` and untouched here.

Filed #0279: `gitdate.is_new` FAILS OPEN on an untracked file, so M008 and M006 are
structurally blind to a new module until after the commit that introduces it lands.
`r1_rules.py` reached 98 statements against a cap of 80 with `lawcheck_run.py` exiting 0
on it. Found here, not caused here -- its own session.

Outstanding: `src/theory/rhythm_order.py:23` will want a `# lawcheck: L028` comment;
`--new-only` means it blocks nothing today.
