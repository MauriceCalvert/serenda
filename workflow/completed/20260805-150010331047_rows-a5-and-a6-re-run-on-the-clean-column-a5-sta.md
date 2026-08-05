## 2026-08-05 (15:00) — Rows A5 and A6 re-run on the clean column -- A5 stands, A6's correction to 1.1 was the artefact

Addendum to the harmonic campaign: `constants_harmonic_grammar.py` dated EVERY number in it to
the 2026-08-02 corpus, and the chord identifier rebuilt that column on 2026-08-04. Section 5.9
ruled A3's conditionals stale on exactly that basis; nobody had asked the same question of rows
A5 (the circle chain as a device) and A6 (genre invariance). Asked and answered here, with the
adversarial pass run BEFORE anything was written rather than last.

**Three implementations, no shared code path, zero disagreements.** One through the corpus's own
`MetreMap`, one building the bar grid from `origin_tick` + head signature + `tMovementMetre` in
integer ticks, one written to attack the result. They agree on every movement they share --
49/49 WTC-49, 125/125 preludes, 1,199/1,199 corpus-wide for readings 1 and 2, 1,221/1,221 for
reading 1 against the adversary. Bar tables calibrate at 100.0000% against `vNoteStrict.bar` over
2,007,005 notes, and reading 1 reproduces section 5.11's independently-taken chain figures exactly.

**A5 STANDS, and the change is the opposite shape to what the marginal shift predicts.** The `+5`
share nearly doubled with the column, so the naive expectation was a chain rate several times
higher. It is 1.27 -> 1.405 per 100 bars (+11%), or 1.27 -> 2.37 once the 26% of bars the clean
column withholds are accounted for. Run length barely moves, because it is governed by the
continuation probability section 5.21 already computed. Rare, short, 2-3 barlines, most movements
have none -- the same picture on both columns.

**A6's SIDE-CORRECTION was the artefact.** A6 corrected section 1.1's "Bach's longest run anywhere
is 5" to "the corpus reaches 12 (BWV 534/1) and 21 (BWV 540/1)". Strictly re-measured, 534/1 tops
out at 4 and 540/1 at 1; the corpus maximum is 6. Attack 1 found where 12 came from: the LOOSE
`abs(folded) in {5,6}` predicate yields max 12 exactly, and 54.3% of its runs are impure -- three
times worse than the 17.8% recorded on the retired column. A6's own hazard note refuted A6's own
correction. Section 1.1 was very nearly right.

**A6's HEADLINE survives untouched**: 65 containments out of 65, between-slice sd 0.22-0.37 of
within-slice per-piece sd. One grammar, not per-slice grammars, on both columns -- which is what
the four promoted slice grammars rest on.

**One clause of A5 is REFUTED.** "FOLLOWED by a dominant (1.76x)" reads 1.27x corpus-wide and
0.65-0.83x on the two prelude populations the device is authored for, where the commonest follower
is the tonic. Struck. "Essentially never entered from or left to another fifth" is 0.179 / 0.168 --
necessarily a `-5`, a direction reversal, which is section 5.21's oscillation seen from the other
end. Three functional clauses (departs a dominant 2.11x, lands on a predominant 1.72x, does not
land on the tonic 0.67x) hold.

**The audit's own premise was wrong, and that is worth recording.** `CIRCLE_MEAN_RUN_CEILING` was
described as a LIVE ACCEPTANCE GATE that had been passing or failing pieces on a retired
measurement since 2026-08-04. It has not: **no code imports any `CIRCLE_` constant, nor
`ROOT_MOTION_TARGET`.** The engine reads only the class vocabulary, `ROOT_MOTION_TRANSITION` and
`MOTION_REVERSAL_P`. Section 6's chain check is still unbuilt. So this change is byte-identical for
the engine by construction -- no compose, no Bob, no Chaz, and none is claimed.

**Adopted**, the campaign standard being met: `CIRCLE_RUNS_PER_100_BARS` 1.27 -> 1.405,
`CIRCLE_MEAN_RUN_TARGET` 2.0 -> 1.571, `CIRCLE_MEAN_RUN_CEILING` 4.2 -> 3.0, `CIRCLE_RUN_LENGTHS`
unchanged at (2, 3), `CIRCLE_STEP_SEMITONES` unchanged and more load-bearing than before. A3's
marginal, transition and reversal are NOT touched -- section 5.21 holds them as one reading pending
its own adversary, and task 1 owns them.

**The file's stamp is now PER ROW, not per file.** A single date is what hid this, and a number
re-measured on the clean column left under the old stamp would be worse than one nobody
re-measured.

Documentation drift corrected in the same change: campaign sections 1.1, 3.1 (rows A5 and A6), 4,
5.10 element 4 and 6, plus `fortspinnung_layout.py`, `device_isa.py`, `device_schedule_model.py`,
`fortspinnung_layout_test.py` and `workflow/todo.md`.

Three items carried to section 8, none filed:
* the engine's circle-chain numbers are all on the loose predicate and have never been re-taken
  on the strict one, so every engine-vs-corpus chain comparison crosses two predicates;
* the wheel test's bound of 4 was justified by 4.17, a per-piece MEAN -- a different quantity from
  the longest single chain it asserts. Citation corrected, bound untouched and undetermined;
* `planner/harmonic_grammar.py`'s docstring states A3's retired probabilities as live fact and its
  correction was written then REVERTED unapplied: the module carries a pre-existing M008 violation
  (102 statements against a cap of 80) and the pre-commit hook lints every staged `.py`. Splitting
  the live sampler inside a measurement commit is the unreviewable fold the issue ruling forbids,
  and task 1 must touch that docstring anyway.

Gate: lawcheck clean on all five touched `.py` files, `fortspinnung_layout_test` +
`phrase_plan_test` 24 passed, `validate.py` OK on 270 findings.
