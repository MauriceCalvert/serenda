## 2026-08-05 (14:33) — prompt: the harmonic campaign's constants file is stale beyond A3 (A5/A6 unruled)

Wrote D:\downloads\harmonic_campaign_constants_staleness.txt as an ADDENDUM to the
campaign session's own D:\downloads\continue_harmonic_campaign_3.txt, rather than a
second brief: that file's task 1 already reads "re-run A3's ADVERSARIAL PASS, then
write the constants or refuse them", so a separate A3 prompt would have duplicated it.

What the addendum adds is the question nobody has asked. src/common/
constants_harmonic_grammar.py dates EVERY number in it to the corpus "rebuilt
2026-08-02", for rows A3/A5/A6, and states the derivation: bar root = the tHarmony row
sounding at the downbeat. The chord identifier rebuilt that column on 2026-08-04.
S5.9 ruled A3's conditionals stale on exactly that basis -- but the same argument
reaches ROOT_MOTION_TARGET (which S5.21 has already re-measured, so it must be adopted
WITH the transition and reversal, not piecemeal: the reconciliation to a 2.22 mean
chain only holds if all three move together), the whole A5 circle block
(CIRCLE_RUNS_PER_100_BARS, CIRCLE_RUN_LENGTHS, CIRCLE_MEAN_RUN_TARGET,
CIRCLE_MEAN_RUN_CEILING), and A6's "one grammar, not per-slice grammars".

The doc calls none of those stale and none of them sound; they were not asked about.
CIRCLE_MEAN_RUN_CEILING is a LIVE acceptance gate, so if it moved it has been passing
or failing pieces on a retired measurement since 2026-08-04. The addendum asks for a
measurement first and says all three outcomes are results -- including "unchanged",
which bounds how far S5.9's argument actually reaches and stops the next auditor
asking again.

Hazards carried into it: the circle predicate is `folded == +5` EXACTLY (under
`abs(folded) in {5,6}` 17.8% of runs are tritone oscillations -- the artefact A5 was
written to correct), and A5's cadence-adjacency figure was WITHDRAWN on confirmation
and must not be reinstated from an older draft.

Also recorded there, so it is not redone: data/mined/inventions and data/mined/preludes
both re-mine BYTE-IDENTICAL against the current corpus, and all four promoted grammars
are byte-identical to their mined sources. Nothing in data/ needs rebuilding for the
campaign. The stale surface is one Python file.
